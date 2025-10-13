"""
Unit tests for AudioRecorder module
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import numpy as np
import os
import tempfile
from src.audio_recorder import AudioRecorder


class TestAudioRecorder(unittest.TestCase):
    """Test cases for AudioRecorder class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings_manager = Mock()
        self.settings_manager.get_setting = Mock(side_effect=self._mock_get_setting)
        self.recorder = AudioRecorder(self.settings_manager)
    
    def _mock_get_setting(self, key, default):
        """Mock settings manager get_setting method"""
        settings = {
            "sample_rate": 16000,
            "audio_device": "Default"
        }
        return settings.get(key, default)
    
    def tearDown(self):
        """Clean up after tests"""
        self.recorder.cleanup()
    
    @patch('src.audio_recorder.sd.query_devices')
    def test_get_input_devices(self, mock_query_devices):
        """Test getting list of input devices"""
        # Mock device list
        mock_query_devices.return_value = [
            {'name': 'Microphone 1', 'max_input_channels': 2, 'default_samplerate': 44100},
            {'name': 'Microphone 2', 'max_input_channels': 1, 'default_samplerate': 48000},
            {'name': 'Speaker', 'max_input_channels': 0, 'default_samplerate': 44100}
        ]
        
        devices = self.recorder.get_input_devices()
        
        # Should return only input devices (max_input_channels > 0)
        self.assertEqual(len(devices), 2)
        self.assertEqual(devices[0]['name'], 'Microphone 1')
        self.assertEqual(devices[1]['name'], 'Microphone 2')
    
    @patch('src.audio_recorder.sd.query_devices')
    def test_get_input_devices_error(self, mock_query_devices):
        """Test error handling when getting devices"""
        mock_query_devices.side_effect = Exception("Device error")
        
        devices = self.recorder.get_input_devices()
        
        # Should return empty list on error
        self.assertEqual(devices, [])
    
    def test_get_device_id_default(self):
        """Test getting device ID for default device"""
        device_id = self.recorder.get_device_id()
        
        # Default device should return None
        self.assertIsNone(device_id)
    
    @patch('src.audio_recorder.sd.query_devices')
    def test_get_device_id_specific(self, mock_query_devices):
        """Test getting device ID for specific device"""
        # Mock device list
        mock_query_devices.return_value = [
            {'name': 'Microphone 1', 'max_input_channels': 2, 'default_samplerate': 44100},
            {'name': 'Microphone 2', 'max_input_channels': 1, 'default_samplerate': 48000}
        ]
        
        # Set specific device
        self.settings_manager.get_setting = Mock(return_value="Microphone 2")
        
        device_id = self.recorder.get_device_id()
        
        # Should return ID of Microphone 2
        self.assertEqual(device_id, 1)
    
    def test_audio_callback(self):
        """Test audio callback function"""
        self.recorder.recording = True
        self.recorder.audio_data = []
        
        # Simulate audio data
        test_data = np.random.rand(1024, 1).astype('float32')
        
        self.recorder.audio_callback(test_data, 1024, None, None)
        
        # Should append data to audio_data
        self.assertEqual(len(self.recorder.audio_data), 1)
        np.testing.assert_array_equal(self.recorder.audio_data[0], test_data)
    
    def test_audio_callback_not_recording(self):
        """Test audio callback when not recording"""
        self.recorder.recording = False
        self.recorder.audio_data = []
        
        test_data = np.random.rand(1024, 1).astype('float32')
        
        self.recorder.audio_callback(test_data, 1024, None, None)
        
        # Should not append data when not recording
        self.assertEqual(len(self.recorder.audio_data), 0)
    
    @patch('src.audio_recorder.sd.InputStream')
    def test_start_recording(self, mock_input_stream):
        """Test starting recording"""
        mock_stream = Mock()
        mock_input_stream.return_value = mock_stream
        
        result = self.recorder.start_recording()
        
        # Should return True on success
        self.assertTrue(result)
        self.assertTrue(self.recorder.recording)
        mock_stream.start.assert_called_once()
    
    @patch('src.audio_recorder.sd.InputStream')
    def test_start_recording_error(self, mock_input_stream):
        """Test error handling when starting recording"""
        mock_input_stream.side_effect = Exception("Stream error")
        
        result = self.recorder.start_recording()
        
        # Should return False on error
        self.assertFalse(result)
        self.assertFalse(self.recorder.recording)
    
    @patch('src.audio_recorder.wave.open')
    def test_stop_recording(self, mock_wave_open):
        """Test stopping recording and saving file"""
        # Set up recording state
        self.recorder.recording = True
        mock_stream = Mock()
        self.recorder.stream = mock_stream
        
        # Add some audio data
        test_data = np.random.rand(16000, 1).astype('float32')
        self.recorder.audio_data = [test_data]
        
        # Mock wave file
        mock_wave_file = Mock()
        mock_wave_open.return_value.__enter__.return_value = mock_wave_file
        
        filename = self.recorder.stop_recording()
        
        # Should return filename
        self.assertIsNotNone(filename)
        self.assertTrue(filename.endswith('.wav'))
        
        # Should stop stream
        mock_stream.stop.assert_called_once()
        mock_stream.close.assert_called_once()
        
        # Should write wave file
        mock_wave_file.setnchannels.assert_called_once_with(1)
        mock_wave_file.setsampwidth.assert_called_once_with(2)
        mock_wave_file.setframerate.assert_called_once_with(16000)
    
    def test_stop_recording_no_data(self):
        """Test stopping recording with no audio data"""
        self.recorder.recording = True
        self.recorder.stream = Mock()
        self.recorder.audio_data = []
        
        filename = self.recorder.stop_recording()
        
        # Should return None when no data
        self.assertIsNone(filename)
    
    def test_get_audio_buffer(self):
        """Test getting audio buffer"""
        # Add some audio data
        data1 = np.random.rand(1000, 1).astype('float32')
        data2 = np.random.rand(1000, 1).astype('float32')
        self.recorder.audio_data = [data1, data2]
        
        buffer = self.recorder.get_audio_buffer()
        
        # Should concatenate all data
        self.assertIsNotNone(buffer)
        self.assertEqual(len(buffer), 2000)
    
    def test_get_audio_buffer_empty(self):
        """Test getting audio buffer when empty"""
        self.recorder.audio_data = []
        
        buffer = self.recorder.get_audio_buffer()
        
        # Should return None when empty
        self.assertIsNone(buffer)
    
    def test_cleanup(self):
        """Test cleanup method"""
        self.recorder.stream = Mock()
        
        self.recorder.cleanup()
        
        # Should stop and close stream
        self.recorder.stream.stop.assert_called_once()
        self.recorder.stream.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
