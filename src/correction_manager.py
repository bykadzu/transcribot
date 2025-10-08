"""
Correction Manager Module
Handles learning from user corrections and suggesting alternatives
"""

import json
import os
from datetime import datetime
import difflib


class CorrectionManager:
    def __init__(self, data_dir=None):
        """
        Initialize the Correction Manager

        Args:
            data_dir: Directory to store corrections data (default: data/)
        """
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(__file__), "..", "data")

        self.data_dir = data_dir
        self.corrections_file = os.path.join(data_dir, "corrections.json")
        self.corrections = {}
        self.load_corrections()

    def load_corrections(self):
        """Load corrections from JSON file"""
        try:
            # Ensure data directory exists
            os.makedirs(self.data_dir, exist_ok=True)

            if os.path.exists(self.corrections_file):
                with open(self.corrections_file, 'r', encoding='utf-8') as f:
                    self.corrections = json.load(f)
                print(f"Loaded {len(self.corrections)} correction patterns")
            else:
                self.corrections = {}
                self.save_corrections()

        except Exception as e:
            print(f"Error loading corrections: {e}")
            self.corrections = {}

    def save_corrections(self):
        """Save corrections to JSON file"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)

            with open(self.corrections_file, 'w', encoding='utf-8') as f:
                json.dump(self.corrections, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"Error saving corrections: {e}")

    def learn_correction(self, original, corrected, confidence=None):
        """
        Learn from a user correction

        Args:
            original: The original word/phrase from transcription
            corrected: The corrected word/phrase
            confidence: Optional confidence score of the original transcription
        """
        if not original or not corrected or original == corrected:
            return

        # Normalize to lowercase for pattern matching
        original_lower = original.lower()

        # Initialize entry if it doesn't exist
        if original_lower not in self.corrections:
            self.corrections[original_lower] = {
                'suggestions': {},
                'total_count': 0,
                'last_updated': None
            }

        # Add or update the correction
        if corrected not in self.corrections[original_lower]['suggestions']:
            self.corrections[original_lower]['suggestions'][corrected] = {
                'count': 0,
                'confidence_scores': []
            }

        # Increment count
        self.corrections[original_lower]['suggestions'][corrected]['count'] += 1
        self.corrections[original_lower]['total_count'] += 1

        # Store confidence score if provided
        if confidence is not None:
            self.corrections[original_lower]['suggestions'][corrected]['confidence_scores'].append(confidence)

            # Keep only last 10 confidence scores to save space
            if len(self.corrections[original_lower]['suggestions'][corrected]['confidence_scores']) > 10:
                self.corrections[original_lower]['suggestions'][corrected]['confidence_scores'] = \
                    self.corrections[original_lower]['suggestions'][corrected]['confidence_scores'][-10:]

        # Update timestamp
        self.corrections[original_lower]['last_updated'] = datetime.now().isoformat()

        # Save to file
        self.save_corrections()

        print(f"Learned correction: '{original}' -> '{corrected}'")

    def get_suggestions(self, word, max_suggestions=5):
        """
        Get correction suggestions for a word

        Args:
            word: The word to get suggestions for
            max_suggestions: Maximum number of suggestions to return

        Returns:
            List of suggestions sorted by relevance
        """
        suggestions = []

        if not word:
            return suggestions

        word_lower = word.lower()

        # 1. Check exact match in learned corrections
        if word_lower in self.corrections:
            correction_data = self.corrections[word_lower]['suggestions']

            # Sort by count (most frequently corrected first)
            sorted_corrections = sorted(
                correction_data.items(),
                key=lambda x: x[1]['count'],
                reverse=True
            )

            for corrected, data in sorted_corrections[:max_suggestions]:
                suggestions.append({
                    'word': corrected,
                    'reason': 'learned',
                    'count': data['count'],
                    'confidence': self._avg_confidence(data.get('confidence_scores', []))
                })

        # 2. Check similar words in corrections (fuzzy matching)
        if len(suggestions) < max_suggestions:
            similar_words = difflib.get_close_matches(
                word_lower,
                self.corrections.keys(),
                n=3,
                cutoff=0.7
            )

            for similar in similar_words:
                if similar != word_lower:  # Skip exact match already handled
                    correction_data = self.corrections[similar]['suggestions']

                    # Get top correction for this similar word
                    sorted_corrections = sorted(
                        correction_data.items(),
                        key=lambda x: x[1]['count'],
                        reverse=True
                    )

                    if sorted_corrections and len(suggestions) < max_suggestions:
                        corrected, data = sorted_corrections[0]
                        suggestions.append({
                            'word': corrected,
                            'reason': 'similar',
                            'count': data['count'],
                            'confidence': self._avg_confidence(data.get('confidence_scores', []))
                        })

        # 3. Add common alternatives (if we still need more suggestions)
        if len(suggestions) < max_suggestions:
            common_alternatives = self._get_common_alternatives(word)
            for alt in common_alternatives:
                if len(suggestions) >= max_suggestions:
                    break

                # Avoid duplicates
                if not any(s['word'] == alt for s in suggestions):
                    suggestions.append({
                        'word': alt,
                        'reason': 'common',
                        'count': 0,
                        'confidence': 0.0
                    })

        return suggestions

    def _avg_confidence(self, confidence_scores):
        """Calculate average confidence score"""
        if not confidence_scores:
            return 0.0
        return sum(confidence_scores) / len(confidence_scores)

    def _get_common_alternatives(self, word):
        """
        Get common alternative spellings or variations
        This is a basic implementation - could be enhanced with more sophisticated methods
        """
        alternatives = []
        word_lower = word.lower()

        # Common homophones and variations
        homophones = {
            'there': ['their', 'they\'re'],
            'their': ['there', 'they\'re'],
            'to': ['too', 'two'],
            'too': ['to', 'two'],
            'your': ['you\'re'],
            'you\'re': ['your'],
            'its': ['it\'s'],
            'it\'s': ['its'],
            'hear': ['here'],
            'here': ['hear'],
            'where': ['wear', 'ware'],
            'weather': ['whether'],
            'accept': ['except'],
            'affect': ['effect'],
        }

        if word_lower in homophones:
            alternatives.extend(homophones[word_lower])

        return alternatives

    def get_statistics(self):
        """Get statistics about learned corrections"""
        total_patterns = len(self.corrections)
        total_corrections = sum(c['total_count'] for c in self.corrections.values())

        return {
            'total_patterns': total_patterns,
            'total_corrections': total_corrections
        }

    def clear_corrections(self):
        """Clear all learned corrections"""
        self.corrections = {}
        self.save_corrections()
        print("All corrections cleared")

    def export_corrections(self, export_path):
        """
        Export corrections to a file

        Args:
            export_path: Path to export file
        """
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.corrections, f, indent=2, ensure_ascii=False)
            print(f"Corrections exported to {export_path}")
            return True
        except Exception as e:
            print(f"Error exporting corrections: {e}")
            return False

    def import_corrections(self, import_path):
        """
        Import corrections from a file

        Args:
            import_path: Path to import file
        """
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                imported = json.load(f)

            # Merge with existing corrections
            for word, data in imported.items():
                if word in self.corrections:
                    # Merge suggestions
                    for suggestion, suggestion_data in data['suggestions'].items():
                        if suggestion in self.corrections[word]['suggestions']:
                            # Add counts
                            self.corrections[word]['suggestions'][suggestion]['count'] += suggestion_data['count']
                            # Merge confidence scores
                            existing_scores = self.corrections[word]['suggestions'][suggestion].get('confidence_scores', [])
                            new_scores = suggestion_data.get('confidence_scores', [])
                            self.corrections[word]['suggestions'][suggestion]['confidence_scores'] = \
                                (existing_scores + new_scores)[-10:]  # Keep last 10
                        else:
                            self.corrections[word]['suggestions'][suggestion] = suggestion_data

                    # Update total count
                    self.corrections[word]['total_count'] += data['total_count']
                else:
                    # Add new correction pattern
                    self.corrections[word] = data

            self.save_corrections()
            print(f"Corrections imported from {import_path}")
            return True

        except Exception as e:
            print(f"Error importing corrections: {e}")
            return False
