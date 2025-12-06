"""
ElevenLabs Plugin Skills

This module provides transformation skills for ElevenLabs operations.
Each skill follows the pattern: (value: AgentValue, client: Component) -> AgentValue
"""

from typing import List
from io import BytesIO
from sidusai.plugins.elevenlabs.components import ElevenLabsClientComponent
from sidusai.plugins.elevenlabs.models import (
    TTSRequestValue, STTRequestValue, VoiceCloneRequestValue,
    DubbingRequestValue, DialogueRequestValue, MusicRequestValue
)


def text_to_speech_skill(value: TTSRequestValue, 
                        client: ElevenLabsClientComponent) -> TTSRequestValue:
    """
    Convert text to speech using ElevenLabs TTS.
    
    Args:
        value: TTSRequestValue with text and configuration
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated TTSRequestValue with audio_data populated
    """
    response = client.text_to_speech(
        text=value.text,
        voice_id=value.voice_id,
        model_id=value.model_id,
        output_format=value.output_format,
        **value.options
    )
    
    value.audio_data = response.audio_data
    value.metadata = response.metadata
    
    return value


def speech_to_text_skill(value: STTRequestValue,
                        client: ElevenLabsClientComponent) -> STTRequestValue:
    """
    Convert speech to text using ElevenLabs STT.
    
    Args:
        value: STTRequestValue with audio file and configuration
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated STTRequestValue with transcription populated
    """
    # Prepare audio file
    if value.audio_file is None and value.audio_path:
        with open(value.audio_path, 'rb') as f:
            value.audio_file = BytesIO(f.read())
    
    if value.audio_file is None:
        raise ValueError("Either audio_file or audio_path must be provided")
    
    response = client.speech_to_text(
        audio_file=value.audio_file,
        model_id=value.model_id,
        language_code=value.language_code,
        diarize=value.diarize,
        tag_audio_events=value.tag_audio_events
    )
    
    value.transcription = response.text
    value.speakers = response.speakers
    value.audio_events = response.audio_events
    value.detected_language = response.language_code
    
    return value


def clone_voice_skill(value: VoiceCloneRequestValue,
                     client: ElevenLabsClientComponent) -> VoiceCloneRequestValue:
    """
    Clone a voice from audio samples.
    
    Args:
        value: VoiceCloneRequestValue with name and audio files
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated VoiceCloneRequestValue with voice_id populated
    """
    # Prepare audio files
    files = value.audio_files.copy()
    
    if value.audio_paths:
        for path in value.audio_paths:
            with open(path, 'rb') as f:
                files.append(BytesIO(f.read()))
    
    if not files:
        raise ValueError("At least one audio file is required for voice cloning")
    
    response = client.clone_voice(
        name=value.name,
        files=files,
        description=value.description
    )
    
    value.voice_id = response.voice_id
    value.voice_name = response.name
    
    return value


def dubbing_skill(value: DubbingRequestValue,
                 client: ElevenLabsClientComponent) -> DubbingRequestValue:
    """
    Dub audio/video to target language.
    
    Args:
        value: DubbingRequestValue with audio file and target language
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated DubbingRequestValue with dubbed audio
    """
    # Prepare audio file
    if value.audio_file is None and value.audio_path:
        with open(value.audio_path, 'rb') as f:
            audio_data = f.read()
            value.audio_file = BytesIO(audio_data)
            # Set name attribute for the BytesIO object
            import os
            value.audio_file.name = os.path.basename(value.audio_path)
    
    if value.audio_file is None:
        raise ValueError("Either audio_file or audio_path must be provided")
    
    # Create dubbing job
    response = client.create_dubbing(
        audio_file=value.audio_file,
        target_lang=value.target_lang,
        source_lang=value.source_lang,
        num_speakers=value.num_speakers,
        watermark=value.watermark
    )
    
    value.dubbing_id = response.dubbing_id
    
    # Wait for dubbing to complete and get audio
    value.audio_data = client.wait_for_dubbing(
        dubbing_id=value.dubbing_id,
        target_lang=value.target_lang
    )
    
    return value


def text_to_dialogue_skill(value: DialogueRequestValue,
                          client: ElevenLabsClientComponent) -> DialogueRequestValue:
    """
    Generate dialogue from text inputs.
    
    Args:
        value: DialogueRequestValue with dialogue inputs
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated DialogueRequestValue with audio_data populated
    """
    if not value.inputs:
        raise ValueError("At least one dialogue input is required")
    
    audio_data = client.text_to_dialogue(
        inputs=value.inputs,
        model_id=value.model_id
    )
    
    value.audio_data = audio_data
    
    return value


def compose_music_skill(value: MusicRequestValue,
                       client: ElevenLabsClientComponent) -> MusicRequestValue:
    """
    Compose music from text prompt.
    
    Args:
        value: MusicRequestValue with prompt and configuration
        client: ElevenLabsClientComponent instance
    
    Returns:
        Updated MusicRequestValue with audio_data populated
    """
    if not value.prompt:
        raise ValueError("Prompt is required for music composition")
    
    audio_data = client.compose_music(
        prompt=value.prompt,
        duration_ms=value.duration_ms,
        composition_plan=value.composition_plan
    )
    
    value.audio_data = audio_data
    
    return value
