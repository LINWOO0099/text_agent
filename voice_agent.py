#!/usr/bin/env python3
"""
Voice Agent Module
Text-to-Speech and Speech-to-Text functionality
"""

import io
import os
import logging
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


class VoiceAgent:
    """Voice processing agent for text-to-speech and speech-to-text."""

    def __init__(self, language: str = 'en', slow: bool = False):
        """
        Initialize the Voice Agent.
        
        Args:
            language: Language code for TTS (default: 'en')
            slow: Slower speech rate for clarity (default: False)
        """
        self.language = language
        self.slow = slow
        self.tts_engine = None
        self._init_tts()

    def _init_tts(self):
        """Initialize Text-to-Speech engine."""
        try:
            from gtts import gTTS
            self.tts_engine = gTTS
            logger.info("gTTS engine initialized successfully")
        except ImportError:
            logger.warning("gTTS not installed. TTS features will be limited.")
            self.tts_engine = None

    def text_to_speech(self, text: str, lang: Optional[str] = None) -> Tuple[bool, bytes]:
        """
        Convert text to speech audio.
        
        Args:
            text: Text to convert to speech
            lang: Language code (overrides default)
            
        Returns:
            Tuple of (success, audio_bytes or error_message)
        """
        if not self.tts_engine:
            return False, "TTS engine not available. Please install gTTS: pip install gTTS"

        try:
            language = lang or self.language
            tts = self.tts_engine(text=text, lang=language, slow=self.slow)
            
            # Save to bytes buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            logger.info(f"Generated speech for {len(text)} characters")
            return True, audio_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return False, f"Error generating speech: {str(e)}"

    def text_to_speech_file(self, text: str, output_path: str, lang: Optional[str] = None) -> Tuple[bool, str]:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to convert to speech
            output_path: Path to save the audio file
            lang: Language code (overrides default)
            
        Returns:
            Tuple of (success, message)
        """
        if not self.tts_engine:
            return False, "TTS engine not available"

        try:
            language = lang or self.language
            tts = self.tts_engine(text=text, lang=language, slow=self.slow)
            
            # Ensure directory exists
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            tts.save(output_path)
            logger.info(f"Saved speech to {output_path}")
            return True, f"Audio saved to {output_path}"
            
        except Exception as e:
            logger.error(f"TTS file save error: {e}")
            return False, f"Error saving audio: {str(e)}"

    def get_supported_languages(self) -> dict:
        """Return supported languages for TTS."""
        return {
            'en': 'English',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh': 'Chinese (Mandarin)',
            'ar': 'Arabic',
            'hi': 'Hindi',
        }

    def speak(self, text: str, lang: Optional[str] = None) -> Tuple[bool, str]:
        """
        Speak text aloud (requires system audio).
        Note: This generates a temp file. For playback, use the API endpoint.
        
        Args:
            text: Text to speak
            lang: Language code
            
        Returns:
            Tuple of (success, message)
        """
        try:
            import tempfile
            import os
            
            # Generate audio to temp file
            success, result = self.text_to_speech(text, lang)
            if not success:
                return False, result

            # Save to temp file
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                f.write(result)
                temp_path = f.name

            return True, f"Audio saved to {temp_path} (play manually)"
                
        except Exception as e:
            logger.error(f"Speak error: {e}")
            return False, f"Error: {str(e)}"

    def speech_to_text(self, audio_file: bytes, language: str = 'en-US') -> Tuple[bool, str]:
        """
        Convert speech audio to text.
        
        Args:
            audio_file: Audio file bytes (WAV/MP3 format)
            language: Language code for recognition
            
        Returns:
            Tuple of (success, transcribed_text or error_message)
        """
        try:
            import speech_recognition as sr
            
            recognizer = sr.Recognizer()
            
            # Create audio from bytes
            audio = sr.AudioData(audio_file, 
                                sample_rate=44100, 
                                sample_width=2, 
                                frame_count=-1)
            
            # Use Google's free speech recognition
            text = recognizer.recognize_google(audio, language=language)
            logger.info(f"Transcribed: {text}")
            return True, text
            
        except ImportError:
            return False, "SpeechRecognition not installed. pip install SpeechRecognition"
        except sr.UnknownValueError:
            return False, "Could not understand audio"
        except sr.RequestError as e:
            return False, f"Speech recognition service error: {str(e)}"
        except Exception as e:
            logger.error(f"STT error: {e}")
            return False, f"Error transcribing audio: {str(e)}"

    def speech_to_text_file(self, audio_path: str, language: str = 'en-US') -> Tuple[bool, str]:
        """
        Convert speech audio file to text.
        
        Args:
            audio_path: Path to audio file (WAV format preferred)
            language: Language code for recognition
            
        Returns:
            Tuple of (success, transcribed_text or error_message)
        """
        try:
            import speech_recognition as sr
            
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(audio_path) as source:
                audio = recognizer.record(source)
            
            text = recognizer.recognize_google(audio, language=language)
            logger.info(f"Transcribed: {text}")
            return True, text
            
        except FileNotFoundError:
            return False, f"Audio file not found: {audio_path}"
        except ImportError:
            return False, "SpeechRecognition not installed"
        except sr.UnknownValueError:
            return False, "Could not understand audio"
        except sr.RequestError as e:
            return False, f"Speech recognition service error: {str(e)}"
        except Exception as e:
            logger.error(f"STT file error: {e}")
            return False, f"Error transcribing audio: {str(e)}"


# Global voice agent instance
voice_agent = VoiceAgent()


if __name__ == '__main__':
    # Test the voice agent
    logging.basicConfig(level=logging.INFO)
    
    print("🎤 Voice Agent Test")
    print("=" * 40)
    
    # Test TTS
    test_text = "Hello! I am your voice-enabled text agent."
    print(f"\n📝 Text: {test_text}")
    
    success, result = voice_agent.text_to_speech(test_text)
    if success:
        print(f"✅ Generated {len(result)} bytes of audio")
        
        # Save to file for testing
        with open('test_speech.mp3', 'wb') as f:
            f.write(result)
        print("💾 Saved to test_speech.mp3")
    else:
        print(f"❌ Error: {result}")
    
    # Show supported languages
    print("\n🌍 Supported Languages:")
    for code, name in voice_agent.get_supported_languages().items():
        print(f"  {code}: {name}")
