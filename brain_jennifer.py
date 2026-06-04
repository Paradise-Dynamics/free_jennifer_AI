import asyncio
import os
import pyaudio
import sqlite3
from datetime import datetime
from google import genai
from google.genai import types

# Audio Configuration (Gemini Live API standards)
FORMAT = pyaudio.paInt16
CHANNELS = 1
INPUT_SAMPLE_RATE = 16000   # Gemini expects 16kHz input
OUTPUT_SAMPLE_RATE = 24000  # Gemini outputs 24kHz audio
CHUNK_SIZE = 1024

# Initialize the Gemini Client 
client = genai.Client(http_options={'api_version': 'v1beta'})

# Live bidirectional snapshot model
MODEL_ID = "gemini-2.5-flash-native-audio-preview-12-2025"  

# ==========================================
# LOCAL MEMORY ENGINE (SQLite)
# ==========================================
DB_PATH = "romy_memory.db"

def init_memory_db():
    """Ensures the local logbook database file exists on your Mac."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            speaker TEXT,
            text_content TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_memory(speaker, text):
    """Logs text entries into the local journal with an active timeline stamp."""
    if not text.strip():
        return
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # Generates a clean timeline string (e.g., 2026-05-21 17:34:12)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO conversation_history (timestamp, speaker, text_content) VALUES (?, ?, ?)",
        (timestamp, speaker, text)
    )
    conn.commit()
    conn.close()

def fetch_recent_memories(limit=25):
    """Retrieves past timeline logs so Romy remembers context on launch."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT timestamp, speaker, text_content FROM conversation_history ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return "No prior logs found in the timeline."
        
    # Reverse rows to display chronologically
    rows.reverse()
    memory_string = "\n--- Past Conversation Timeline Memory ---\n"
    for timestamp, speaker, text in rows:
        memory_string += f"[{timestamp}] {speaker}: {text}\n"
    memory_string += "-----------------------------------------\n"
    return memory_string
# ==========================================

async def send_mic_audio(session, p_audio):
    """The 'Ears': Continuous microphone stream to Gemini."""
    input_stream = p_audio.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=INPUT_SAMPLE_RATE,
        input=True,
        frames_per_buffer=CHUNK_SIZE
    )
    
    print("🔴 Romy is listening... Speak freely.")
    try:
        while True:
            data = input_stream.read(CHUNK_SIZE, exception_on_overflow=False)
            await session.send_realtime_input(
                audio=types.Blob(
                    data=data,
                    mime_type="audio/pcm;rate=16000"
                )
            )
            await asyncio.sleep(0.001) 
    except asyncio.CancelledError:
        pass
    finally:
        input_stream.stop_stream()
        input_stream.close()

async def receive_brain_audio(session, p_audio):
    """The 'Brain': Handles responses and hooks incoming chunks."""
    output_stream = p_audio.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=OUTPUT_SAMPLE_RATE,
        output=True
    )
    
    try:
        while True:
            response = await session._receive()
            if response is None:
                break
                
            if response.server_content and response.server_content.model_turn:
                for part in response.server_content.model_turn.parts:
                    if part.inline_data:
                        output_stream.write(part.inline_data.data)
                    
                    # Log text output if provided alongside audio
                    if part.text:
                        log_memory("Romy", part.text)
                        
    except asyncio.CancelledError:
        pass
    finally:
        output_stream.stop_stream()
        output_stream.close()

async def main():
    p_audio = pyaudio.PyAudio()
    
    # 1. Force database structure preparation
    init_memory_db()
    
    # 2. Write an initial time marker string to document the startup execution
    startup_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_memory("System", f"Core session initialization pipeline executed at {startup_time}.")
    
    # 3. Compile timeline data strings from previous sessions
    past_context = fetch_recent_memories(limit=25)
    
    # 4. Supply context injection prompt
    system_instruction = (
        "Your name is Jennifer. You are a helpful, brilliant AI assistant. "
        "You have access to a permanent memory timeline of past interactions with the user below. "
        "Use this chronological timeline context to maintain absolute continuity across execution sessions.\n"
        f"{past_context}"
    )
    
    config = {
        "response_modalities": ["AUDIO"],
        "temperature": 0.7,
        "system_instruction": system_instruction
    }
    
    async with client.aio.live.connect(model=MODEL_ID, config=config) as session:
        print("⚡ Connection to Romy's core established with Lifetime Memory.")
        
        await asyncio.gather(
            send_mic_audio(session, p_audio),
            receive_brain_audio(session, p_audio)
        )
        
    p_audio.terminate()

if __name__ == "__main__":
    if not os.environ.get("GEMINI_API_KEY"):
        print("❌ Error: GEMINI_API_KEY environment variable not found.")
    else:
        try:
            asyncio.run(main())
        except KeyboardInterrupt:
            print("\n👋 Session closed. Memories synced to local storage.")