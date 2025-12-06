"""
ElevenLabs Plugin Components

This module provides the API client component and response wrappers for ElevenLabs services.
"""

import time
from typing import Optional, List, Dict, Any
from io import BytesIO


class TTSResponse:
    """Wrapper for text-to-speech audio response"""
    
    def __init__(self, audio_data: bytes, metadata: Dict = None):
        self.audio_data = audio_data
        self.metadata = metadata or {}
    
    def save(self, filepath: str):
        """Save audio to file"""
        with open(filepath, 'wb') as f:
            f.write(self.audio_data)


class STTResponse:
    """Wrapper for speech-to-text transcription response"""
    
    def __init__(self, response_obj: Any):
        self.response_obj = response_obj
        self.text = getattr(response_obj, 'text', '')
        self.speakers = getattr(response_obj, 'speakers', [])
        self.audio_events = getattr(response_obj, 'audio_events', [])
        self.language_code = getattr(response_obj, 'language_code', None)


class VoiceCloneResponse:
    """Wrapper for voice cloning response"""
    
    def __init__(self, voice_obj: Any):
        self.voice_obj = voice_obj
        self.voice_id = getattr(voice_obj, 'voice_id', None)
        self.name = getattr(voice_obj, 'name', None)


class DubbingResponse:
    """Wrapper for dubbing operation response"""
    
    def __init__(self, dubbing_obj: Any):
        self.dubbing_obj = dubbing_obj
        self.dubbing_id = getattr(dubbing_obj, 'dubbing_id', None)
        self.status = getattr(dubbing_obj, 'status', 'unknown')
        self.audio_data = None
    
    def set_audio(self, audio_data: bytes):
        """Set the dubbed audio data"""
        self.audio_data = audio_data


