"""
ElevenLabs Plugin Demo Application

This interactive demo showcases all features of the ElevenLabs plugin:
- Text-to-Speech (TTS)
- Speech-to-Text (STT)
- Voice Cloning
- Audio Dubbing
- Text-to-Dialogue
- Music Generation
"""

import os
import sys
import time
from io import BytesIO

# Add parent directory to path to import sidusai
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import sidusai as sai
from sidusai.plugins.elevenlabs import ElevenLabsAgent
from sidusai.plugins.elevenlabs.models import (
    TTSRequestValue, STTRequestValue, VoiceCloneRequestValue,
    DubbingRequestValue, DialogueRequestValue, MusicRequestValue
)

# Import configuration
try:
    import config
    API_KEY = config.ELEVENLABS_API_KEY
    DEFAULT_VOICE_ID = config.DEFAULT_VOICE_ID
    VOICE_ID_FEMALE = config.VOICE_ID_FEMALE
    VOICE_ID_MALE = config.VOICE_ID_MALE
    OUTPUT_DIR = config.OUTPUT_DIR
    TEST_AUDIO_DIR = config.TEST_AUDIO_DIR
except ImportError:
    print("⚠️  config.py not found. Using environment variables.")
    from dotenv import load_dotenv
    load_dotenv()
    
    API_KEY = os.getenv('ELEVENLABS_API_KEY')
    DEFAULT_VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"
    VOICE_ID_FEMALE = "21m00Tcm4TlvDq8ikWAM"
    VOICE_ID_MALE = "pNInz6obpgDQGcFmaJgB"
    OUTPUT_DIR = "outputs"
    TEST_AUDIO_DIR = "test_audio"

# Ensure output directories exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEST_AUDIO_DIR, exist_ok=True)

# Validate API key
if not API_KEY or API_KEY == "your_api_key_here":
    print("❌ ERROR: ElevenLabs API key not configured!")
    print("\nPlease set your API key using one of these methods:")
    print("1. Copy config.example.py to config.py and add your key")
    print("2. Create a .env file with ELEVENLABS_API_KEY=your_key")
    print("3. Set the ELEVENLABS_API_KEY environment variable")
    print("\nGet your API key from: https://elevenlabs.io/app/settings/api-keys")
    sys.exit(1)


