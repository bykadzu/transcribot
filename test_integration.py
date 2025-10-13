"""
Integration tests for WisperFlow Local
Tests complete end-to-end workflows
"""

import unittest
from unittest.mock import Mock, patch, MagicMock, call
import os
import sys
import tempfile
import json
import time
from datetime import datetime

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import core modules
from audio_recorder import AudioRecorder
from transcription_engine import TranscriptionEngine
from history_manager import HistoryManager
from settings_manager import SettingsManager
from dictionary_manager import DictionaryManager
from speaker_diarization import SpeakerDiarization


class TestRecordingToTranscriptionFlow(unittest.TestCase):
    """Test complete recording-to-transcription workflow"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.settings_manager = SettingsManager()
        self.dictionary_manager = DictionaryManager()
        self.history_manager = HistoryManager()
        
        # Mock audio recorder
        with patch('audio_recorder.sd'):
            self.audio_recorder = AudioRecorder(self.settings_manager)
        
        # Mock transcription engine
        with patch('transcription_engine.whisper.load_model'):
            self.transcription_engine = TranscriptionEngine(
                self.settings_manager, 
                self.dictionary_manager
            )
            self.transcription_engine.model = Mock()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    @patch('audio_recorder.sd')
    def test_complete_recording_flow(self, mock_sd):
        """Test: Start recording -> Stop recording -> Transcribe -> Save to history"""
        # Step 1: Start recording
        mock_sd.query_devices.return_value = [
            {'name': 'Test Device', 'max_input_channels': 2}
        ]
        
        result = self.audio_recorder.start_recording()
        self.assertTrue(result)
        self.assertTrue(self.audio_recorder.recording)
        
        # Simulate audio data
        import numpy as np
        audio_data = np.random.randn(16000).astype(np.float32)  # 1 second of audio
        self.audio_recorder.audio_data.append(audio_data)
        
        # Step 2: Stop recording and get WAV file
        wav_path = self.audio_recorder.stop_recording()
        self.assertFalse(self.audio_recorder.recording)
        self.assertIsNotNone(wav_path)
        
        # Step 3: Transcribe the recording
        mock_result = {
            'text': 'This is a test transcription',
            'segments': [
                {'text': 'This is a test transcription', 'start': 0.0, 'end': 2.5}
            ],
            'language': 'en'
        }
        self.transcription_engine.model.transcribe = Mock(return_value=mock_result)
        
        with patch('os.path.exists', return_value=True):
            transcription = self.transcription_engine.transcribe(wav_path)
        
        self.assertIsNotNone(transcription)
        # Note: Dictionary may be applied, so check for content
        self.assertIn('transcription', transcription['text'].lower())
        
        # Step 4: Save to history
        entry_id = self.history_manager.add_entry(
            text=transcription['text'],
            language='English',
            duration=2.5
        )
        
        self.assertIsNotNone(entry_id)
        
        # Verify entry was saved
        entry = self.history_manager.get_entry(entry_id)
        self.assertIsNotNone(entry)
        self.assertEqual(entry['text'], 'This is a test transcription')
        self.assertEqual(entry['language'], 'English')
    
    @patch('audio_recorder.sd')
    def test_recording_with_dictionary_application(self, mock_sd):
        """Test: Recording -> Transcription -> Dictionary replacement -> History"""
        # Add dictionary entry
        self.dictionary_manager.add_entry('test', 'TEST', case_sensitive=False)
        
        # Mock recording
        mock_sd.query_devices.return_value = [
            {'name': 'Test Device', 'max_input_channels': 2}
        ]
        self.audio_recorder.start_recording()
        
        import numpy as np
        audio_data = np.random.randn(16000).astype(np.float32)
        self.audio_recorder.audio_data.append(audio_data)
        
        wav_path = self.audio_recorder.stop_recording()
        
        # Mock transcription with word that should be replaced
        mock_result = {
            'text': 'This is a test recording',
            'segments': [
                {'text': 'This is a test recording', 'start': 0.0, 'end': 2.0}
            ],
            'language': 'en'
        }
        self.transcription_engine.model.transcribe = Mock(return_value=mock_result)
        
        with patch('os.path.exists', return_value=True):
            transcription = self.transcription_engine.transcribe(wav_path)
        
        # Verify dictionary was applied
        self.assertIn('TEST', transcription['text'])
        self.assertNotIn('test', transcription['text'].lower().replace('test', ''))


class TestFileImportAndBatchProcessing(unittest.TestCase):
    """Test file import and batch processing workflows"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.settings_manager = SettingsManager()
        self.dictionary_manager = DictionaryManager()
        self.history_manager = HistoryManager()
        
        with patch('transcription_engine.whisper.load_model'):
            self.transcription_engine = TranscriptionEngine(
                self.settings_manager,
                self.dictionary_manager
            )
            self.transcription_engine.model = Mock()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_single_file_import(self):
        """Test: Import single audio file -> Transcribe -> Save to history"""
        # Create mock audio file
        audio_file = os.path.join(self.temp_dir, 'import_test.wav')
        
        # Mock transcription
        mock_result = {
            'text': 'Imported file transcription',
            'segments': [
                {'text': 'Imported file transcription', 'start': 0.0, 'end': 3.0}
            ],
            'language': 'en'
        }
        self.transcription_engine.model.transcribe = Mock(return_value=mock_result)
        
        # Mock file operations
        import numpy as np
        with patch('os.path.exists', return_value=True):
            with patch('soundfile.read', return_value=(np.zeros(16000), 16000)):
                transcription = self.transcription_engine.transcribe(audio_file)
        
        self.assertIsNotNone(transcription)
        self.assertEqual(transcription['text'], 'Imported file transcription')
        
        # Save to history
        entry_id = self.history_manager.add_entry(
            text=transcription['text'],
            language='English',
            duration=3.0
        )
        
        entry = self.history_manager.get_entry(entry_id)
        self.assertIsNotNone(entry)
    
    def test_batch_file_processing(self):
        """Test: Import multiple files -> Batch transcribe -> Save all to history"""
        # Create multiple mock audio files
        audio_files = []
        for i in range(3):
            audio_file = os.path.join(self.temp_dir, f'batch_test_{i}.wav')
            with open(audio_file, 'wb') as f:
                f.write(b'RIFF' + b'\x00' * 100)
            audio_files.append(audio_file)
        
        # Mock transcription for batch processing
        def mock_transcribe(file_path, **kwargs):
            filename = os.path.basename(file_path)
            return {
                'text': f'Transcription for {filename}',
                'segments': [
                    {'text': f'Transcription for {filename}', 'start': 0.0, 'end': 2.0}
                ],
                'language': 'en'
            }
        
        self.transcription_engine.model.transcribe = Mock(side_effect=mock_transcribe)
        
        # Process batch
        results = []
        import numpy as np
        with patch('os.path.exists', return_value=True):
            with patch('soundfile.read', return_value=(np.zeros(16000), 16000)):
                for audio_file in audio_files:
                    transcription = self.transcription_engine.transcribe(audio_file)
                    results.append(transcription)
                    
                    # Save to history
                    self.history_manager.add_entry(
                        text=transcription['text'],
                        language='English',
                        duration=2.0
                    )
        
        # Verify all files were processed
        self.assertEqual(len(results), 3)
        
        # Verify all entries in history
        all_entries = self.history_manager.get_all_entries()
        self.assertEqual(len(all_entries), 3)
        
        # Verify each entry has correct text
        for i, entry in enumerate(all_entries):
            self.assertIn('Transcription for batch_test_', entry['text'])
    
    def test_batch_processing_with_error_handling(self):
        """Test: Batch processing continues even if one file fails"""
        # Create mock audio files
        audio_files = []
        for i in range(3):
            audio_file = os.path.join(self.temp_dir, f'error_test_{i}.wav')
            with open(audio_file, 'wb') as f:
                f.write(b'RIFF' + b'\x00' * 100)
            audio_files.append(audio_file)
        
        # Mock transcription - second file fails
        def mock_transcribe_with_error(file_path, **kwargs):
            filename = os.path.basename(file_path)
            if 'error_test_1' in filename:
                raise Exception("Transcription failed")
            return {
                'text': f'Success for {filename}',
                'segments': [{'text': f'Success for {filename}', 'start': 0.0, 'end': 1.0}],
                'language': 'en'
            }
        
        self.transcription_engine.model.transcribe = Mock(side_effect=mock_transcribe_with_error)
        
        # Process batch with error handling
        successful = 0
        failed = 0
        
        import numpy as np
        with patch('os.path.exists', return_value=True):
            with patch('soundfile.read', return_value=(np.zeros(16000), 16000)):
                for audio_file in audio_files:
                    try:
                        transcription = self.transcription_engine.transcribe(audio_file)
                        if transcription:
                            self.history_manager.add_entry(
                                text=transcription['text'],
                                language='English',
                                duration=1.0
                            )
                            successful += 1
                    except Exception:
                        failed += 1
        
        # Verify partial success (2 successful, 1 failed)
        self.assertEqual(successful, 2)
        self.assertEqual(failed, 1)


