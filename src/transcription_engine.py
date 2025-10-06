"""
Transcription Engine Module
Handles transcription using OpenAI Whisper
"""

import whisper
import os
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")


class TranscriptionEngine:
    def __init__(self, settings_manager):
        self.settings_manager = settings_manager
        self.model = None
        self.model_name = None
        self.load_model()
    
    def load_model(self):
        """Load Whisper model"""
        try:
            model_name = self.settings_manager.get_setting("model", "base")
            
            # Only reload if model changed
            if self.model is None or self.model_name != model_name:
                print(f"Loading Whisper model: {model_name}")
                self.model = whisper.load_model(model_name)
                self.model_name = model_name
                print(f"Model {model_name} loaded successfully")
            
            return True
            
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            return False
    
    def get_language_code(self, language_name):
        """Convert language name to Whisper language code"""
        language_map = {
            "English": "en",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Italian": "it",
            "Portuguese": "pt",
            "Chinese": "zh",
            "Japanese": "ja",
            "Auto-detect": None
        }
        
        return language_map.get(language_name, None)
    
    def transcribe(self, audio_file):
        """Transcribe audio file"""
        try:
            if not os.path.exists(audio_file):
                print(f"Audio file not found: {audio_file}")
                return None
            
            # Ensure model is loaded
            if self.model is None:
                self.load_model()
            
            if self.model is None:
                print("Failed to load Whisper model")
                return None
            
            # Get language setting
            language_name = self.settings_manager.get_setting("language", "English")
            language_code = self.get_language_code(language_name)
            
            print(f"Transcribing audio file: {audio_file}")
            print(f"Language: {language_name} ({language_code})")
            
            # Transcribe with Whisper
            if language_code:
                result = self.model.transcribe(
                    audio_file,
                    language=language_code,
                    fp16=False  # Use FP32 for better CPU compatibility
                )
            else:
                # Auto-detect language
                result = self.model.transcribe(
                    audio_file,
                    fp16=False
                )
            
            print("Transcription completed")
            
            # Clean up temporary audio file
            try:
                os.remove(audio_file)
            except:
                pass
            
            return result
            
        except Exception as e:
            print(f"Transcription error: {e}")
            import traceback
            traceback.print_exc()
            return None
