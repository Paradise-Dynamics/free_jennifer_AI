Jennifer (Free Edition)
Jennifer provides the core logic for a lightweight, powerful AI assistant, that lives directly in your terminal. Built for developers and entusiasts, who prioritize efficiency and data sovereignty. Jennifer allows you to harness intelligent automation without sacrificing the security of your local enviroment.

I created Jennifer for my off road RV tailer / SEMI rig project. If you use normal AI assistents, everytime you close them, they loose their memory, not Jennifer. 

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