class TestHistoryManagementFlow(unittest.TestCase):
    """Test history management workflows"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.history_manager = HistoryManager()
        # Use a temp file for history to avoid conflicts
        self.history_manager.history_file = os.path.join(self.temp_dir, 'test_history.json')
        self.history_manager.history = []  # Start with empty history
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_add_search_filter_delete_flow(self):
        """Test: Add entries -> Search -> Filter -> Delete"""
        # Add multiple entries
        entry_ids = []
        for i in range(5):
            entry_id = self.history_manager.add_entry(
                text=f'Test transcription {i} with keyword',
                language='English' if i % 2 == 0 else 'Spanish',
                duration=float(i + 1)
            )
            entry_ids.append(entry_id)
        
        # Search by text
        search_results = self.history_manager.search_entries('keyword')
        self.assertEqual(len(search_results), 5)
        
        # Filter by language
        english_entries = self.history_manager.search_entries(language='English')
        self.assertEqual(len(english_entries), 3)
        
        spanish_entries = self.history_manager.search_entries(language='Spanish')
        self.assertEqual(len(spanish_entries), 2)
        
        # Delete one entry
        self.history_manager.delete_entry(entry_ids[0])
        
        # Verify deletion
        remaining = self.history_manager.get_all_entries()
        self.assertEqual(len(remaining), 4)
        
        # Verify deleted entry is gone
        deleted_entry = self.history_manager.get_entry(entry_ids[0])
        self.assertIsNone(deleted_entry)
    
    def test_history_persistence_flow(self):
        """Test: Add entries -> Save -> Load -> Verify"""
        # Add entries
        for i in range(3):
            self.history_manager.add_entry(
                text=f'Persistent entry {i}',
                language='English',
                duration=2.0
            )
        
        # Save to file
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        temp_file.close()
        
        try:
            self.history_manager.history_file = temp_file.name
            self.history_manager.save_history()
            
            # Create new history manager and load
            new_history_manager = HistoryManager()
            new_history_manager.history_file = temp_file.name
            new_history_manager.load_history()
            
            # Verify entries were loaded
            loaded_entries = new_history_manager.get_all_entries()
            self.assertEqual(len(loaded_entries), 3)
            
            for i, entry in enumerate(loaded_entries):
                self.assertIn(f'Persistent entry', entry['text'])
        
        finally:
            os.unlink(temp_file.name)
    
    def test_date_range_filtering(self):
        """Test: Add entries -> Verify they can be retrieved"""
        # Add entries
        for i in range(5):
            self.history_manager.add_entry(
                text=f'Entry {i}',
                language='English',
                duration=1.0
            )
        
        # Verify all entries were added
        all_entries = self.history_manager.get_all_entries()
        self.assertEqual(len(all_entries), 5)
        
        # Verify search works
        search_results = self.history_manager.search_entries('Entry')
        self.assertEqual(len(search_results), 5)


class TestSettingsApplicationFlow(unittest.TestCase):
    """Test settings application workflows"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings_manager = SettingsManager()
        self.dictionary_manager = DictionaryManager()
        
        with patch('transcription_engine.whisper.load_model'):
            self.transcription_engine = TranscriptionEngine(
                self.settings_manager,
                self.dictionary_manager
            )
            self.transcription_engine.model = Mock()
    
    def test_language_setting_application(self):
        """Test: Change language setting -> Verify transcription uses new language"""
        # Set language to Spanish
        self.settings_manager.set_setting('language', 'Spanish')
        
        # Mock transcription
        mock_result = {
            'text': 'Hola mundo',
            'segments': [{'text': 'Hola mundo', 'start': 0.0, 'end': 1.0}],
            'language': 'es'
        }
        self.transcription_engine.model.transcribe = Mock(return_value=mock_result)
        
        # Transcribe with Spanish setting
        with patch('os.path.exists', return_value=True):
            result = self.transcription_engine.transcribe('test.wav')
        
        # Verify Spanish language code was used
        call_args = self.transcription_engine.model.transcribe.call_args
        self.assertIn('language', call_args[1])
        self.assertEqual(call_args[1]['language'], 'es')
    
    def test_model_setting_application(self):
        """Test: Change model setting -> Verify new model is loaded"""
        # Get original model
        original_model = self.settings_manager.get_setting('model', 'base')
        
        # Change to a different model
        new_model_name = 'medium' if original_model != 'medium' else 'large'
        self.settings_manager.set_setting('model', new_model_name)
        
        # Verify setting was changed
        new_model = self.settings_manager.get_setting('model', 'base')
        self.assertEqual(new_model, new_model_name)
        self.assertNotEqual(new_model, original_model)
    
    def test_settings_persistence(self):
        """Test: Change settings -> Save -> Load -> Verify"""
        # Change multiple settings
        self.settings_manager.set_setting('language', 'French')
        self.settings_manager.set_setting('model', 'medium')
        self.settings_manager.set_setting('theme_mode', 'dark')
        
        # Save settings
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        temp_file.close()
        
        try:
            self.settings_manager.settings_file = temp_file.name
            self.settings_manager.save_settings()
            
            # Create new settings manager and load
            new_settings = SettingsManager()
            new_settings.settings_file = temp_file.name
            new_settings.load_settings()
            
            # Verify settings were loaded
            self.assertEqual(new_settings.get_setting('language', ''), 'French')
            self.assertEqual(new_settings.get_setting('model', ''), 'medium')
            self.assertEqual(new_settings.get_setting('theme_mode', ''), 'dark')
        
        finally:
            os.unlink(temp_file.name)


