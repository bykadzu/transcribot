"""
Unit tests for HistoryManager module
"""

import unittest
from unittest.mock import Mock, patch, mock_open
import json
import os
import tempfile
from datetime import datetime
from src.history_manager import HistoryManager


class TestHistoryManager(unittest.TestCase):
    """Test cases for HistoryManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Use temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        
        with patch('src.history_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = self.temp_dir
            self.manager = HistoryManager()
    
    def tearDown(self):
        """Clean up after tests"""
        # Clean up temp directory
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test HistoryManager initialization"""
        self.assertIsNotNone(self.manager)
        self.assertIsInstance(self.manager.history, list)
    
    def test_add_entry(self):
        """Test adding a history entry"""
        entry = self.manager.add_entry("Test transcription", 120, "English")
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry['text'], "Test transcription")
        self.assertEqual(entry['language'], "English")
        self.assertIn('id', entry)
        self.assertIn('timestamp', entry)
        self.assertIn('duration', entry)
    
    def test_add_entry_to_beginning(self):
        """Test that new entries are added to the beginning"""
        self.manager.add_entry("First", 60)
        self.manager.add_entry("Second", 60)
        
        entries = self.manager.get_entries()
        
        # Most recent should be first
        self.assertEqual(entries[0]['text'], "Second")
        self.assertEqual(entries[1]['text'], "First")
    
    def test_get_entries(self):
        """Test getting all entries"""
        self.manager.add_entry("Entry 1", 60)
        self.manager.add_entry("Entry 2", 60)
        
        entries = self.manager.get_entries()
        
        self.assertEqual(len(entries), 2)
    
    def test_get_entries_with_limit(self):
        """Test getting entries with limit"""
        for i in range(5):
            self.manager.add_entry(f"Entry {i}", 60)
        
        entries = self.manager.get_entries(limit=3)
        
        self.assertEqual(len(entries), 3)
    
    def test_search_entries_by_text(self):
        """Test searching entries by text content"""
        self.manager.add_entry("Hello world", 60)
        self.manager.add_entry("Goodbye world", 60)
        self.manager.add_entry("Test message", 60)
        
        results = self.manager.search_entries(query="world")
        
        self.assertEqual(len(results), 2)
        self.assertTrue(all('world' in r['text'].lower() for r in results))
    
    def test_search_entries_by_language(self):
        """Test searching entries by language"""
        self.manager.add_entry("Hello", 60, "English")
        self.manager.add_entry("Hola", 60, "Spanish")
        self.manager.add_entry("Bonjour", 60, "French")
        
        results = self.manager.search_entries(language="Spanish")
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['language'], "Spanish")
    
    def test_search_entries_case_insensitive(self):
        """Test that text search is case-insensitive"""
        # Use a fresh manager for this test
        test_temp_dir = tempfile.mkdtemp()
        with patch('src.history_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = test_temp_dir
            test_manager = HistoryManager()
            test_manager.add_entry("HELLO WORLD", 60)
            
            results = test_manager.search_entries(query="hello")
            
            self.assertEqual(len(results), 1)
        
        # Cleanup
        import shutil
        if os.path.exists(test_temp_dir):
            shutil.rmtree(test_temp_dir)
    
    def test_delete_entry(self):
        """Test deleting an entry"""
        entry = self.manager.add_entry("Test", 60)
        entry_id = entry['id']
        
        result = self.manager.delete_entry(entry_id)
        
        self.assertTrue(result)
        self.assertEqual(len(self.manager.get_entries()), 0)
    
    def test_delete_nonexistent_entry(self):
        """Test deleting a non-existent entry"""
        result = self.manager.delete_entry("nonexistent-id")
        
        self.assertTrue(result)  # Should succeed (no-op)
    
    def test_clear_history(self):
        """Test clearing all history"""
        self.manager.add_entry("Entry 1", 60)
        self.manager.add_entry("Entry 2", 60)
        
        result = self.manager.clear_history()
        
        self.assertTrue(result)
        self.assertEqual(len(self.manager.get_entries()), 0)
    
    def test_format_duration_seconds(self):
        """Test formatting duration in seconds"""
        result = self.manager.format_duration(45)
        self.assertEqual(result, "45s")
    
    def test_format_duration_minutes(self):
        """Test formatting duration in minutes"""
        result = self.manager.format_duration(125)
        self.assertEqual(result, "2m 5s")
    
    def test_format_duration_hours(self):
        """Test formatting duration in hours"""
        result = self.manager.format_duration(3725)
        self.assertEqual(result, "1h 2m")
    
    def test_save_and_load_history(self):
        """Test saving and loading history"""
        # Use a fresh temp directory for this test
        test_temp_dir = tempfile.mkdtemp()
        
        with patch('src.history_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = test_temp_dir
            test_manager = HistoryManager()
            
            # Add entries
            test_manager.add_entry("Test 1", 60)
            test_manager.add_entry("Test 2", 120)
            
            # Save
            result = test_manager.save_history()
            self.assertTrue(result)
        
        # Create new manager instance (should load saved data)
        with patch('src.history_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = test_temp_dir
            new_manager = HistoryManager()
        
        # Should have loaded the entries
        entries = new_manager.get_entries()
        self.assertEqual(len(entries), 2)
        
        # Cleanup
        import shutil
        if os.path.exists(test_temp_dir):
            shutil.rmtree(test_temp_dir)
    
    def test_load_history_no_file(self):
        """Test loading history when file doesn't exist"""
        # Create manager with non-existent file
        new_temp_dir = tempfile.mkdtemp()
        with patch('src.history_manager.os.path.dirname') as mock_dirname:
            mock_dirname.return_value = new_temp_dir
            manager = HistoryManager()
        
        # Should return empty list
        self.assertEqual(len(manager.history), 0)
        
        # Cleanup
        import shutil
        if os.path.exists(new_temp_dir):
            shutil.rmtree(new_temp_dir)


if __name__ == '__main__':
    unittest.main()
