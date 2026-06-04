Jennifer (Free Edition)
This is the core logic for the Jennifer AI assistant.
Prerequisites
This project requires Python 3.x.

macOS
Ensure you have Homebrew installed, then run:
brew install portaudio

Linux (Ubuntu/Mint)
sudo apt-get update
sudo apt-get install python3-pyaudio portaudio19-dev

Windows
If you encounter an error, ensure you have the Microsoft Visual C++ Build Tools installed.

Installation
1. Clone this repository.
2. Install the required Python packages:
pip install -r requirements.txt

Configuration
Create a file named .env and add your key:
GOOGLE_API_KEY=your_actual_api_key_here

FILE 3: .gitignore
(Copy this content and save as ".gitignore" — note the dot at the beginning)
.env

pycache/
*.pyc
*.db