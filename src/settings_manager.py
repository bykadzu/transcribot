"""
Settings Manager Module
Handles application settings and configuration
"""

import json
import os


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
        """Get default settings"""
        return {
            "language": "English",
            "model": "base",
            "autosave": True,
            "audio_device": "Default",
            "sample_rate": 16000,
            "export_format": "Text (.txt)",
            "include_timestamps": True
        }
    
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
