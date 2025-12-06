"""
ElevenLabs Plugin

This plugin provides comprehensive ElevenLabs AI audio capabilities including:
- Text-to-Speech (TTS)
- Speech-to-Text (STT)
- Voice Cloning
- Audio Dubbing
- Text-to-Dialogue
- Music Generation
"""

import sidusai as sai

__required_modules__ = ['elevenlabs', 'python-dotenv']
sai.utils.validate_modules(__required_modules__)

import sidusai.core.plugin as _cp
import sidusai.plugins.elevenlabs.skills as skills
import sidusai.plugins.elevenlabs.components as components
import sidusai.plugins.elevenlabs.models as models

__elevenlabs_agent_name__ = 'elevenlabs_agent'


class ElevenLabsPlugin(sai.AgentPlugin):
    """
    ElevenLabs plugin that provides AI audio capabilities to agents.
    """
    
    def __init__(self, api_key: str, **kwargs):
        """
        Initialize the ElevenLabs plugin.
        
        Args:
            api_key: ElevenLabs API key
            **kwargs: Additional configuration options
        """
        super().__init__()
        
        self.api_key = api_key
        self.config = kwargs
    
    def apply_plugin(self, agent: sai.Agent):
        """
        Apply the plugin to an agent by registering components and skills.
        
        Args:
            agent: The agent to apply the plugin to
        """
        # Register the ElevenLabs client component
        agent.add_component_builder(self._build_elevenlabs_client)
        
        # Register all skills
        agent.add_skill(skills.text_to_speech_skill)
        agent.add_skill(skills.speech_to_text_skill)
        agent.add_skill(skills.clone_voice_skill)
        agent.add_skill(skills.dubbing_skill)
        agent.add_skill(skills.text_to_dialogue_skill)
        agent.add_skill(skills.compose_music_skill)
    
    def _build_elevenlabs_client(self) -> components.ElevenLabsClientComponent:
        """Build and return the ElevenLabs client component"""
        return components.ElevenLabsClientComponent(
            api_key=self.api_key,
            **self.config
        )


class TTSTask(sai.CompletedAgentTask):
    """Task for text-to-speech conversion"""
    pass


class STTTask(sai.CompletedAgentTask):
    """Task for speech-to-text conversion"""
    pass


class VoiceCloneTask(sai.CompletedAgentTask):
    """Task for voice cloning"""
    pass


class DubbingTask(sai.CompletedAgentTask):
    """Task for audio dubbing"""
    pass


class DialogueTask(sai.CompletedAgentTask):
    """Task for dialogue generation"""
    pass


class MusicTask(sai.CompletedAgentTask):
    """Task for music composition"""
    pass


