"""
History Manager Module
Handles storage and retrieval of transcription history
"""

import json
import os
import threading
from datetime import datetime
import uuid


class HistoryManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(self.data_dir, exist_ok=True)

        self.history_file = os.path.join(self.data_dir, "history.json")
        self.history = self.load_history()
        self._save_lock = threading.Lock()  # Prevent concurrent writes
        self._pending_save = None  # Track pending save thread
    
    def load_history(self):
        """Load history from JSON file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return []
        except Exception as e:
            print(f"Error loading history: {e}")
            return []
    
    def save_history(self, async_mode=True):
        """
        Save history to JSON file

        Args:
            async_mode: If True, save in background thread (default). If False, save synchronously.
        """
        if async_mode:
            self._save_history_async()
        else:
            self._save_history_sync()
        return True

    def _save_history_sync(self):
        """Synchronous save - blocks until complete"""
        try:
            with self._save_lock:
                with open(self.history_file, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving history: {e}")
            return False

    def _save_history_async(self):
        """Asynchronous save - runs in background thread"""
        # Cancel any pending save
        if self._pending_save and self._pending_save.is_alive():
            # Let the previous save complete, then start new one
            pass

        # Create a copy of history to save (prevent race conditions)
        history_copy = self.history.copy()

        def save_worker():
            try:
                with self._save_lock:
                    with open(self.history_file, 'w', encoding='utf-8') as f:
                        json.dump(history_copy, f, indent=2, ensure_ascii=False)
            except Exception as e:
                print(f"Error saving history (async): {e}")

        self._pending_save = threading.Thread(target=save_worker, daemon=True)
        self._pending_save.start()
    
    def add_entry(self, text, duration, language="English"):
        """Add a new transcription entry"""
        try:
            entry = {
                "id": str(uuid.uuid4()),
                "text": text,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "duration": self.format_duration(duration),
                "language": language
            }
            
            self.history.insert(0, entry)  # Add to beginning
            self.save_history()
            
            return entry
            
        except Exception as e:
            print(f"Error adding history entry: {e}")
            return None
    
    def get_entries(self, limit=None):
        """Get history entries"""
        if limit:
            return self.history[:limit]
        return self.history
    
    def search_entries(self, query="", language=None, date_from=None, date_to=None):
        """
        Search history entries with filters
        
        Args:
            query: Text to search for in transcription content
            language: Filter by language (e.g., "English", "Spanish")
            date_from: Filter entries from this date (datetime object or string)
            date_to: Filter entries up to this date (datetime object or string)
        
        Returns:
            List of matching history entries
        """
        results = self.history.copy()
        
        # Filter by text content
        if query:
            query_lower = query.lower()
            results = [
                entry for entry in results
                if query_lower in entry['text'].lower()
            ]
        
        # Filter by language
        if language and language != "All Languages":
            results = [
                entry for entry in results
                if entry.get('language', '').lower() == language.lower()
            ]
        
        # Filter by date range
        if date_from or date_to:
            filtered = []
            for entry in results:
                try:
                    entry_date = datetime.strptime(entry['timestamp'], "%Y-%m-%d %H:%M:%S")
                    
                    # Convert string dates to datetime if needed
                    if isinstance(date_from, str):
                        date_from = datetime.strptime(date_from, "%Y-%m-%d")
                    if isinstance(date_to, str):
                        date_to = datetime.strptime(date_to, "%Y-%m-%d")
                    
                    # Check date range
                    if date_from and entry_date < date_from:
                        continue
                    if date_to:
                        # Add one day to include the entire end date
                        date_to_end = date_to.replace(hour=23, minute=59, second=59)
                        if entry_date > date_to_end:
                            continue
                    
                    filtered.append(entry)
                except Exception as e:
                    print(f"Error parsing date for entry: {e}")
                    # Include entry if date parsing fails
                    filtered.append(entry)
            
            results = filtered
        
        return results
    
    def delete_entry(self, entry_id):
        """Delete a history entry"""
        try:
            self.history = [e for e in self.history if e['id'] != entry_id]
            self.save_history()
            return True
        except Exception as e:
            print(f"Error deleting history entry: {e}")
            return False
    
    def clear_history(self):
        """Clear all history"""
        try:
            self.history = []
            self.save_history()
            return True
        except Exception as e:
            print(f"Error clearing history: {e}")
            return False
    
    def format_duration(self, seconds):
        """Format duration in seconds to readable string"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
