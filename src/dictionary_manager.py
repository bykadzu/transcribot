"""
Dictionary Manager for WisperFlow Local

Manages custom vocabulary and terminology for improved transcription accuracy.
Allows users to add, edit, and delete custom words with optional phonetic hints.
"""

import json
import os
import threading
from typing import List, Dict, Optional
from datetime import datetime


class DictionaryManager:
    """Manages custom vocabulary dictionary for transcription enhancement"""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the dictionary manager
        
        Args:
            data_dir: Directory to store dictionary data
        """
        self.data_dir = data_dir
        self.dictionary_file = os.path.join(data_dir, "dictionary.json")
        self.entries = []
        self._save_lock = threading.Lock()  # Prevent concurrent writes
        self._pending_save = None  # Track pending save thread

        # Create data directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)

        # Load existing dictionary
        self.load_dictionary()
    
    def load_dictionary(self) -> List[Dict]:
        """
        Load dictionary from JSON file
        
        Returns:
            List of dictionary entries
        """
        try:
            if os.path.exists(self.dictionary_file):
                with open(self.dictionary_file, 'r', encoding='utf-8') as f:
                    self.entries = json.load(f)
                print(f"Loaded {len(self.entries)} dictionary entries")
            else:
                self.entries = []
                print("No existing dictionary found, starting fresh")
            return self.entries
        except Exception as e:
            print(f"Error loading dictionary: {e}")
            self.entries = []
            return []
    
    def save_dictionary(self, async_mode: bool = True) -> bool:
        """
        Save dictionary to JSON file

        Args:
            async_mode: If True, save in background thread (default). If False, save synchronously.

        Returns:
            True if successful, False otherwise
        """
        if async_mode:
            self._save_dictionary_async()
        else:
            return self._save_dictionary_sync()
        return True

    def _save_dictionary_sync(self) -> bool:
        """Synchronous save - blocks until complete"""
        try:
            with self._save_lock:
                with open(self.dictionary_file, 'w', encoding='utf-8') as f:
                    json.dump(self.entries, f, indent=2, ensure_ascii=False)
            print(f"Saved {len(self.entries)} dictionary entries")
            return True
        except Exception as e:
            print(f"Error saving dictionary: {e}")
            return False

    def _save_dictionary_async(self):
        """Asynchronous save - runs in background thread"""
        # Cancel any pending save
        if self._pending_save and self._pending_save.is_alive():
            # Let the previous save complete, then start new one
            pass

        # Create a copy of entries to save (prevent race conditions)
        entries_copy = self.entries.copy()

        def save_worker():
            try:
                with self._save_lock:
                    with open(self.dictionary_file, 'w', encoding='utf-8') as f:
                        json.dump(entries_copy, f, indent=2, ensure_ascii=False)
                print(f"Saved {len(entries_copy)} dictionary entries (async)")
            except Exception as e:
                print(f"Error saving dictionary (async): {e}")

        self._pending_save = threading.Thread(target=save_worker, daemon=True)
        self._pending_save.start()
    
    def add_entry(self, word: str, replacement: str = None, 
                  phonetic: str = None, case_sensitive: bool = False) -> Optional[Dict]:
        """
        Add a new dictionary entry
        
        Args:
            word: The word to recognize (original form)
            replacement: What to replace it with (optional, defaults to word)
            phonetic: Phonetic hint for recognition (optional)
            case_sensitive: Whether matching should be case-sensitive
            
        Returns:
            The created entry dict, or None if failed
        """
        if not word or not word.strip():
            print("Error: Word cannot be empty")
            return None
        
        word = word.strip()
        
        # Check for duplicates
        if self.find_entry(word, case_sensitive):
            print(f"Error: Entry for '{word}' already exists")
            return None
        
        entry = {
            "id": self._generate_id(),
            "word": word,
            "replacement": replacement.strip() if replacement else word,
            "phonetic": phonetic.strip() if phonetic else "",
            "case_sensitive": case_sensitive,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "usage_count": 0
        }
        
        self.entries.append(entry)
        self.save_dictionary()
        print(f"Added dictionary entry: {word}")
        return entry
    
    def update_entry(self, entry_id: str, word: str = None, replacement: str = None,
                    phonetic: str = None, case_sensitive: bool = None) -> bool:
        """
        Update an existing dictionary entry
        
        Args:
            entry_id: ID of the entry to update
            word: New word value (optional)
            replacement: New replacement value (optional)
            phonetic: New phonetic hint (optional)
            case_sensitive: New case sensitivity setting (optional)
            
        Returns:
            True if successful, False otherwise
        """
        entry = self.get_entry_by_id(entry_id)
        if not entry:
            print(f"Error: Entry with ID {entry_id} not found")
            return False
        
        # Update fields if provided
        if word is not None:
            entry["word"] = word.strip()
        if replacement is not None:
            entry["replacement"] = replacement.strip()
        if phonetic is not None:
            entry["phonetic"] = phonetic.strip()
        if case_sensitive is not None:
            entry["case_sensitive"] = case_sensitive
        
        entry["modified"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.save_dictionary()
        print(f"Updated dictionary entry: {entry['word']}")
        return True
    
    def delete_entry(self, entry_id: str) -> bool:
        """
        Delete a dictionary entry
        
        Args:
            entry_id: ID of the entry to delete
            
        Returns:
            True if successful, False otherwise
        """
        entry = self.get_entry_by_id(entry_id)
        if not entry:
            print(f"Error: Entry with ID {entry_id} not found")
            return False
        
        self.entries = [e for e in self.entries if e["id"] != entry_id]
        self.save_dictionary()
        print(f"Deleted dictionary entry: {entry['word']}")
        return True
    
    def get_entries(self, sort_by: str = "word") -> List[Dict]:
        """
        Get all dictionary entries
        
        Args:
            sort_by: Field to sort by ("word", "created", "usage_count")
            
        Returns:
            List of dictionary entries
        """
        if sort_by == "word":
            return sorted(self.entries, key=lambda x: x["word"].lower())
        elif sort_by == "created":
            return sorted(self.entries, key=lambda x: x.get("created", ""), reverse=True)
        elif sort_by == "usage_count":
            return sorted(self.entries, key=lambda x: x.get("usage_count", 0), reverse=True)
        return self.entries
    
    def get_entry_by_id(self, entry_id: str) -> Optional[Dict]:
        """
        Get a specific entry by ID
        
        Args:
            entry_id: ID of the entry
            
        Returns:
            Entry dict or None if not found
        """
        for entry in self.entries:
            if entry["id"] == entry_id:
                return entry
        return None
    
    def find_entry(self, word: str, case_sensitive: bool = False) -> Optional[Dict]:
        """
        Find an entry by word
        
        Args:
            word: Word to search for
            case_sensitive: Whether to match case
            
        Returns:
            Entry dict or None if not found
        """
        search_word = word if case_sensitive else word.lower()
        for entry in self.entries:
            entry_word = entry["word"] if case_sensitive else entry["word"].lower()
            if entry_word == search_word:
                return entry
        return None
    
    def search_entries(self, query: str) -> List[Dict]:
        """
        Search entries by partial match
        
        Args:
            query: Search query
            
        Returns:
            List of matching entries
        """
        query_lower = query.lower()
        results = []
        for entry in self.entries:
            if (query_lower in entry["word"].lower() or 
                query_lower in entry.get("replacement", "").lower() or
                query_lower in entry.get("phonetic", "").lower()):
                results.append(entry)
        return results
    
    def clear_dictionary(self) -> bool:
        """
        Clear all dictionary entries
        
        Returns:
            True if successful, False otherwise
        """
        self.entries = []
        return self.save_dictionary()
    
    def increment_usage(self, entry_id: str) -> bool:
        """
        Increment usage count for an entry
        
        Args:
            entry_id: ID of the entry
            
        Returns:
            True if successful, False otherwise
        """
        entry = self.get_entry_by_id(entry_id)
        if entry:
            entry["usage_count"] = entry.get("usage_count", 0) + 1
            return self.save_dictionary()
        return False
    
    def get_statistics(self) -> Dict:
        """
        Get dictionary statistics
        
        Returns:
            Dict with statistics
        """
        return {
            "total_entries": len(self.entries),
            "case_sensitive_entries": sum(1 for e in self.entries if e.get("case_sensitive", False)),
            "entries_with_phonetic": sum(1 for e in self.entries if e.get("phonetic", "")),
            "total_usage": sum(e.get("usage_count", 0) for e in self.entries)
        }
    
    def _generate_id(self) -> str:
        """
        Generate a unique ID for an entry
        
        Returns:
            Unique ID string
        """
        import uuid
        return str(uuid.uuid4())
    
    def export_dictionary(self, filepath: str) -> bool:
        """
        Export dictionary to a file
        
        Args:
            filepath: Path to export file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.entries, f, indent=2, ensure_ascii=False)
            print(f"Exported dictionary to {filepath}")
            return True
        except Exception as e:
            print(f"Error exporting dictionary: {e}")
            return False
    
    def import_dictionary(self, filepath: str, merge: bool = False) -> bool:
        """
        Import dictionary from a file
        
        Args:
            filepath: Path to import file
            merge: If True, merge with existing entries; if False, replace
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                imported_entries = json.load(f)
            
            if not merge:
                self.entries = imported_entries
            else:
                # Merge, avoiding duplicates
                existing_words = {e["word"].lower() for e in self.entries}
                for entry in imported_entries:
                    if entry["word"].lower() not in existing_words:
                        self.entries.append(entry)
            
            self.save_dictionary()
            print(f"Imported {len(imported_entries)} entries")
            return True
        except Exception as e:
            print(f"Error importing dictionary: {e}")
            return False
