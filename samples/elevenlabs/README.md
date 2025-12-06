# ElevenLabs Plugin Sample

This sample application demonstrates all features of the ElevenLabs plugin for the SidusAI framework.

## Features Demonstrated

- **Text-to-Speech (TTS)** - Convert text to natural speech with multiple voices
- **Speech-to-Text (STT)** - Transcribe audio to text with speaker diarization
- **Voice Cloning** - Create custom voices from audio samples
- **Audio Dubbing** - Translate and dub audio across languages
- **Text-to-Dialogue** - Generate multi-speaker conversations
- **Music Generation** - Compose music from text prompts

## Prerequisites

1. **Python 3.8+**
2. **ElevenLabs API Key** - Get one from [ElevenLabs](https://elevenlabs.io/app/settings/api-keys)
3. **Required Packages**:
   ```bash
   pip install elevenlabs python-dotenv
   ```

4. **Optional (for audio playback)**:
   - [MPV](https://mpv.io/) - Media player
   - [ffmpeg](https://ffmpeg.org/) - Audio processing

## Setup Instructions

### 1. Install Dependencies

```bash
cd samples/elevenlabs
pip install elevenlabs python-dotenv
```

### 2. Configure API Key

Choose one of the following methods:

**Method A: Using .env file (Recommended)**
```bash
cp .env.example .env
# Edit .env and add your API key
```

**Method B: Using config.py**
```bash
cp config.example.py config.py
# Edit config.py and add your API key
```

**Method C: Environment Variable**
```bash
export ELEVENLABS_API_KEY=your_api_key_here
```

### 3. Prepare Test Audio (Optional)

For testing STT and dubbing features, you can use your own audio files or download samples:

```bash
mkdir -p test_audio
# Place your audio files (MP3, WAV, etc.) in test_audio/
```

The sample app will provide URLs to download test audio if you don't have any.

## Running the Sample

```bash
python main.py
```

The application will display an interactive menu with the following options:

```
=== ElevenLabs Plugin Demo ===
1. Text-to-Speech Demo
2. Speech-to-Text Demo
3. Voice Cloning Demo
4. Audio Dubbing Demo
5. Text-to-Dialogue Demo
6. Music Generation Demo
7. Run All Demos
0. Exit
```

## Feature Details

### 1. Text-to-Speech (TTS)

Converts text to natural-sounding speech with various voices and languages.

**Example:**
```python
agent.text_to_speech(
    text="Hello, world!",
    voice_id="JBFqnCBsd6RMkjVDRZzb",
    model_id="eleven_multilingual_v2",
    handler=on_complete
)
```

**Output:** `outputs/tts_output.mp3`

### 2. Speech-to-Text (STT)

Transcribes audio to text with speaker identification and audio event tagging.

**Features:**
- Automatic language detection
- Speaker diarization (who said what)
- Audio event tagging (laughter, applause, etc.)

**Example:**
```python
agent.speech_to_text(
    audio_path="test_audio/sample.mp3",
    diarize=True,
    tag_audio_events=True,
    handler=on_complete
)
```

**Output:** Console output with transcription and speaker information

### 3. Voice Cloning

Creates a custom voice from audio samples.

**Requirements:**
- At least one audio sample (recommended: 3-5 samples for best quality)
- Clear audio with minimal background noise
- Samples should total 1-3 minutes

**Example:**
```python
agent.clone_voice(
    name="Custom Voice",
    audio_paths=["test_audio/voice1.mp3", "test_audio/voice2.mp3"],
    description="My custom voice clone",
    handler=on_complete
)
```

**Output:** Voice ID that can be used for TTS

### 4. Audio Dubbing

Translates and dubs audio/video to different languages.

**Supported Languages:** Spanish (es), French (fr), German (de), Italian (it), Portuguese (pt), Japanese (ja), Korean (ko), Chinese (zh), and many more.

**Features:**
- Automatic translation
- Voice preservation
- Multi-speaker support

**Example:**
```python
agent.dub_audio(
    audio_path="test_audio/english.mp3",
    target_lang="es",  # Spanish
    handler=on_complete
)
```

**Output:** `outputs/dubbed_audio.mp3`

### 5. Text-to-Dialogue

Generates natural conversations between multiple speakers.

**Features:**
- Multiple voice profiles
- Emotion markers (e.g., [cheerfully], [sadly])
- Natural conversation flow

**Example:**
```python
agent.generate_dialogue(
    inputs=[
        {"text": "[cheerfully] Hello, how are you?", "voice_id": "voice1"},
        {"text": "[calmly] I'm doing well, thank you!", "voice_id": "voice2"}
    ],
    handler=on_complete
)
```

**Output:** `outputs/dialogue_output.mp3`

### 6. Music Generation

Composes original music from text descriptions.

**Features:**
- Custom duration
- Genre specification
- Mood and tempo control
- Composition plans for detailed control

**Example:**
```python
agent.compose_music(
    prompt="Upbeat electronic dance music with driving bass",
    duration_ms=30000,  # 30 seconds
    handler=on_complete
)
```

**Output:** `outputs/music_output.mp3`

## Output Files

All generated audio files are saved to the `outputs/` directory:

- `outputs/tts_output.mp3` - Text-to-speech generated audio
- `outputs/stt_transcription.txt` - Speech-to-text transcription
- `outputs/voice_clone_info.txt` - Cloned voice information
- `outputs/dubbed_audio.mp3` - Dubbed audio
- `outputs/dialogue_output.mp3` - Generated dialogue
- `outputs/music_output.mp3` - Composed music

## Troubleshooting

### "elevenlabs module not found"
```bash
pip install elevenlabs
```

### "API key not found"
Make sure you've set your API key in one of:
- `.env` file
- `config.py` file
- `ELEVENLABS_API_KEY` environment variable

### "Audio playback not working"
Install MPV or ffmpeg for audio playback support:
- **macOS:** `brew install mpv ffmpeg`
- **Ubuntu/Debian:** `sudo apt install mpv ffmpeg`
- **Windows:** Download from [MPV](https://mpv.io/) and [ffmpeg](https://ffmpeg.org/)

### "Dubbing timeout"
Dubbing can take time depending on audio length. The sample app waits up to 5 minutes. For longer audio, increase the timeout in the code.

### "Voice cloning failed"
Ensure your audio samples:
- Are clear with minimal background noise
- Are at least 30 seconds each
- Feature consistent audio quality

## Code Structure

```
samples/elevenlabs/
├── main.py                  # Main demo application
├── config.example.py        # Configuration template
├── .env.example            # Environment template
├── README.md               # This file
├── test_audio/             # Test audio files
│   └── .gitkeep
└── outputs/                # Generated outputs
    └── .gitkeep
```

## Advanced Usage

### Using the Plugin in Your Own Agent

```python
import sidusai as sai
from sidusai.plugins.elevenlabs import ElevenLabsPlugin

# Create your agent
agent = sai.Agent("my_agent")

# Apply the plugin
plugin = ElevenLabsPlugin(api_key="your_api_key")
plugin.apply_plugin(agent)

# Now you can use ElevenLabs skills in your agent's tasks
```

### Using the Standalone ElevenLabs Agent

```python
from sidusai.plugins.elevenlabs import ElevenLabsAgent

# Create the agent
agent = ElevenLabsAgent(api_key="your_api_key")

# Use convenient methods
agent.text_to_speech(
    text="Hello, world!",
    handler=lambda value: print("TTS complete!")
)

# Start the agent
agent.start()
```

## API Reference

For detailed API documentation, see:
- [ElevenLabs API Documentation](https://elevenlabs.io/docs)
- [Python SDK Reference](https://github.com/elevenlabs/elevenlabs-python)

## License

This sample is part of the SidusAI framework and follows the same license.

## Support

For issues or questions:
1. Check the [ElevenLabs Documentation](https://elevenlabs.io/docs)
2. Review the [SidusAI Framework Documentation](../../README.md)
3. Create an issue in the repository
