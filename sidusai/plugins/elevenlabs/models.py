"""
ElevenLabs Plugin Models

This module defines value wrappers and data structures for ElevenLabs operations.
"""

from sidusai.core.types import AgentValue
from typing import List, Dict, Optional, Any
from io import BytesIO


class AudioAgentValue(AgentValue):
    """
    Value wrapper for audio data operations.
    Stores binary audio data along with metadata.
    """
    
    def __init__(self, audio_data: bytes = None, metadata: Dict = None):
        super().__init__()
        self.audio_data = audio_data
        self.metadata = metadata or {}
    
    def save_to_file(self, filepath: str):
        """Save audio data to a file"""
        if self.audio_data:
            with open(filepath, 'wb') as f:
                f.write(self.audio_data)
    
    def to_bytesio(self) -> BytesIO:
        """Convert audio data to BytesIO object"""
        return BytesIO(self.audio_data) if self.audio_data else BytesIO()


class TTSRequestValue(AgentValue):
    """
    Value wrapper for Text-to-Speech requests.
    """
    
    def __init__(self, text: str, voice_id: str = None, model_id: str = None, 
                 output_format: str = None, **kwargs):
        super().__init__()
        self.text = text
        self.voice_id = voice_id
        self.model_id = model_id
        self.output_format = output_format
        self.options = kwargs
        self.audio_data = None  # Will be populated by the skill


class STTRequestValue(AgentValue):
    """
    Value wrapper for Speech-to-Text requests.
    """
    
    def __init__(self, audio_file: BytesIO = None, audio_path: str = None,
                 model_id: str = None, language_code: str = None, 
                 diarize: bool = False, tag_audio_events: bool = False):
        super().__init__()
        self.audio_file = audio_file
        self.audio_path = audio_path
        self.model_id = model_id
        self.language_code = language_code
        self.diarize = diarize
        self.tag_audio_events = tag_audio_events
        self.transcription = None  # Will be populated by the skill


class VoiceCloneRequestValue(AgentValue):
    """
    Value wrapper for voice cloning requests.
    """
    
    def __init__(self, name: str, audio_files: List[BytesIO] = None, 
                 audio_paths: List[str] = None, description: str = None):
        super().__init__()
        self.name = name
        self.audio_files = audio_files or []
        self.audio_paths = audio_paths or []
        self.description = description
        self.voice_id = None  # Will be populated by the skill


class DubbingRequestValue(AgentValue):
    """
    Value wrapper for dubbing requests.
    """
    
    def __init__(self, audio_file: BytesIO = None, audio_path: str = None,
                 target_lang: str = None, source_lang: str = None,
                 num_speakers: int = None, watermark: bool = False):
        super().__init__()
        self.audio_file = audio_file
        self.audio_path = audio_path
        self.target_lang = target_lang
        self.source_lang = source_lang
        self.num_speakers = num_speakers
        self.watermark = watermark
        self.dubbing_id = None  # Will be populated by the skill
        self.audio_data = None  # Final dubbed audio


class DialogueRequestValue(AgentValue):
    """
    Value wrapper for text-to-dialogue requests.
    """
    
    def __init__(self, inputs: List[Dict[str, str]] = None, model_id: str = None):
        """
        Args:
            inputs: List of dialogue entries with 'text' and 'voice_id' keys
            model_id: Model to use for generation
        """
        super().__init__()
        self.inputs = inputs or []
        self.model_id = model_id
        self.audio_data = None  # Will be populated by the skill


class MusicRequestValue(AgentValue):
    """
    Value wrapper for music composition requests.
    """
    
    def __init__(self, prompt: str, duration_ms: int = None, 
                 composition_plan: str = None):
        super().__init__()
        self.prompt = prompt
        self.duration_ms = duration_ms
        self.composition_plan = composition_plan
        self.audio_data = None  # Will be populated by the skill