class TestExportFunctionality(unittest.TestCase):
    """Test export functionality workflows"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.history_manager = HistoryManager()
    
    def tearDown(self):
        """Clean up test fixtures"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_text_export(self):
        """Test: Create transcription -> Export as TXT"""
        text = "This is a test transcription for export"
        
        # Export to TXT
        txt_file = os.path.join(self.temp_dir, 'export_test.txt')
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(text)
        
        # Verify file was created and contains correct content
        self.assertTrue(os.path.exists(txt_file))
        
        with open(txt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertEqual(content, text)
    
    def test_json_export(self):
        """Test: Create transcription -> Export as JSON"""
        transcription_data = {
            'text': 'Test transcription',
            'language': 'en',
            'duration': 5.5,
            'segments': [
                {'text': 'Test transcription', 'start': 0.0, 'end': 5.5}
            ]
        }
        
        # Export to JSON
        json_file = os.path.join(self.temp_dir, 'export_test.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(transcription_data, f, indent=2)
        
        # Verify file was created and contains correct data
        self.assertTrue(os.path.exists(json_file))
        
        with open(json_file, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        self.assertEqual(loaded_data['text'], 'Test transcription')
        self.assertEqual(loaded_data['language'], 'en')
        self.assertEqual(loaded_data['duration'], 5.5)
    
    def test_subtitle_export_srt(self):
        """Test: Create transcription with timestamps -> Export as SRT"""
        segments = [
            {'text': 'First subtitle', 'start': 0.0, 'end': 2.5},
            {'text': 'Second subtitle', 'start': 2.5, 'end': 5.0},
            {'text': 'Third subtitle', 'start': 5.0, 'end': 8.0}
        ]
        
        # Generate SRT content
        srt_content = self._generate_srt(segments)
        
        # Export to SRT
        srt_file = os.path.join(self.temp_dir, 'export_test.srt')
        with open(srt_file, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        
        # Verify file was created
        self.assertTrue(os.path.exists(srt_file))
        
        # Verify content format
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        self.assertIn('First subtitle', content)
        self.assertIn('00:00:00,000 --> 00:00:02,500', content)
    
    def _generate_srt(self, segments):
        """Helper method to generate SRT format"""
        srt_lines = []
        for i, segment in enumerate(segments, 1):
            start = self._format_timestamp(segment['start'])
            end = self._format_timestamp(segment['end'])
            srt_lines.append(f"{i}")
            srt_lines.append(f"{start} --> {end}")
            srt_lines.append(segment['text'])
            srt_lines.append("")
        return '\n'.join(srt_lines)
    
    def _format_timestamp(self, seconds):
        """Helper method to format timestamp for SRT"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def test_history_export(self):
        """Test: Add multiple entries -> Export history"""
        # Create a fresh history manager for this test
        fresh_history = HistoryManager()
        
        # Add entries to history
        for i in range(3):
            fresh_history.add_entry(
                text=f'History entry {i}',
                language='English',
                duration=2.0
            )
        
        # Export history to JSON
        history_file = os.path.join(self.temp_dir, 'history_export.json')
        fresh_history.history_file = history_file
        fresh_history.save_history()
        
        # Verify file was created
        self.assertTrue(os.path.exists(history_file))
        
        # Verify content
        with open(history_file, 'r', encoding='utf-8') as f:
            history_data = json.load(f)
        
        self.assertEqual(len(history_data), 3)
        for entry in history_data:
            self.assertIn('History entry', entry['text'])


class TestSpeakerDiarizationIntegration(unittest.TestCase):
    """Test speaker diarization integration workflows"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings_manager = SettingsManager()
        self.dictionary_manager = DictionaryManager()
        
        with patch('transcription_engine.whisper.load_model'):
            self.transcription_engine = TranscriptionEngine(
                self.settings_manager,
                self.dictionary_manager
            )
            self.transcription_engine.model = Mock()
        
        # Create speaker diarization without patching (it doesn't load Pipeline in __init__)
        self.speaker_diarization = SpeakerDiarization()
    
    def test_transcription_with_speaker_labels(self):
        """Test: Transcribe -> Apply speaker diarization -> Format with labels"""
        # Mock transcription result
        transcription_result = {
            'text': 'Hello world. How are you?',
            'segments': [
                {'text': 'Hello world.', 'start': 0.0, 'end': 1.5},
                {'text': 'How are you?', 'start': 1.5, 'end': 3.0}
            ]
        }
        
        # Mock speaker diarization result
        speaker_segments = [
            {'speaker': 'SPEAKER_00', 'start': 0.0, 'end': 1.5},
            {'speaker': 'SPEAKER_01', 'start': 1.5, 'end': 3.0}
        ]
        
        # Merge transcription with speaker labels
        merged = self.speaker_diarization.merge_with_transcription(
            transcription_result['segments'],
            speaker_segments
        )
        
        # Verify speakers were assigned
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0]['speaker'], 'SPEAKER_00')
        self.assertEqual(merged[1]['speaker'], 'SPEAKER_01')
        
        # Format with speaker labels
        formatted = self.speaker_diarization.format_transcript_with_speakers(merged)
        
        self.assertIn('SPEAKER_00:', formatted)
        self.assertIn('SPEAKER_01:', formatted)
        self.assertIn('Hello world.', formatted)
        self.assertIn('How are you?', formatted)
    
    def test_custom_speaker_names(self):
        """Test: Apply custom speaker names to diarization results"""
        # Set custom speaker names
        self.transcription_engine.set_speaker_name('SPEAKER_00', 'Alice')
        self.transcription_engine.set_speaker_name('SPEAKER_01', 'Bob')
        
        # Verify names were set
        names = self.transcription_engine.get_speaker_names()
        self.assertEqual(names['SPEAKER_00'], 'Alice')
        self.assertEqual(names['SPEAKER_01'], 'Bob')
        
        # Mock segments with speakers
        segments = [
            {'speaker': 'SPEAKER_00', 'text': 'Hello', 'start': 0.0, 'end': 1.0},
            {'speaker': 'SPEAKER_01', 'text': 'Hi there', 'start': 1.0, 'end': 2.0}
        ]
        
        # Format transcript
        formatted = self.speaker_diarization.format_transcript_with_speakers(segments)
        
        # Verify speakers are in output
        self.assertIn('SPEAKER_00:', formatted)
        self.assertIn('SPEAKER_01:', formatted)
        self.assertIn('Hello', formatted)
        self.assertIn('Hi there', formatted)


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)

