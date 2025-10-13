"""
Unit tests for DictionaryManager module
"""

import unittest
from unittest.mock import Mock, patch
import json
import os
import tempfile
from src.dictionary_manager import DictionaryManager


class TestDictionaryManager(unittest.TestCase):
    """Test cases for DictionaryManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.manager = DictionaryManager(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up after tests"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test DictionaryManager initialization"""
        self.assertIsNotNone(self.manager)
        self.assertIsInstance(self.manager.entries, list)
    
    def test_add_entry(self):
        """Test adding a dictionary entry"""
        entry = self.manager.add_entry("hello", "hi")
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry['word'], "hello")
        self.assertEqual(entry['replacement'], "hi")
        self.assertIn('id', entry)
        self.assertIn('created', entry)
    
    def test_add_entry_default_replacement(self):
        """Test adding entry with default replacement"""
        entry = self.manager.add_entry("test")
        
        self.assertEqual(entry['word'], "test")
        self.assertEqual(entry['replacement'], "test")
    
    def test_add_entry_duplicate(self):
        """Test adding duplicate entry"""
        self.manager.add_entry("test", "replacement")
        entry = self.manager.add_entry("test", "another")
        
        self.assertIsNone(entry)
    
    def test_add_entry_empty_word(self):
        """Test adding entry with empty word"""
        entry = self.manager.add_entry("")
        
        self.assertIsNone(entry)
    
    def test_get_entries(self):
        """Test getting all entries"""
        self.manager.add_entry("word1", "replacement1")
        self.manager.add_entry("word2", "replacement2")
        
        entries = self.manager.get_entries()
        
        self.assertEqual(len(entries), 2)
    
    def test_get_entries_sorted(self):
        """Test getting entries sorted by word"""
        self.manager.add_entry("zebra", "z")
        self.manager.add_entry("apple", "a")
        
        entries = self.manager.get_entries(sort_by="word")
        
        self.assertEqual(entries[0]['word'], "apple")
        self.assertEqual(entries[1]['word'], "zebra")
    
    def test_update_entry(self):
        """Test updating an entry"""
        entry = self.manager.add_entry("test", "old")
        
        result = self.manager.update_entry(entry['id'], replacement="new")
        
        self.assertTrue(result)
        updated = self.manager.get_entry_by_id(entry['id'])
        self.assertEqual(updated['replacement'], "new")
    
    def test_update_nonexistent_entry(self):
        """Test updating non-existent entry"""
        result = self.manager.update_entry("nonexistent", word="test")
        
        self.assertFalse(result)
    
    def test_delete_entry(self):
        """Test deleting an entry"""
        entry = self.manager.add_entry("test", "replacement")
        
        result = self.manager.delete_entry(entry['id'])
        
        self.assertTrue(result)
        self.assertEqual(len(self.manager.get_entries()), 0)
    
    def test_delete_nonexistent_entry(self):
        """Test deleting non-existent entry"""
        result = self.manager.delete_entry("nonexistent")
        
        self.assertFalse(result)
    
    def test_find_entry(self):
        """Test finding an entry by word"""
        self.manager.add_entry("test", "replacement")
        
        entry = self.manager.find_entry("test")
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry['word'], "test")
    
    def test_find_entry_case_insensitive(self):
        """Test case-insensitive find"""
        self.manager.add_entry("Test", "replacement")
        
        entry = self.manager.find_entry("test", case_sensitive=False)
        
        self.assertIsNotNone(entry)
    
    def test_search_entries(self):
        """Test searching entries"""
        self.manager.add_entry("hello", "hi")
        self.manager.add_entry("world", "earth")
        self.manager.add_entry("help", "assist")
        
        results = self.manager.search_entries("hel")
        
        self.assertEqual(len(results), 2)
    
    def test_clear_dictionary(self):
        """Test clearing all entries"""
        self.manager.add_entry("test1", "r1")
        self.manager.add_entry("test2", "r2")
        
        result = self.manager.clear_dictionary()
        
        self.assertTrue(result)
        self.assertEqual(len(self.manager.get_entries()), 0)
    
    def test_increment_usage(self):
        """Test incrementing usage count"""
        entry = self.manager.add_entry("test", "replacement")
        
        self.manager.increment_usage(entry['id'])
        
        updated = self.manager.get_entry_by_id(entry['id'])
        self.assertEqual(updated['usage_count'], 1)
    
    def test_get_statistics(self):
        """Test getting dictionary statistics"""
        self.manager.add_entry("test1", "r1", case_sensitive=True)
        self.manager.add_entry("test2", "r2", phonetic="test-two")
        
        stats = self.manager.get_statistics()
        
        self.assertEqual(stats['total_entries'], 2)
        self.assertEqual(stats['case_sensitive_entries'], 1)
        self.assertEqual(stats['entries_with_phonetic'], 1)
    
    def test_save_and_load(self):
        """Test saving and loading dictionary"""
        self.manager.add_entry("test", "replacement")
        
        # Create new manager instance
        new_manager = DictionaryManager(data_dir=self.temp_dir)
        
        entries = new_manager.get_entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]['word'], "test")


if __name__ == '__main__':
    unittest.main()
