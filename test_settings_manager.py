"""
Unit tests for SettingsManager module
"""

import unittest
from unittest.mock import Mock, patch
import json
import os
import tempfile
from src.settings_manager import SettingsManager


class TestSettingsManager(unittest.TestCase):
    """Test cases for SettingsManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Use temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        
        with patch('src.settings_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = self.temp_dir
            self.manager = SettingsManager()
    
    def tearDown(self):
        """Clean up after tests"""
        # Clean up temp directory
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test SettingsManager initialization"""
        self.assertIsNotNone(self.manager)
        self.assertIsInstance(self.manager.settings, dict)
    
    def test_default_settings(self):
        """Test default settings are loaded"""
        defaults = self.manager.get_default_settings()
        
        self.assertIn('language', defaults)
        self.assertIn('model', defaults)
        self.assertIn('autosave', defaults)
        self.assertEqual(defaults['language'], 'English')
        self.assertEqual(defaults['model'], 'base')
    
    def test_get_setting(self):
        """Test getting a setting value"""
        value = self.manager.get_setting('language')
        
        self.assertIsNotNone(value)
        self.assertEqual(value, 'English')
    
    def test_get_setting_with_default(self):
        """Test getting non-existent setting with default"""
        value = self.manager.get_setting('nonexistent', 'default_value')
        
        self.assertEqual(value, 'default_value')
    
    def test_set_setting(self):
        """Test setting a value"""
        result = self.manager.set_setting('language', 'Spanish')
        
        self.assertTrue(result)
        self.assertEqual(self.manager.get_setting('language'), 'Spanish')
    
    def test_set_multiple_settings(self):
        """Test setting multiple values"""
        self.manager.set_setting('language', 'French')
        self.manager.set_setting('model', 'large')
        
        self.assertEqual(self.manager.get_setting('language'), 'French')
        self.assertEqual(self.manager.get_setting('model'), 'large')
    
    def test_reset_settings(self):
        """Test resetting settings to defaults"""
        # Change some settings
        self.manager.set_setting('language', 'Spanish')
        self.manager.set_setting('model', 'large')
        
        # Reset
        result = self.manager.reset_settings()
        
        self.assertTrue(result)
        self.assertEqual(self.manager.get_setting('language'), 'English')
        self.assertEqual(self.manager.get_setting('model'), 'base')
    
    def test_save_and_load_settings(self):
        """Test saving and loading settings"""
        # Set custom values
        self.manager.set_setting('language', 'German')
        self.manager.set_setting('model', 'medium')
        
        # Save
        result = self.manager.save_settings()
        self.assertTrue(result)
        
        # Create new manager instance (should load saved data)
        with patch('src.settings_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = self.temp_dir
            new_manager = SettingsManager()
        
        # Should have loaded the custom settings
        self.assertEqual(new_manager.get_setting('language'), 'German')
        self.assertEqual(new_manager.get_setting('model'), 'medium')
    
    def test_load_settings_no_file(self):
        """Test loading settings when file doesn't exist"""
        # Create manager with non-existent file
        with patch('src.settings_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = tempfile.mkdtemp()
            manager = SettingsManager()
        
        # Should load defaults
        self.assertEqual(manager.get_setting('language'), 'English')
    
    def test_appearance_settings(self):
        """Test appearance-related settings"""
        self.manager.set_setting('appearance_mode', 'light')
        self.manager.set_setting('color_scheme', 'blue')
        
        self.assertEqual(self.manager.get_setting('appearance_mode'), 'light')
        self.assertEqual(self.manager.get_setting('color_scheme'), 'blue')
    
    def test_background_mode_settings(self):
        """Test background mode settings"""
        self.manager.set_setting('enable_global_hotkey', False)
        self.manager.set_setting('start_minimized', True)
        
        self.assertFalse(self.manager.get_setting('enable_global_hotkey'))
        self.assertTrue(self.manager.get_setting('start_minimized'))
    
    def test_audio_settings(self):
        """Test audio-related settings"""
        self.manager.set_setting('audio_device', 'Microphone 1')
        self.manager.set_setting('sample_rate', 48000)
        
        self.assertEqual(self.manager.get_setting('audio_device'), 'Microphone 1')
        self.assertEqual(self.manager.get_setting('sample_rate'), 48000)
    
    def test_diarization_settings(self):
        """Test speaker diarization settings"""
        self.manager.set_setting('enable_diarization', True)
        self.manager.set_setting('num_speakers', 3)
        
        self.assertTrue(self.manager.get_setting('enable_diarization'))
        self.assertEqual(self.manager.get_setting('num_speakers'), 3)


if __name__ == '__main__':
    unittest.main()
