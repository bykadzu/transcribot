"""
TTS Manager Module
Handles text-to-speech using ElevenLabs API
"""

import requests
import json
import os
import tempfile
import pygame
import pyperclip
import keyboard
import time
import threading
from typing import Optional, Callable


class TTSManager:
    """
    Manages text-to-speech functionality using ElevenLabs API.

    Features:
    - Capture selected text from any application
    - Convert text to speech using ElevenLabs API
    - Play audio with high-quality voices
    - Support for multiple voice options
    """

    def __init__(self, settings_manager, logger=None):
        """
        Initialize the TTSManager.

        Args:
            settings_manager: Reference to SettingsManager for preferences
            logger: Optional logger instance for debugging
        """
        self.settings_manager = settings_manager
        self.logger = logger

        # ElevenLabs API configuration
        self.api_base_url = "https://api.elevenlabs.io/v1"
        self.api_key = None
        self.voice_id = None
        self.voices_cache = []

        # Audio playback
        self.is_playing = False
        self.is_enabled = False

        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.init()
            if self.logger:
                self.logger.info("TTSManager: pygame mixer initialized")
        except Exception as e:
            if self.logger:
                self.logger.error(f"TTSManager: Failed to initialize pygame mixer: {e}")

        # Load settings
        self.load_settings()

        if self.logger:
            self.logger.info("TTSManager initialized")

    def load_settings(self):
        """Load TTS settings from settings manager"""
        self.api_key = self.settings_manager.get_setting('elevenlabs_api_key', '')
        self.voice_id = self.settings_manager.get_setting('elevenlabs_voice_id', '')
        self.is_enabled = self.settings_manager.get_setting('enable_tts', False)

        if self.logger:
            self.logger.info(f"TTSManager: Settings loaded - Enabled: {self.is_enabled}, Has API Key: {bool(self.api_key)}")

    def is_configured(self) -> bool:
        """Check if TTS is properly configured"""
        return bool(self.api_key and self.voice_id and self.is_enabled)

    def get_available_voices(self) -> list:
        """
        Fetch available voices from ElevenLabs API.

        Returns:
            List of voice dictionaries with 'voice_id', 'name', and 'labels'
        """
        if not self.api_key:
            if self.logger:
                self.logger.warning("TTSManager: No API key configured")
            return []

        # Return cached voices if available
        if self.voices_cache:
            return self.voices_cache

        try:
            url = f"{self.api_base_url}/voices"
            headers = {
                "xi-api-key": self.api_key
            }

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                voices = data.get('voices', [])

                # Cache the voices
                self.voices_cache = [
                    {
                        'voice_id': voice['voice_id'],
                        'name': voice['name'],
                        'labels': voice.get('labels', {}),
                        'preview_url': voice.get('preview_url', '')
                    }
                    for voice in voices
                ]

                if self.logger:
                    self.logger.info(f"TTSManager: Fetched {len(self.voices_cache)} voices")

                return self.voices_cache
            else:
                if self.logger:
                    self.logger.error(f"TTSManager: Failed to fetch voices - Status {response.status_code}: {response.text}")
                return []

        except Exception as e:
            if self.logger:
                self.logger.error(f"TTSManager: Error fetching voices: {e}")
            return []

    def capture_selected_text(self) -> Optional[str]:
        """
        Capture selected text from the active application.

        Uses clipboard to get the selected text by simulating Ctrl+C.

        Returns:
            The captured text, or None if no text was captured
        """
        try:
            # Store current clipboard content to restore later
            original_clipboard = ""
            try:
                original_clipboard = pyperclip.paste()
            except:
                pass

            # Clear clipboard
            pyperclip.copy("")

            # Small delay to ensure clipboard is cleared
            time.sleep(0.1)

            # Simulate Ctrl+C to copy selected text
            keyboard.send('ctrl+c')

            # Wait for clipboard to be populated (increased delay)
            time.sleep(0.3)

            # Get the copied text
            selected_text = pyperclip.paste()

            # Restore original clipboard content (small delay before restore)
            time.sleep(0.1)
            try:
                if original_clipboard:
                    pyperclip.copy(original_clipboard)
            except:
                pass

            if selected_text and selected_text.strip() and selected_text != original_clipboard:
                if self.logger:
                    self.logger.info(f"TTSManager: Captured text ({len(selected_text)} chars)")
                return selected_text.strip()
            else:
                if self.logger:
                    self.logger.warning("TTSManager: No text was captured")
                return None

        except Exception as e:
            if self.logger:
                self.logger.error(f"TTSManager: Error capturing text: {e}")
            return None

    def text_to_speech(self, text: str) -> Optional[bytes]:
        """
        Convert text to speech using ElevenLabs API.

        Args:
            text: The text to convert to speech

        Returns:
            Audio data as bytes, or None if failed
        """
        if not self.is_configured():
            if self.logger:
                self.logger.warning("TTSManager: TTS not properly configured")
            return None

        try:
            url = f"{self.api_base_url}/text-to-speech/{self.voice_id}"
            headers = {
                "xi-api-key": self.api_key,
                "Content-Type": "application/json"
            }

            # API payload
            payload = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }

            if self.logger:
                self.logger.info(f"TTSManager: Converting {len(text)} chars to speech...")

            response = requests.post(url, headers=headers, json=payload, timeout=30)

            if response.status_code == 200:
                if self.logger:
                    self.logger.info(f"TTSManager: Successfully generated audio ({len(response.content)} bytes)")
                return response.content
            else:
                if self.logger:
                    self.logger.error(f"TTSManager: API error - Status {response.status_code}: {response.text}")
                return None

        except Exception as e:
            if self.logger:
                self.logger.error(f"TTSManager: Error generating speech: {e}")
            return None

    def play_audio(self, audio_data: bytes) -> bool:
        """
        Play audio data using pygame mixer.

        Args:
            audio_data: Audio data as bytes (MP3 format)

        Returns:
            True if playback started successfully, False otherwise
        """
        if self.is_playing:
            if self.logger:
                self.logger.warning("TTSManager: Already playing audio")
            return False

        try:
            # Create a temporary file for the audio
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            temp_file.write(audio_data)
            temp_file.close()

            # Load and play the audio
            pygame.mixer.music.load(temp_file.name)
            pygame.mixer.music.play()

            self.is_playing = True

            if self.logger:
                self.logger.info("TTSManager: Playing audio")

            # Start a thread to monitor playback and clean up
            def monitor_playback():
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)

                self.is_playing = False

                # Clean up temp file
                try:
                    os.unlink(temp_file.name)
                except:
                    pass

                if self.logger:
                    self.logger.info("TTSManager: Playback finished")

            threading.Thread(target=monitor_playback, daemon=True).start()

            return True

        except Exception as e:
            self.is_playing = False
            if self.logger:
                self.logger.error(f"TTSManager: Error playing audio: {e}")
            return False

    def stop_audio(self):
        """Stop audio playback"""
        if self.is_playing:
            try:
                pygame.mixer.music.stop()
                self.is_playing = False
                if self.logger:
                    self.logger.info("TTSManager: Audio stopped")
            except Exception as e:
                if self.logger:
                    self.logger.error(f"TTSManager: Error stopping audio: {e}")

    def speak_selected_text(self, callback: Optional[Callable] = None):
        """
        Main function to speak selected text.

        This is the function that should be called from hotkey.

        Args:
            callback: Optional callback function to call with status
        """
        if not self.is_configured():
            if self.logger:
                self.logger.warning("TTSManager: TTS not configured. Please set API key and voice.")
            if callback:
                callback(False, "TTS not configured")
            return

        def process():
            try:
                # Capture selected text
                text = self.capture_selected_text()

                if not text:
                    if self.logger:
                        self.logger.warning("TTSManager: No text selected")
                    if callback:
                        callback(False, "No text selected")
                    return

                # Convert to speech
                audio_data = self.text_to_speech(text)

                if not audio_data:
                    if self.logger:
                        self.logger.error("TTSManager: Failed to generate speech")
                    if callback:
                        callback(False, "Failed to generate speech")
                    return

                # Play audio
                success = self.play_audio(audio_data)

                if callback:
                    callback(success, "Playing" if success else "Failed to play")

            except Exception as e:
                if self.logger:
                    self.logger.error(f"TTSManager: Error in speak_selected_text: {e}")
                if callback:
                    callback(False, str(e))

        # Run in separate thread to avoid blocking
        threading.Thread(target=process, daemon=True).start()

    def test_voice(self, voice_id: str, test_text: str = "Hello, this is a test of the text to speech voice."):
        """
        Test a voice by speaking sample text.

        Args:
            voice_id: The voice ID to test
            test_text: Text to speak for testing
        """
        original_voice = self.voice_id
        self.voice_id = voice_id

        try:
            audio_data = self.text_to_speech(test_text)
            if audio_data:
                self.play_audio(audio_data)
        finally:
            self.voice_id = original_voice
