"""
Unit tests for SpeakerDiarization module
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import os
from src.speaker_diarization import SpeakerDiarization


class TestSpeakerDiarization(unittest.TestCase):
    """Test cases for SpeakerDiarization class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.diarization = SpeakerDiarization()
    
    def test_initialization(self):
        """Test SpeakerDiarization initialization"""
        self.assertIsNotNone(self.diarization)
        self.assertFalse(self.diarization.model_loaded)
        self.assertIsNone(self.diarization.pipeline)
        self.assertIsInstance(self.diarization.speaker_names, dict)
    
    @patch('pyannote.audio.Pipeline')
    @patch.dict(os.environ, {'HUGGINGFACE_TOKEN': 'test_token'})
    def test_load_model_success(self, mock_pipeline_class):
        """Test successful model loading"""
        mock_pipeline = Mock()
        mock_pipeline_class.from_pretrained = Mock(return_value=mock_pipeline)
        
        with patch('src.speaker_diarization.Pipeline', mock_pipeline_class):
            result = self.diarization.load_model()
        
        self.assertTrue(result)
        self.assertTrue(self.diarization.model_loaded)
    
    @patch.dict(os.environ, {}, clear=True)
    def test_load_model_no_token(self):
        """Test model loading without HuggingFace token"""
        result = self.diarization.load_model()
        
        self.assertFalse(result)
        self.assertFalse(self.diarization.model_loaded)
    
    def test_merge_with_transcription(self):
        """Test merging speaker labels with transcription"""
        transcription_segments = [
            {'text': 'Hello', 'start': 0.0, 'end': 1.0},
            {'text': 'World', 'start': 1.5, 'end': 2.5}
        ]
        
        speaker_segments = [
            {'speaker': 'SPEAKER_00', 'start': 0.0, 'end': 1.2},
            {'speaker': 'SPEAKER_01', 'start': 1.3, 'end': 3.0}
        ]
        
        merged = self.diarization.merge_with_transcription(
            transcription_segments,
            speaker_segments
        )
        
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0]['speaker'], 'SPEAKER_00')
        self.assertEqual(merged[1]['speaker'], 'SPEAKER_01')
    
    def test_merge_with_transcription_empty(self):
        """Test merging with empty segments"""
        result = self.diarization.merge_with_transcription([], [])
        
        self.assertEqual(result, [])
    
    def test_format_transcript_with_speakers(self):
        """Test formatting transcript with speaker labels"""
        segments = [
            {'speaker': 'SPEAKER_00', 'text': 'Hello', 'start': 0.0, 'end': 1.0},
            {'speaker': 'SPEAKER_00', 'text': 'How are you?', 'start': 1.0, 'end': 2.0},
            {'speaker': 'SPEAKER_01', 'text': 'I am fine', 'start': 2.5, 'end': 3.5}
        ]
        
        result = self.diarization.format_transcript_with_speakers(segments)
        
        self.assertIn('SPEAKER_00:', result)
        self.assertIn('SPEAKER_01:', result)
        self.assertIn('Hello How are you?', result)
        self.assertIn('I am fine', result)
    
    def test_format_transcript_with_timestamps(self):
        """Test formatting with timestamps"""
        segments = [
            {'speaker': 'SPEAKER_00', 'text': 'Hello', 'start': 0.0, 'end': 1.0}
        ]
        
        result = self.diarization.format_transcript_with_speakers(
            segments,
            include_timestamps=True
        )
        
        self.assertIn('[00:00:00]', result)
    
    def test_format_timestamp(self):
        """Test timestamp formatting"""
        self.assertEqual(self.diarization._format_timestamp(0), '00:00:00')
        self.assertEqual(self.diarization._format_timestamp(65), '00:01:05')
        self.assertEqual(self.diarization._format_timestamp(3665), '01:01:05')
    
    def test_set_speaker_name(self):
        """Test setting custom speaker name"""
        self.diarization.set_speaker_name('SPEAKER_00', 'John')
        
        self.assertEqual(self.diarization.speaker_names['SPEAKER_00'], 'John')
    
    def test_get_speaker_names(self):
        """Test getting speaker names"""
        self.diarization.set_speaker_name('SPEAKER_00', 'John')
        self.diarization.set_speaker_name('SPEAKER_01', 'Jane')
        
        names = self.diarization.get_speaker_names()
        
        self.assertEqual(len(names), 2)
        self.assertEqual(names['SPEAKER_00'], 'John')
        self.assertEqual(names['SPEAKER_01'], 'Jane')
    
    def test_clear_speaker_names(self):
        """Test clearing speaker names"""
        self.diarization.set_speaker_name('SPEAKER_00', 'John')
        self.diarization.clear_speaker_names()
        
        self.assertEqual(len(self.diarization.speaker_names), 0)
    
    def test_get_unique_speakers(self):
        """Test getting unique speakers from segments"""
        segments = [
            {'speaker': 'SPEAKER_00', 'start': 0.0, 'end': 1.0},
            {'speaker': 'SPEAKER_01', 'start': 1.0, 'end': 2.0},
            {'speaker': 'SPEAKER_00', 'start': 2.0, 'end': 3.0}
        ]
        
        speakers = self.diarization.get_unique_speakers(segments)
        
        self.assertEqual(len(speakers), 2)
        self.assertIn('SPEAKER_00', speakers)
        self.assertIn('SPEAKER_01', speakers)
    
    def test_get_unique_speakers_empty(self):
        """Test getting unique speakers from empty segments"""
        speakers = self.diarization.get_unique_speakers([])
        
        self.assertEqual(speakers, [])
    
    def test_format_transcript_with_custom_names(self):
        """Test formatting with custom speaker names"""
        self.diarization.set_speaker_name('SPEAKER_00', 'Alice')
        self.diarization.set_speaker_name('SPEAKER_01', 'Bob')
        
        segments = [
            {'speaker': 'SPEAKER_00', 'text': 'Hello', 'start': 0.0, 'end': 1.0},
            {'speaker': 'SPEAKER_01', 'text': 'Hi', 'start': 1.0, 'end': 2.0}
        ]
        
        result = self.diarization.format_transcript_with_speakers(segments)
        
        self.assertIn('Alice:', result)
        self.assertIn('Bob:', result)
        self.assertNotIn('SPEAKER_00:', result)
        self.assertNotIn('SPEAKER_01:', result)


if __name__ == '__main__':
    unittest.main()
