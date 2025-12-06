"""
ElevenLabs Plugin Configuration Example

Copy this file to config.py and add your API key.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ElevenLabs API Configuration
ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY', 'your_api_key_here')

# Default voice IDs (from ElevenLabs)
DEFAULT_VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George - Warm British narrator
VOICE_ID_FEMALE = "21m00Tcm4TlvDq8ikWAM"  # Rachel - Calm American female
VOICE_ID_MALE = "pNInz6obpgDQGcFmaJgB"    # Adam - Deep American male

# Default models
DEFAULT_TTS_MODEL = "eleven_multilingual_v2"
DEFAULT_STT_MODEL = "scribe_v1"
DEFAULT_OUTPUT_FORMAT = "mp3_44100_128"

# File paths
OUTPUT_DIR = "outputs"
TEST_AUDIO_DIR = "test_audio"