class ElevenLabsAgent(sai.Agent):
    """
    Standalone agent with ElevenLabs capabilities.
    Provides convenient methods for all ElevenLabs operations.
    """
    
    def __init__(self, api_key: str, **kwargs):
        """
        Initialize the ElevenLabs agent.
        
        Args:
            api_key: ElevenLabs API key
            **kwargs: Additional configuration options
        """
        super().__init__(__elevenlabs_agent_name__)
        
        # Apply the plugin
        plugin = ElevenLabsPlugin(api_key=api_key, **kwargs)
        plugin.apply_plugin(self)
        
        # Register tasks
        self._register_tasks()
    
    def _register_tasks(self):
        """Register all task types with their skills"""
        # TTS task
        tts_skills = [skills.text_to_speech_skill]
        tts_skill_names = _cp.build_and_register_task_skill_names(tts_skills, self)
        self.task_registration(TTSTask, skill_names=tts_skill_names)
        
        # STT task
        stt_skills = [skills.speech_to_text_skill]
        stt_skill_names = _cp.build_and_register_task_skill_names(stt_skills, self)
        self.task_registration(STTTask, skill_names=stt_skill_names)
        
        # Voice Clone task
        clone_skills = [skills.clone_voice_skill]
        clone_skill_names = _cp.build_and_register_task_skill_names(clone_skills, self)
        self.task_registration(VoiceCloneTask, skill_names=clone_skill_names)
        
        # Dubbing task
        dubbing_skills = [skills.dubbing_skill]
        dubbing_skill_names = _cp.build_and_register_task_skill_names(dubbing_skills, self)
        self.task_registration(DubbingTask, skill_names=dubbing_skill_names)
        
        # Dialogue task
        dialogue_skills = [skills.text_to_dialogue_skill]
        dialogue_skill_names = _cp.build_and_register_task_skill_names(dialogue_skills, self)
        self.task_registration(DialogueTask, skill_names=dialogue_skill_names)
        
        # Music task
        music_skills = [skills.compose_music_skill]
        music_skill_names = _cp.build_and_register_task_skill_names(music_skills, self)
        self.task_registration(MusicTask, skill_names=music_skill_names)
    
    def text_to_speech(self, text: str, voice_id: str = None, model_id: str = None,
                       output_format: str = None, handler=None, **kwargs):
        """
        Convert text to speech.
        
        Args:
            text: Text to convert
            voice_id: Voice ID to use
            model_id: Model ID
            output_format: Audio format
            handler: Optional completion handler
            **kwargs: Additional options
        
        Returns:
            Task instance
        """
        value = models.TTSRequestValue(
            text=text,
            voice_id=voice_id,
            model_id=model_id,
            output_format=output_format,
            **kwargs
        )
        
        task = TTSTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
    
    def speech_to_text(self, audio_file=None, audio_path: str = None,
                       model_id: str = None, language_code: str = None,
                       diarize: bool = False, tag_audio_events: bool = False,
                       handler=None):
        """
        Convert speech to text.
        
        Args:
            audio_file: Audio file as BytesIO
            audio_path: Path to audio file
            model_id: Model ID
            language_code: Language code
            diarize: Whether to annotate speakers
            tag_audio_events: Whether to tag audio events
            handler: Optional completion handler
        
        Returns:
            Task instance
        """
        value = models.STTRequestValue(
            audio_file=audio_file,
            audio_path=audio_path,
            model_id=model_id,
            language_code=language_code,
            diarize=diarize,
            tag_audio_events=tag_audio_events
        )
        
        task = STTTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
    
    def clone_voice(self, name: str, audio_files=None, audio_paths=None,
                    description: str = None, handler=None):
        """
        Clone a voice from audio samples.
        
        Args:
            name: Name for the cloned voice
            audio_files: List of audio files as BytesIO
            audio_paths: List of paths to audio files
            description: Optional description
            handler: Optional completion handler
        
        Returns:
            Task instance
        """
        value = models.VoiceCloneRequestValue(
            name=name,
            audio_files=audio_files or [],
            audio_paths=audio_paths or [],
            description=description
        )
        
        task = VoiceCloneTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
    
    def dub_audio(self, audio_file=None, audio_path: str = None,
                  target_lang: str = None, source_lang: str = None,
                  num_speakers: int = None, watermark: bool = False,
                  handler=None):
        """
        Dub audio to target language.
        
        Args:
            audio_file: Audio file as BytesIO
            audio_path: Path to audio file
            target_lang: Target language code
            source_lang: Source language code
            num_speakers: Number of speakers
            watermark: Whether to add watermark
            handler: Optional completion handler
        
        Returns:
            Task instance
        """
        value = models.DubbingRequestValue(
            audio_file=audio_file,
            audio_path=audio_path,
            target_lang=target_lang,
            source_lang=source_lang,
            num_speakers=num_speakers,
            watermark=watermark
        )
        
        task = DubbingTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
    
    def generate_dialogue(self, inputs, model_id: str = None, handler=None):
        """
        Generate dialogue from text inputs.
        
        Args:
            inputs: List of dialogue entries with 'text' and 'voice_id'
            model_id: Model ID
            handler: Optional completion handler
        
        Returns:
            Task instance
        """
        value = models.DialogueRequestValue(
            inputs=inputs,
            model_id=model_id
        )
        
        task = DialogueTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
    
    def compose_music(self, prompt: str, duration_ms: int = None,
                     composition_plan: str = None, handler=None):
        """
        Compose music from text prompt.
        
        Args:
            prompt: Description of the music to generate
            duration_ms: Duration in milliseconds
            composition_plan: Optional composition plan
            handler: Optional completion handler
        
        Returns:
            Task instance
        """
        value = models.MusicRequestValue(
            prompt=prompt,
            duration_ms=duration_ms,
            composition_plan=composition_plan
        )
        
        task = MusicTask(self).data(value)
        if handler:
            task.then(handler)
        
        self.task_execute(task)
        return task
