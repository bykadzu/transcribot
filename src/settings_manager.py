"""
Settings Manager Module
Handles application settings and configuration
"""

import json
import os
import threading
from platform_utils import get_platform_specific_settings, is_macos, is_windows, is_linux


class SettingsManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(self.data_dir, exist_ok=True)

        self.settings_file = os.path.join(self.data_dir, "settings.json")
        self.settings = self.load_settings()
        self._save_lock = threading.Lock()  # Prevent concurrent writes
        self._pending_save = None  # Track pending save thread
    
    def load_settings(self):
        """Load settings from JSON file"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Return default settings
                return self.get_default_settings()
        except Exception as e:
            print(f"Error loading settings: {e}")
            return self.get_default_settings()
    
    def get_default_settings(self):
        """Get default settings with platform-specific values"""
        # Base settings
        settings = {
            "language": "English",
            "model": "base",
            "autosave": True,
            "audio_device": "Default",
            "sample_rate": 16000,
            "export_format": "Text (.txt)",
            "include_timestamps": True,
            "enable_diarization": False,
            "num_speakers": None,  # None for auto-detect
            "huggingface_token": "",  # HuggingFace token for speaker diarization
            "appearance_mode": "dark",  # Theme: dark, light, or system
            "color_scheme": "purple",  # Color scheme: purple, blue, green, dark-blue
            # Whisper transcription settings
            "whisper_mode": "local",  # "local" or "cloud" (OpenAI API)
            "whisper_cloud_model": "whisper-1",  # OpenAI Whisper API model
            # Background mode settings
            "enable_global_hotkey": True,  # Enable global hotkeys
            "global_hotkey": "ctrl+shift+r",  # Global recording hotkey
            "recording_mode": "toggle",  # Recording mode: "toggle" or "hold"
            "start_minimized": False,  # Start minimized to tray
            "minimize_to_tray": True,  # Minimize to tray instead of taskbar
            "show_notifications": True,  # Show system notifications
            # Quick Insert mode settings
            "enable_quick_insert": True,  # Enable quick insert mode with popup overlay
            "quick_insert_hotkey": "ctrl+shift+space",  # Quick insert hotkey
            "quick_insert_mode": "toggle",  # Quick insert mode: "toggle" or "hold"
            "quick_insert_method": "type",  # Text insertion method: "type" or "paste"
            "show_recording_overlay": True,  # Show glass UI overlay during recording
            "overlay_position": "bottom",  # Overlay position: "top", "center", or "bottom"
            "overlay_theme": "glass_dark",  # Overlay theme: "glass_dark" or "glass_light"
            # AI Enhancement settings
            "ai_provider": "openrouter",  # Default AI provider
            "ai_openrouter_api_key": "",
            "ai_openrouter_model": "openai/gpt-4o-mini",
            "ai_openai_api_key": "",
            "ai_openai_model": "gpt-4o-mini",
            "ai_anthropic_api_key": "",
            "ai_anthropic_model": "claude-sonnet-4",
            "ai_google_api_key": "",
            "ai_google_model": "gemini-2.5-pro",
            "ai_lmstudio_api_key": "not-needed",
            "ai_lmstudio_model": "local-model",
            "ai_lmstudio_endpoint": "http://localhost:1234/v1/chat/completions",
            # Text-to-Speech (TTS) settings
            "enable_tts": False,  # Enable TTS feature
            "elevenlabs_api_key": "",  # ElevenLabs API key
            "elevenlabs_voice_id": "",  # Selected voice ID
            "tts_hotkey": "ctrl+shift+t",  # TTS hotkey (default: Ctrl+Shift+T)
        }
        
        # Apply platform-specific settings
        platform_settings = get_platform_specific_settings()
        settings.update(platform_settings)
        
        return settings
    
    def save_settings(self, async_mode=True):
        """
        Save settings to JSON file

        Args:
            async_mode: If True, save in background thread (default). If False, save synchronously.
        """
        if async_mode:
            self._save_settings_async()
        else:
            self._save_settings_sync()
        return True

    def _save_settings_sync(self):
        """Synchronous save - blocks until complete"""
        try:
            with self._save_lock:
                with open(self.settings_file, 'w', encoding='utf-8') as f:
                    json.dump(self.settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False

    def _save_settings_async(self):
        """Asynchronous save - runs in background thread"""
        # Cancel any pending save
        if self._pending_save and self._pending_save.is_alive():
            # Let the previous save complete, then start new one
            pass

        # Create a copy of settings to save (prevent race conditions)
        settings_copy = self.settings.copy()

        def save_worker():
            try:
                with self._save_lock:
                    with open(self.settings_file, 'w', encoding='utf-8') as f:
                        json.dump(settings_copy, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"Error saving settings (async): {e}")

        self._pending_save = threading.Thread(target=save_worker, daemon=True)
        self._pending_save.start()
    
    def get_setting(self, key, default=None):
        """Get a specific setting"""
        return self.settings.get(key, default)
    
    def set_setting(self, key, value):
        """Set a specific setting"""
        try:
            self.settings[key] = value
            self.save_settings()
            return True
        except Exception as e:
            print(f"Error setting {key}: {e}")
            return False
    
    def reset_settings(self):
        """Reset all settings to defaults"""
        try:
            self.settings = self.get_default_settings()
            self.save_settings()
            return True
        except Exception as e:
            print(f"Error resetting settings: {e}")
            return False
