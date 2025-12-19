# Telugu Voice-First Government Service Agent

A fully autonomous, voice-first AI agent that helps users identify and apply for government schemes in **Telugu**.

## Key Features
- **Voice-First**: Operates entirely via Speech-to-Text (STT) and Text-to-Speech (TTS).
- **Native Telugu**: All reasoning, tools, and responses are in Telugu.
- **Agentic Loop**: Listen -> Plan -> Tool Call -> Act cycle.
- **Tools**:
  - `Eligibility Engine`: Checks age/income criteria.
  - `Scheme Retriever`: Fetches details about Rythu Bandhu, Aasara Pension, etc.
- **Memory**: Remembers user context (Age, Income) and handles simple contradictions.

## Tech Stack
- **Language**: Python 3.9+
- **STT**: `SpeechRecognition` (Google Web API, configured for Telugu te-IN)
- **TTS**: `gTTS` (Google TTS) + `pygame`
- **Agent**: Custom State Machine / Rule-based Planner (Robust for Demo)

##  Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: You may need to install `PyAudio` separately if pip fails (use a .whl file for Windows).*

2. **Environment Variables**:
   Copy `.env.example` to `.env`.
   *(Optional)* Add `OPENAI_API_KEY` if you want to switch to the LLM-based brain later.

## 🎤 Speech Recognition Module

The system uses **Google Speech Recognition** configured specifically for Telugu (`te-IN` language code).

### Features:
- **Automatic noise adjustment**: Adapts to ambient sound levels
- **Retry logic**: Automatically retries on silence or unclear audio (up to 3 attempts)
- **Error handling**: Gracefully handles timeouts, network errors, and unclear speech
- **Real-time feedback**: Shows what was recognized in Telugu script

### Testing Your Microphone

Before running the main app, test if your microphone is working:

```bash
python test_microphone.py
```

This will:
1. List all available microphones on your system
2. Test your default microphone
3. Verify Telugu speech recognition is working
4. Show you what was recognized

### Troubleshooting Microphone Issues

If speech recognition isn't working:

1. **Check microphone connection**: Ensure your mic is plugged in and selected as default
2. **Grant permissions**: Windows may need microphone permissions for Python
3. **Internet connection**: Google Speech Recognition requires internet
4. **Background noise**: Speak clearly in a quiet environment
5. **Distance**: Speak 6-12 inches from the microphone

##  Usage

Run the agent:
```bash
python app.py
```

### Scenario Flow
1. **Agent**: "Namaskaram! How can I help?" (in Telugu)
2. **User**: "I want to apply for a scheme." (in Telugu: "నేను ప్రభుత్వ పథకానికి దరఖాస్తు చేయాలనుకుంటున్నాను")
3. **Agent**: "What is your age?"
4. **User**: "55"
5. **Agent**: "What is your income?"
6. **User**: "100000"
7. **Agent**: Check Eligibility -> "You are eligible for Aasara Pension."

##  Constraints
- The system listens for **10 seconds** max per turn with up to 3 retries.
- Ensure your microphone is active.
- Internet connection is required for STT/TTS.
- Speak clearly in Telugu for best recognition.

##  Advanced Configuration

You can adjust speech recognition sensitivity in `voice/stt.py`:

```python
recognizer.energy_threshold = 4000  # Lower = more sensitive
recognizer.pause_threshold = 0.8    # Seconds of silence = end of phrase
```

##  Project Structure

```
telugu_agent/
├── app.py                  # Main application
├── test_microphone.py      # Microphone test utility
├── voice/
│   ├── stt.py             # Speech-to-Text (Telugu recognition)
│   └── tts.py             # Text-to-Speech (Telugu synthesis)
├── agent/
│   ├── core.py            # Agent state machine
│   └── memory.py          # Conversation memory
├── tools/
│   ├── eligibility.py     # Eligibility checker
│   └── retriever.py       # Scheme database retrieval
└── data/
    └── schemes.json       # Government schemes database
```