class ElevenLabsDemo:
    """Interactive demo for ElevenLabs plugin"""
    
    def __init__(self):
        """Initialize the demo with an ElevenLabs agent"""
        print("\n🔧 Initializing ElevenLabs Agent...")
        self.agent = ElevenLabsAgent(api_key=API_KEY)
        self.agent.start()
        print("✅ Agent initialized successfully!")
        
        # Track completion
        self.task_complete = False
        self.result_value = None
    
    def wait_for_task(self, timeout=300):
        """Wait for a task to complete"""
        start_time = time.time()
        while not self.task_complete:
            if time.time() - start_time > timeout:
                print("⚠️  Task timed out")
                break
            time.sleep(0.1)
        
        self.task_complete = False
        return self.result_value
    
    def on_complete(self, value):
        """Callback for task completion"""
        self.result_value = value
        self.task_complete = True
    
    def demo_text_to_speech(self):
        """Demo 1: Text-to-Speech"""
        print("\n" + "="*60)
        print("📢 DEMO 1: Text-to-Speech (TTS)")
        print("="*60)
        
        text = input("\n📝 Enter text to convert to speech (or press Enter for default): ").strip()
        if not text:
            text = "Hello! This is a demonstration of the ElevenLabs text-to-speech capability. The voice quality is remarkably natural and expressive."
        
        print(f"\n🎯 Converting text to speech...")
        print(f"   Text: {text[:50]}{'...' if len(text) > 50 else ''}")
        print(f"   Voice ID: {DEFAULT_VOICE_ID}")
        
        self.agent.text_to_speech(
            text=text,
            voice_id=DEFAULT_VOICE_ID,
            handler=self.on_complete
        )
        
        result = self.wait_for_task()
        
        if result and result.audio_data:
            output_path = os.path.join(OUTPUT_DIR, "tts_output.mp3")
            with open(output_path, 'wb') as f:
                f.write(result.audio_data)
            
            print(f"\n✅ Success! Audio saved to: {output_path}")
            print(f"   Size: {len(result.audio_data)} bytes")
            
            # Try to play the audio
            try:
                from elevenlabs.play import play
                print("\n🔊 Playing audio...")
                play(BytesIO(result.audio_data))
            except Exception as e:
                print(f"\n⚠️  Could not play audio: {e}")
                print("   (Install MPV/ffmpeg for playback support)")
        else:
            print("\n❌ Failed to generate speech")
    
    def demo_speech_to_text(self):
        """Demo 2: Speech-to-Text"""
        print("\n" + "="*60)
        print("🎤 DEMO 2: Speech-to-Text (STT)")
        print("="*60)
        
        # Check for test audio files
        audio_files = [f for f in os.listdir(TEST_AUDIO_DIR) if f.endswith(('.mp3', '.wav', '.m4a'))]
        
        if not audio_files:
            print("\n⚠️  No audio files found in test_audio/")
            print("\nYou can:")
            print("1. Place an audio file in the test_audio/ directory")
            print("2. Use this sample URL: https://storage.googleapis.com/eleven-public-cdn/audio/marketing/nicole.mp3")
            
            choice = input("\nDownload sample audio? (y/n): ").strip().lower()
            if choice == 'y':
                print("\n📥 Downloading sample audio...")
                import requests
                url = "https://storage.googleapis.com/eleven-public-cdn/audio/marketing/nicole.mp3"
                response = requests.get(url)
                
                sample_path = os.path.join(TEST_AUDIO_DIR, "sample.mp3")
                with open(sample_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"✅ Downloaded to: {sample_path}")
                audio_path = sample_path
            else:
                return
        else:
            print("\n📁 Available audio files:")
            for i, f in enumerate(audio_files, 1):
                print(f"   {i}. {f}")
            
            choice = input("\nSelect file number (or press Enter for first): ").strip()
            idx = int(choice) - 1 if choice.isdigit() else 0
            audio_path = os.path.join(TEST_AUDIO_DIR, audio_files[idx])
        
        print(f"\n🎯 Transcribing audio: {os.path.basename(audio_path)}")
        print("   Features: Speaker diarization + Audio event tagging")
        
        self.agent.speech_to_text(
            audio_path=audio_path,
            diarize=True,
            tag_audio_events=True,
            handler=self.on_complete
        )
        
        result = self.wait_for_task()
        
        if result and result.transcription:
            print(f"\n✅ Transcription complete!")
            print(f"\n📝 Text: {result.transcription}")
            
            if hasattr(result, 'detected_language') and result.detected_language:
                print(f"\n🌐 Detected language: {result.detected_language}")
            
            if hasattr(result, 'speakers') and result.speakers:
                print(f"\n👥 Speakers detected: {len(result.speakers)}")
                for speaker in result.speakers[:5]:  # Show first 5
                    print(f"   - {speaker}")
            
            # Save transcription
            output_path = os.path.join(OUTPUT_DIR, "stt_transcription.txt")
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Transcription:\n{result.transcription}\n\n")
                if hasattr(result, 'speakers') and result.speakers:
                    f.write(f"Speakers:\n")
                    for speaker in result.speakers:
                        f.write(f"- {speaker}\n")
            
            print(f"\n💾 Saved to: {output_path}")
        else:
            print("\n❌ Failed to transcribe audio")
    
    def demo_voice_cloning(self):
        """Demo 3: Voice Cloning"""
        print("\n" + "="*60)
        print("🎭 DEMO 3: Voice Cloning")
        print("="*60)
        
        print("\n⚠️  Note: Voice cloning requires audio samples of the target voice.")
        print("   Best results with 3-5 clear audio samples (1-3 minutes total).")
        
        # Check for audio files
        audio_files = [f for f in os.listdir(TEST_AUDIO_DIR) if f.endswith(('.mp3', '.wav', '.m4a'))]
        
        if not audio_files:
            print("\n❌ No audio files found in test_audio/")
            print("   Please add audio samples to test_audio/ directory first.")
            return
        
        print(f"\n📁 Found {len(audio_files)} audio files:")
        for i, f in enumerate(audio_files, 1):
            print(f"   {i}. {f}")
        
        # Select files
        selection = input("\nEnter file numbers to use (comma-separated, e.g., 1,2): ").strip()
        if not selection:
            print("❌ No files selected")
            return
        
        try:
            indices = [int(x.strip()) - 1 for x in selection.split(',')]
            selected_files = [os.path.join(TEST_AUDIO_DIR, audio_files[i]) for i in indices]
        except (ValueError, IndexError):
            print("❌ Invalid selection")
            return
        
        voice_name = input("\n📝 Enter name for the cloned voice: ").strip()
        if not voice_name:
            voice_name = "Custom Voice Clone"
        
        description = input("📝 Enter description (optional): ").strip()
        
        print(f"\n🎯 Cloning voice '{voice_name}' from {len(selected_files)} file(s)...")
        
        self.agent.clone_voice(
            name=voice_name,
            audio_paths=selected_files,
            description=description or None,
            handler=self.on_complete
        )
        
        result = self.wait_for_task(timeout=120)
        
        if result and result.voice_id:
            print(f"\n✅ Voice cloned successfully!")
            print(f"   Voice ID: {result.voice_id}")
            print(f"   Name: {result.voice_name}")
            
            # Save voice info
            output_path = os.path.join(OUTPUT_DIR, "voice_clone_info.txt")
            with open(output_path, 'w') as f:
                f.write(f"Voice Name: {result.voice_name}\n")
                f.write(f"Voice ID: {result.voice_id}\n")
                f.write(f"Description: {description}\n")
                f.write(f"Created from {len(selected_files)} audio samples\n")
            
            print(f"\n💾 Voice info saved to: {output_path}")
            print("\n💡 You can now use this voice ID in text-to-speech!")
        else:
            print("\n❌ Failed to clone voice")
    
    def demo_dubbing(self):
        """Demo 4: Audio Dubbing"""
        print("\n" + "="*60)
        print("🌍 DEMO 4: Audio Dubbing")
        print("="*60)
        
        # Check for audio files
        audio_files = [f for f in os.listdir(TEST_AUDIO_DIR) if f.endswith(('.mp3', '.wav', '.m4a'))]
        
        if not audio_files:
            print("\n⚠️  No audio files found in test_audio/")
            choice = input("\nDownload sample audio? (y/n): ").strip().lower()
            if choice == 'y':
                print("\n📥 Downloading sample audio...")
                import requests
                url = "https://storage.googleapis.com/eleven-public-cdn/audio/marketing/nicole.mp3"
                response = requests.get(url)
                
                sample_path = os.path.join(TEST_AUDIO_DIR, "sample_for_dubbing.mp3")
                with open(sample_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"✅ Downloaded to: {sample_path}")
                audio_path = sample_path
            else:
                return
        else:
            print("\n📁 Available audio files:")
            for i, f in enumerate(audio_files, 1):
                print(f"   {i}. {f}")
            
            choice = input("\nSelect file number (or press Enter for first): ").strip()
            idx = int(choice) - 1 if choice.isdigit() else 0
            audio_path = os.path.join(TEST_AUDIO_DIR, audio_files[idx])
        
        # Select target language
        print("\n🌐 Common target languages:")
        languages = {
            '1': ('es', 'Spanish'),
            '2': ('fr', 'French'),
            '3': ('de', 'German'),
            '4': ('it', 'Italian'),
            '5': ('pt', 'Portuguese'),
            '6': ('ja', 'Japanese'),
            '7': ('ko', 'Korean'),
            '8': ('zh', 'Chinese')
        }
        
        for key, (code, name) in languages.items():
            print(f"   {key}. {name} ({code})")
        
        lang_choice = input("\nSelect target language (or press Enter for Spanish): ").strip()
        target_lang = languages.get(lang_choice, ('es', 'Spanish'))[0]
        target_name = languages.get(lang_choice, ('es', 'Spanish'))[1]
        
        print(f"\n🎯 Dubbing to {target_name} ({target_lang})...")
        print(f"   Source: {os.path.basename(audio_path)}")
        print("   ⏳ This may take a few minutes...")
        
        self.agent.dub_audio(
            audio_path=audio_path,
            target_lang=target_lang,
            handler=self.on_complete
        )
        
        result = self.wait_for_task(timeout=300)
        
        if result and result.audio_data:
            output_path = os.path.join(OUTPUT_DIR, f"dubbed_audio_{target_lang}.mp3")
            with open(output_path, 'wb') as f:
                f.write(result.audio_data)
            
            print(f"\n✅ Dubbing complete!")
            print(f"   Dubbing ID: {result.dubbing_id}")
            print(f"   Output: {output_path}")
            print(f"   Size: {len(result.audio_data)} bytes")
            
            # Try to play
            try:
                from elevenlabs.play import play
                print("\n🔊 Playing dubbed audio...")
                play(BytesIO(result.audio_data))
            except Exception as e:
                print(f"\n⚠️  Could not play audio: {e}")
        else:
            print("\n❌ Failed to dub audio")
    
    def demo_dialogue(self):
        """Demo 5: Text-to-Dialogue"""
        print("\n" + "="*60)
        print("💬 DEMO 5: Text-to-Dialogue")
        print("="*60)
        
        print("\n📝 Create a conversation between two speakers.")
        print("   Use emotion markers like [cheerfully], [sadly], [whispering], etc.")
        
        use_default = input("\nUse default conversation? (y/n): ").strip().lower()
        
        if use_default == 'y' or use_default == '':
            inputs = [
                {
                    "text": "[cheerfully] Hey there! How's your day going?",
                    "voice_id": VOICE_ID_FEMALE
                },
                {
                    "text": "[calmly] It's going well, thank you for asking! Just working on some exciting new projects.",
                    "voice_id": VOICE_ID_MALE
                },
                {
                    "text": "[curiously] Oh really? What kind of projects?",
                    "voice_id": VOICE_ID_FEMALE
                },
                {
                    "text": "[enthusiastically] I'm building an AI voice assistant using ElevenLabs! The voice quality is incredible.",
                    "voice_id": VOICE_ID_MALE
                }
            ]
        else:
            inputs = []
            print("\n📝 Enter dialogue lines (type 'done' when finished):")
            print(f"   Voice 1 ID: {VOICE_ID_FEMALE}")
            print(f"   Voice 2 ID: {VOICE_ID_MALE}")
            
            speaker = 1
            while True:
                line = input(f"\nSpeaker {speaker}: ").strip()
                if line.lower() == 'done':
                    break
                if line:
                    voice_id = VOICE_ID_FEMALE if speaker == 1 else VOICE_ID_MALE
                    inputs.append({"text": line, "voice_id": voice_id})
                    speaker = 2 if speaker == 1 else 1
        
        if not inputs:
            print("❌ No dialogue entered")
            return
        
        print(f"\n🎯 Generating dialogue with {len(inputs)} exchanges...")
        
        self.agent.generate_dialogue(
            inputs=inputs,
            handler=self.on_complete
        )
        
        result = self.wait_for_task()
        
        if result and result.audio_data:
            output_path = os.path.join(OUTPUT_DIR, "dialogue_output.mp3")
            with open(output_path, 'wb') as f:
                f.write(result.audio_data)
            
            print(f"\n✅ Dialogue generated!")
            print(f"   Output: {output_path}")
            print(f"   Size: {len(result.audio_data)} bytes")
            
            # Try to play
            try:
                from elevenlabs.play import play
                print("\n🔊 Playing dialogue...")
                play(BytesIO(result.audio_data))
            except Exception as e:
                print(f"\n⚠️  Could not play audio: {e}")
        else:
            print("\n❌ Failed to generate dialogue")
    
    def demo_music(self):
        """Demo 6: Music Generation"""
        print("\n" + "="*60)
        print("🎵 DEMO 6: Music Generation")
        print("="*60)
        
        print("\n📝 Describe the music you want to generate.")
        print("   Include genre, mood, tempo, instruments, etc.")
        
        use_default = input("\nUse default prompt? (y/n): ").strip().lower()
        
        if use_default == 'y' or use_default == '':
            prompt = "Create an upbeat, energetic electronic dance track with driving synth melodies, powerful bass drops, and dynamic percussion. Tempo around 128 BPM with building energy and excitement."
        else:
            prompt = input("\n🎼 Music description: ").strip()
            if not prompt:
                print("❌ No prompt entered")
                return
        
        duration = input("\nDuration in seconds (default: 30): ").strip()
        duration_ms = int(duration) * 1000 if duration.isdigit() else 30000
        
        print(f"\n🎯 Composing music...")
        print(f"   Prompt: {prompt[:60]}{'...' if len(prompt) > 60 else ''}")
        print(f"   Duration: {duration_ms / 1000}s")
        print("   ⏳ This may take a minute...")
        
        self.agent.compose_music(
            prompt=prompt,
            duration_ms=duration_ms,
            handler=self.on_complete
        )
        
        result = self.wait_for_task(timeout=180)
        
        if result and result.audio_data:
            output_path = os.path.join(OUTPUT_DIR, "music_output.mp3")
            with open(output_path, 'wb') as f:
                f.write(result.audio_data)
            
            print(f"\n✅ Music generated!")
            print(f"   Output: {output_path}")
            print(f"   Size: {len(result.audio_data)} bytes")
            
            # Try to play
            try:
                from elevenlabs.play import play
                print("\n🔊 Playing music...")
                play(BytesIO(result.audio_data))
            except Exception as e:
                print(f"\n⚠️  Could not play audio: {e}")
        else:
            print("\n❌ Failed to generate music")
    
    def run_all_demos(self):
        """Run all demos in sequence"""
        print("\n" + "="*60)
        print("🚀 Running ALL Demos")
        print("="*60)
        
        demos = [
            ("Text-to-Speech", self.demo_text_to_speech),
            ("Speech-to-Text", self.demo_speech_to_text),
            ("Voice Cloning", self.demo_voice_cloning),
            ("Audio Dubbing", self.demo_dubbing),
            ("Text-to-Dialogue", self.demo_dialogue),
            ("Music Generation", self.demo_music)
        ]
        
        for i, (name, demo_func) in enumerate(demos, 1):
            print(f"\n\n{'='*60}")
            print(f"Running Demo {i}/{len(demos)}: {name}")
            print('='*60)
            time.sleep(1)
            
            try:
                demo_func()
            except Exception as e:
                print(f"\n❌ Error in {name}: {e}")
                import traceback
                traceback.print_exc()
            
            if i < len(demos):
                input("\nPress Enter to continue to next demo...")
        
        print("\n\n" + "="*60)
        print("✅ All demos completed!")
        print("="*60)
    
    def show_menu(self):
        """Display the main menu"""
        print("\n" + "="*60)
        print("🎙️  ELEVENLABS PLUGIN DEMO")
        print("="*60)
        print("\n1. Text-to-Speech Demo")
        print("2. Speech-to-Text Demo")
        print("3. Voice Cloning Demo")
        print("4. Audio Dubbing Demo")
        print("5. Text-to-Dialogue Demo")
        print("6. Music Generation Demo")
        print("7. Run All Demos")
        print("0. Exit")
        print("\n" + "="*60)
    
    def run(self):
        """Run the interactive demo"""
        try:
            while True:
                self.show_menu()
                choice = input("\nSelect option (0-7): ").strip()
                
                if choice == '0':
                    print("\n👋 Goodbye!")
                    break
                elif choice == '1':
                    self.demo_text_to_speech()
                elif choice == '2':
                    self.demo_speech_to_text()
                elif choice == '3':
                    self.demo_voice_cloning()
                elif choice == '4':
                    self.demo_dubbing()
                elif choice == '5':
                    self.demo_dialogue()
                elif choice == '6':
                    self.demo_music()
                elif choice == '7':
                    self.run_all_demos()
                else:
                    print("\n❌ Invalid option. Please try again.")
                
                if choice in ['1', '2', '3', '4', '5', '6']:
                    input("\n✅ Press Enter to return to menu...")
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Goodbye!")
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Stop the agent
            try:
                self.agent.stop()
            except:
                pass


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("🎙️  ELEVENLABS PLUGIN FOR SIDUSAI FRAMEWORK")
    print("="*60)
    print("\nThis demo showcases all ElevenLabs AI audio capabilities:")
    print("  ✓ Text-to-Speech (TTS)")
    print("  ✓ Speech-to-Text (STT)")
    print("  ✓ Voice Cloning")
    print("  ✓ Audio Dubbing")
    print("  ✓ Text-to-Dialogue")
    print("  ✓ Music Generation")
    
    # Create and run demo
    demo = ElevenLabsDemo()
    demo.run()


if __name__ == "__main__":
    main()