class ElevenLabsClientComponent:
    """
    Main component that wraps the ElevenLabs SDK client.
    Handles all API interactions and connection management.
    """
    
    def __init__(self, api_key: str, **kwargs):
        """
        Initialize the ElevenLabs client component.
        
        Args:
            api_key: ElevenLabs API key
            **kwargs: Additional configuration options
        """
        self.api_key = api_key
        self.config = kwargs
        
        # Import ElevenLabs client here to avoid import errors if module not installed
        try:
            from elevenlabs.client import ElevenLabs
            self.client = ElevenLabs(api_key=api_key)
        except ImportError:
            raise ImportError("elevenlabs package not installed. Install with: pip install elevenlabs")
    
    def text_to_speech(self, text: str, voice_id: str = None, model_id: str = None,
                       output_format: str = None, **kwargs) -> TTSResponse:
        """
        Convert text to speech.
        
        Args:
            text: Text to convert
            voice_id: Voice ID to use (default: JBFqnCBsd6RMkjVDRZzb)
            model_id: Model ID (default: eleven_multilingual_v2)
            output_format: Audio format (default: mp3_44100_128)
            **kwargs: Additional options
        
        Returns:
            TTSResponse containing audio data
        """
        voice_id = voice_id or "JBFqnCBsd6RMkjVDRZzb"
        model_id = model_id or "eleven_multilingual_v2"
        output_format = output_format or "mp3_44100_128"
        
        audio_generator = self.client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id=model_id,
            output_format=output_format,
            **kwargs
        )
        
        # Collect all audio chunks
        audio_data = b''.join(audio_generator)
        
        metadata = {
            'voice_id': voice_id,
            'model_id': model_id,
            'output_format': output_format,
            'text': text
        }
        
        return TTSResponse(audio_data, metadata)
    
    def speech_to_text(self, audio_file: BytesIO, model_id: str = None,
                       language_code: str = None, diarize: bool = False,
                       tag_audio_events: bool = False) -> STTResponse:
        """
        Convert speech to text.
        
        Args:
            audio_file: Audio file as BytesIO
            model_id: Model ID (default: scribe_v1)
            language_code: Language code (default: None for auto-detect)
            diarize: Whether to annotate speakers
            tag_audio_events: Whether to tag audio events
        
        Returns:
            STTResponse containing transcription
        """
        model_id = model_id or "scribe_v1"
        
        transcription = self.client.speech_to_text.convert(
            file=audio_file,
            model_id=model_id,
            language_code=language_code,
            diarize=diarize,
            tag_audio_events=tag_audio_events
        )
        
        return STTResponse(transcription)
    
    def clone_voice(self, name: str, files: List[BytesIO], 
                    description: str = None) -> VoiceCloneResponse:
        """
        Clone a voice from audio samples.
        
        Args:
            name: Name for the cloned voice
            files: List of audio files as BytesIO objects
            description: Optional description
        
        Returns:
            VoiceCloneResponse containing voice_id
        """
        voice = self.client.voices.ivc.create(
            name=name,
            files=files,
            description=description
        )
        
        return VoiceCloneResponse(voice)
    
    def create_dubbing(self, audio_file: BytesIO, target_lang: str,
                       source_lang: str = None, num_speakers: int = None,
                       watermark: bool = False) -> DubbingResponse:
        """
        Create a dubbing job.
        
        Args:
            audio_file: Audio file to dub
            target_lang: Target language code
            source_lang: Source language code
            num_speakers: Number of speakers
            watermark: Whether to add watermark
        
        Returns:
            DubbingResponse containing dubbing_id
        """
        dubbed = self.client.dubbing.create(
            file=audio_file,
            target_lang=target_lang,
            source_lang=source_lang,
            num_speakers=num_speakers,
            watermark=watermark
        )
        
        return DubbingResponse(dubbed)
    
    def get_dubbing_status(self, dubbing_id: str) -> str:
        """Get dubbing job status"""
        status_obj = self.client.dubbing.get(dubbing_id)
        return getattr(status_obj, 'status', 'unknown')
    
    def get_dubbed_audio(self, dubbing_id: str, target_lang: str) -> bytes:
        """Get dubbed audio data"""
        audio_generator = self.client.dubbing.audio.get(dubbing_id, target_lang)
        audio_data = b''.join(audio_generator)
        return audio_data
    
    def wait_for_dubbing(self, dubbing_id: str, target_lang: str, 
                        max_wait: int = 300, poll_interval: int = 5) -> bytes:
        """
        Wait for dubbing to complete and return audio.
        
        Args:
            dubbing_id: Dubbing job ID
            target_lang: Target language code
            max_wait: Maximum wait time in seconds
            poll_interval: Polling interval in seconds
        
        Returns:
            Dubbed audio data
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            status = self.get_dubbing_status(dubbing_id)
            
            if status == "dubbed":
                return self.get_dubbed_audio(dubbing_id, target_lang)
            elif status in ["failed", "error"]:
                raise Exception(f"Dubbing failed with status: {status}")
            
            time.sleep(poll_interval)
        
        raise TimeoutError(f"Dubbing did not complete within {max_wait} seconds")
    
    def text_to_dialogue(self, inputs: List[Dict[str, str]], 
                         model_id: str = None) -> bytes:
        """
        Generate dialogue from text inputs.
        
        Args:
            inputs: List of dialogue entries with 'text' and 'voice_id'
            model_id: Model ID to use
        
        Returns:
            Audio data containing dialogue
        """
        kwargs = {}
        if model_id:
            kwargs['model_id'] = model_id
        
        audio_generator = self.client.text_to_dialogue.convert(
            inputs=inputs,
            **kwargs
        )
        
        audio_data = b''.join(audio_generator)
        return audio_data
    
    def compose_music(self, prompt: str, duration_ms: int = None,
                      composition_plan: str = None) -> bytes:
        """
        Compose music from text prompt.
        
        Args:
            prompt: Description of the music to generate
            duration_ms: Duration in milliseconds
            composition_plan: Optional composition plan
        
        Returns:
            Audio data containing generated music
        """
        kwargs = {}
        if duration_ms:
            kwargs['music_length_ms'] = duration_ms
        if composition_plan:
            kwargs['composition_plan'] = composition_plan
        
        audio_generator = self.client.music.compose(
            prompt=prompt,
            **kwargs
        )
        
        audio_data = b''.join(audio_generator)
        return audio_data
