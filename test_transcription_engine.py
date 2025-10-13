"""
Unit tests for TranscriptionEngine module
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import os
import tempfile
from src.transcription_engine import TranscriptionEngine


class TestTranscriptionEngine(unittest.TestCase):
    """Test cases for TranscriptionEngine class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings_manager = Mock()
        self.settings_manager.get_setting = Mock(side_effect=self._mock_get_setting)
        self.dictionary_manager = Mock()
        self.dictionary_manager.get_entries = Mock(return_value=[])
        
        # Patch whisper.load_model to avoid loading actual model
        with patch('src.transcription_engine.whisper.load_model'):
            self.engine = TranscriptionEngine(self.settings_manager, self.dictionary_manager)
            self.engine.model = Mock()  # Mock the model
    
    def _mock_get_setting(self, key, default):
        """Mock settings manager get_setting method"""
        settings = {
            "model": "base",
            "language": "English",
            "sample_rate": 16000
        }
        return settings.get(key, default)
    
    def test_get_language_code(self):
        """Test language name to code conversion"""
        self.assertEqual(self.engine.get_language_code("English"), "en")
        self.assertEqual(self.engine.get_language_code("Spanish"), "es")
        self.assertEqual(self.engine.get_language_code("French"), "fr")
        self.assertEqual(self.engine.get_language_code("Auto-detect"), None)
        self.assertEqual(self.engine.get_language_code("Unknown"), None)
    
    @patch('src.transcription_engine.whisper.load_model')
    def test_load_model(self, mock_load_model):
        """Test loading Whisper model"""
        # Create a fresh engine for this test
        mock_model = Mock()
        mock_load_model.return_value = mock_model
        
        with patch('src.transcription_engine.whisper.load_model', mock_load_model):
            engine = TranscriptionEngine(self.settings_manager, self.dictionary_manager)
        
        self.assertTrue(engine.model is not None)
        mock_load_model.assert_called_with("base")
    
    @patch('src.transcription_engine.whisper.load_model')
    def test_load_model_error(self, mock_load_model):
        """Test error handling when loading model"""
        # Set model to None to force reload
        self.engine.model = None
        self.engine.model_name = None
        mock_load_model.side_effect = Exception("Model load error")
        
        result = self.engine.load_model()
        
        self.assertFalse(result)
    
    @patch('os.path.exists')
    @patch('os.remove')
    def test_transcribe_success(self, mock_remove, mock_exists):
        """Test successful transcription"""
        mock_exists.return_value = True
        
        # Mock transcription result
        mock_result = {
            'text': 'Hello world',
            'segments': [
                {'text': 'Hello world', 'start': 0.0, 'end': 1.5}
            ]
        }
        self.engine.model.transcribe = Mock(return_value=mock_result)
        
        result = self.engine.transcribe('test.wav')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['text'], 'Hello world')
        self.engine.model.transcribe.assert_called_once()
    
    @patch('os.path.exists')
    def test_transcribe_file_not_found(self, mock_exists):
        """Test transcription with non-existent file"""
        mock_exists.return_value = False
        
        result = self.engine.transcribe('nonexistent.wav')
        
        self.assertIsNone(result)
    
    def test_apply_dictionary_no_entries(self):
        """Test dictionary application with no entries"""
        text = "Hello world"
        
        result = self.engine._apply_dictionary(text)
        
        self.assertEqual(result, text)
    
    def test_apply_dictionary_with_replacement(self):
        """Test dictionary application with replacements"""
        # Mock dictionary entries
        self.dictionary_manager.get_entries = Mock(return_value=[
            {
                'id': '1',
                'word': 'hello',
                'replacement': 'hi',
                'case_sensitive': False
            }
        ])
        self.dictionary_manager.increment_usage = Mock()
        
        text = "Hello world"
        result = self.engine._apply_dictionary(text)
        
        self.assertEqual(result, "hi world")
        self.dictionary_manager.increment_usage.assert_called_once_with('1')
    
    def test_apply_dictionary_case_sensitive(self):
        """Test case-sensitive dictionary replacement"""
        self.dictionary_manager.get_entries = Mock(return_value=[
            {
                'id': '1',
                'word': 'Hello',
                'replacement': 'Hi',
                'case_sensitive': True
            }
        ])
        self.dictionary_manager.increment_usage = Mock()
        
        # Should match
        result1 = self.engine._apply_dictionary("Hello world")
        self.assertEqual(result1, "Hi world")
        
        # Should not match (different case)
        result2 = self.engine._apply_dictionary("hello world")
        self.assertEqual(result2, "hello world")
    
    def test_logprob_to_confidence(self):
        """Test log probability to confidence conversion"""
        # Test various log probabilities
        self.assertAlmostEqual(self.engine._logprob_to_confidence(0.0), 1.0, places=2)
        self.assertAlmostEqual(self.engine._logprob_to_confidence(-0.69), 0.5, places=1)
        self.assertTrue(0 <= self.engine._logprob_to_confidence(-2.0) <= 1.0)
    
    def test_extract_word_confidence_with_words(self):
        """Test extracting word confidence from segments with word data"""
        result = {
            'segments': [
                {
                    'words': [
                        {'word': 'Hello', 'probability': 0.95, 'start': 0.0, 'end': 0.5},
                        {'word': 'world', 'probability': 0.90, 'start': 0.5, 'end': 1.0}
                    ]
                }
            ]
        }
        
        words = self.engine._extract_word_confidence(result)
        
        self.assertEqual(len(words), 2)
        self.assertEqual(words[0]['word'], 'Hello')
        self.assertEqual(words[0]['confidence'], 0.95)
        self.assertEqual(words[1]['word'], 'world')
        self.assertEqual(words[1]['confidence'], 0.90)
    
    def test_extract_word_confidence_without_words(self):
        """Test extracting word confidence from segments without word data"""
        result = {
            'segments': [
                {
                    'text': 'Hello world',
                    'start': 0.0,
                    'end': 2.0,
                    'avg_logprob': -0.5
                }
            ]
        }
        
        words = self.engine._extract_word_confidence(result)
        
        self.assertEqual(len(words), 2)
        self.assertTrue(words[0]['estimated'])
        self.assertTrue(words[1]['estimated'])
    
    def test_set_speaker_name(self):
        """Test setting custom speaker name"""
        self.engine.set_speaker_name('SPEAKER_00', 'John')
        
        names = self.engine.get_speaker_names()
        self.assertEqual(names['SPEAKER_00'], 'John')
    
    def test_clear_speaker_names(self):
        """Test clearing speaker names"""
        self.engine.set_speaker_name('SPEAKER_00', 'John')
        self.engine.clear_speaker_names()
        
        names = self.engine.get_speaker_names()
        self.assertEqual(len(names), 0)
    
    def test_reload_dictionary(self):
        """Test reloading dictionary"""
        self.engine.reload_dictionary()
        
        self.dictionary_manager.load_dictionary.assert_called_once()


if __name__ == '__main__':
    unittest.main()
