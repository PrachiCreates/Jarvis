# Jarvis AI Assistant 

### An AI-Powered Personal Desktop Assistant

Jarvis is a Python-based personal AI assistant designed to make desktop interaction smarter and more convenient through voice commands, intelligent conversations, and hand gesture recognition.

The project integrates locally running Large Language Models (LLMs), speech technologies, computer vision, and desktop automation to create an interactive, hands-free assistant.

**Status: In Progress**

## Features

- **AI-Powered Conversations:** Generates intelligent responses using Ollama and the Qwen 2.5 (3B) language model.
- **Voice Recognition:** Accepts voice commands using Speech Recognition.
- **Text-to-Speech:** Responds verbally using Windows SAPI.
- **Hand Gesture Recognition:** Detects gestures such as thumbs up, open palm, two fingers, and fist using MediaPipe.
- **Desktop Automation:** Opens applications such as Notepad, Calculator, Paint, and Chrome.
- **Web Search:** Retrieves online search results using DuckDuckGo.
- **Multithreading:** Runs camera-based gesture recognition alongside voice interaction.

## Technologies Used

- Python
- Ollama
- Qwen 2.5 (3B)
- OpenCV
- MediaPipe
- SpeechRecognition
- PyWin32
- DuckDuckGo Search

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/PrachiCreates/Jarvis
cd Jarvis-AI-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv jarvis_env
```

Activate it on Windows:

```bash
jarvis_env\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama, then pull the required model:

```bash
ollama pull qwen2.5:3b
```

## How to Run

Start Ollama and execute:

```bash
python main.py
```

Allow microphone and camera access when prompted.

## Supported Hand Gestures

| Gesture | Action |
|---|---|
| Open Palm | Jarvis responds with a greeting |
| Two Fingers | Opens Calculator |
| Fist | Provides gesture recognition feedback |
| Thumbs Up | Gives a positive response |

## Future Enhancements

- Development of a futuristic graphical user interface (GUI).
- Improved voice interaction and command recognition.
- Additional hand gesture-based controls.
- Enhanced desktop automation.
- More intelligent assistant capabilities.

## Author

Prachi Lal

---

--This project is a continuous learning initiative focused on Artificial Intelligence, Python Development, Computer Vision, and Automation.
