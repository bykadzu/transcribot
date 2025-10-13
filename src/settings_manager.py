"""
Settings Manager Module
Handles application settings and configuration
"""

import json
import os
from platform_utils import get_platform_specific_settings, is_macos, is_windows, is_linux


class SettingsManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.settings_file = os.path.join(self.data_dir, "settings.json")
        self.settings = self.load_settings()
    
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
            "appearance_mode": "dark",  # Theme: dark, light, or system
            "color_scheme": "purple",  # Color scheme: purple, blue, green, dark-blue
            # Background mode settings
            "enable_global_hotkey": True,  # Enable global hotkeys
            "global_hotkey": "ctrl+shift+r",  # Global recording hotkey
            "recording_mode": "toggle",  # Recording mode: "toggle" or "hold"
            "start_minimized": False,  # Start minimized to tray
            "minimize_to_tray": True,  # Minimize to tray instead of taskbar
            "show_notifications": True,  # Show system notifications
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
            "ai_lmstudio_endpoint": "http://localhost:1234/v1/chat/completions"
        }
        
        # Apply platform-specific settings
        platform_settings = get_platform_specific_settings()
        settings.update(platform_settings)
        
        return settings
    
    def save_settings(self):
        """Save settings to JSON file"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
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
