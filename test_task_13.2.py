"""
Test Suite for Task 13.2: Dictionary Integration with Whisper

Tests the integration of custom dictionary with transcription engine
to post-process transcriptions and apply word replacements.
"""

import os
import sys
import tempfile
import numpy as np
import soundfile as sf

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from transcription_engine import TranscriptionEngine
from dictionary_manager import DictionaryManager
from settings_manager import SettingsManager


class TestDictionaryIntegration:
    """Test dictionary integration with transcription engine"""
    
    def __init__(self):
        self.test_data_dir = "test_data_13_2"
        self.settings_manager = SettingsManager()
        self.dictionary_manager = DictionaryManager(data_dir=self.test_data_dir)
        self.transcription_engine = TranscriptionEngine(self.settings_manager, self.dictionary_manager)
        self.passed = 0
        self.failed = 0
    
    def setup(self):
        """Setup test environment"""
        print("\n" + "="*70)
        print("TASK 13.2 TEST SUITE: Dictionary Integration with Whisper")
        print("="*70)
        
        # Create test data directory
        os.makedirs(self.test_data_dir, exist_ok=True)
        
        # Clear any existing dictionary
        self.dictionary_manager.clear_dictionary()
        
        print("✓ Test environment setup complete\n")
    
    def teardown(self):
        """Cleanup test environment"""
        import shutil
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)
        print("\n✓ Test environment cleaned up")
    
    def assert_test(self, condition, test_name, details=""):
        """Assert test condition and track results"""
        if condition:
            self.passed += 1
            print(f"✓ PASS: {test_name}")
            if details:
                print(f"  → {details}")
        else:
            self.failed += 1
            print(f"✗ FAIL: {test_name}")
            if details:
                print(f"  → {details}")
    
    def test_dictionary_application_basic(self):
        """Test 13.2.1: Basic dictionary word replacement"""
        print("\n--- Test 13.2.1: Basic Dictionary Word Replacement ---")
        
        # Add dictionary entry
        self.dictionary_manager.add_entry(
            word="hello",
            replacement="greetings"
        )
        
        # Test text with the word
        test_text = "Hello world, hello there!"
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # Should replace both occurrences (case-insensitive by default)
        expected = "greetings world, greetings there!"
        self.assert_test(
            result.lower() == expected.lower(),
            "Basic word replacement",
            f"Input: '{test_text}' → Output: '{result}'"
        )
    
    def test_case_sensitive_replacement(self):
        """Test 13.2.2: Case-sensitive dictionary replacement"""
        print("\n--- Test 13.2.2: Case-Sensitive Replacement ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add case-sensitive entry
        self.dictionary_manager.add_entry(
            word="API",
            replacement="Application Programming Interface",
            case_sensitive=True
        )
        
        # Test with exact case
        test_text = "The API is working. The api is different."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # Should only replace "API", not "api"
        self.assert_test(
            "Application Programming Interface" in result and "api" in result,
            "Case-sensitive replacement",
            f"Output: '{result}'"
        )
    
    def test_word_boundary_matching(self):
        """Test 13.2.3: Word boundary matching (no partial matches)"""
        print("\n--- Test 13.2.3: Word Boundary Matching ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry for "test"
        self.dictionary_manager.add_entry(
            word="test",
            replacement="examination"
        )
        
        # Test with partial matches
        test_text = "This is a test. Testing is important. Contest results."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # Should only replace "test", not "Testing" or "Contest"
        self.assert_test(
            "examination" in result and "Testing" in result and "Contest" in result,
            "Word boundary matching",
            f"Output: '{result}'"
        )
    
    def test_multiple_replacements(self):
        """Test 13.2.4: Multiple dictionary entries applied"""
        print("\n--- Test 13.2.4: Multiple Dictionary Entries ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add multiple entries
        self.dictionary_manager.add_entry(word="AI", replacement="Artificial Intelligence")
        self.dictionary_manager.add_entry(word="ML", replacement="Machine Learning")
        self.dictionary_manager.add_entry(word="DL", replacement="Deep Learning")
        
        # Test text with all terms
        test_text = "AI and ML are related. DL is a subset of ML."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # All should be replaced
        has_all = (
            "Artificial Intelligence" in result and
            "Machine Learning" in result and
            "Deep Learning" in result
        )
        
        self.assert_test(
            has_all,
            "Multiple replacements",
            f"Output: '{result}'"
        )
    
    def test_technical_terminology(self):
        """Test 13.2.5: Technical terminology replacement"""
        print("\n--- Test 13.2.5: Technical Terminology ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add technical terms
        self.dictionary_manager.add_entry(word="kubernetes", replacement="Kubernetes")
        self.dictionary_manager.add_entry(word="docker", replacement="Docker")
        self.dictionary_manager.add_entry(word="postgres", replacement="PostgreSQL")
        
        # Test text
        test_text = "We use kubernetes with docker and postgres database."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # Check proper capitalization
        has_all = (
            "Kubernetes" in result and
            "Docker" in result and
            "PostgreSQL" in result
        )
        
        self.assert_test(
            has_all,
            "Technical terminology replacement",
            f"Output: '{result}'"
        )
    
    def test_usage_count_tracking(self):
        """Test 13.2.6: Usage count increments on replacement"""
        print("\n--- Test 13.2.6: Usage Count Tracking ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry
        entry = self.dictionary_manager.add_entry(
            word="python",
            replacement="Python"
        )
        entry_id = entry['id']
        
        # Initial usage count should be 0
        initial_count = self.dictionary_manager.get_entry_by_id(entry_id)['usage_count']
        
        # Apply dictionary multiple times
        test_text = "I love python programming. Python is great."
        self.transcription_engine._apply_dictionary(test_text)
        
        # Check usage count increased
        final_count = self.dictionary_manager.get_entry_by_id(entry_id)['usage_count']
        
        self.assert_test(
            final_count > initial_count,
            "Usage count tracking",
            f"Initial: {initial_count}, Final: {final_count}"
        )
    
    def test_empty_text_handling(self):
        """Test 13.2.7: Handle empty or None text"""
        print("\n--- Test 13.2.7: Empty Text Handling ---")
        
        # Test with None
        result_none = self.transcription_engine._apply_dictionary(None)
        
        # Test with empty string
        result_empty = self.transcription_engine._apply_dictionary("")
        
        self.assert_test(
            result_none is None and result_empty == "",
            "Empty text handling",
            "None and empty strings handled correctly"
        )
    
    def test_no_dictionary_entries(self):
        """Test 13.2.8: Text unchanged when dictionary is empty"""
        print("\n--- Test 13.2.8: Empty Dictionary ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Test text
        test_text = "This text should remain unchanged."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        self.assert_test(
            result == test_text,
            "Empty dictionary handling",
            "Text unchanged when no dictionary entries"
        )
    
    def test_special_characters_in_words(self):
        """Test 13.2.9: Handle special characters in dictionary words"""
        print("\n--- Test 13.2.9: Special Characters ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry with special characters
        self.dictionary_manager.add_entry(
            word="C++",
            replacement="C Plus Plus"
        )
        
        # Test text
        test_text = "I program in C++ language."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        self.assert_test(
            "C Plus Plus" in result,
            "Special characters in words",
            f"Output: '{result}'"
        )
    
    def test_dictionary_reload(self):
        """Test 13.2.10: Dictionary reload functionality"""
        print("\n--- Test 13.2.10: Dictionary Reload ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry
        self.dictionary_manager.add_entry(word="test", replacement="examination")
        
        # Reload dictionary in transcription engine
        self.transcription_engine.reload_dictionary()
        
        # Test that reloaded dictionary works
        test_text = "This is a test."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        self.assert_test(
            "examination" in result,
            "Dictionary reload",
            "Dictionary reloaded successfully"
        )
    
    def test_integration_with_transcription(self):
        """Test 13.2.11: Integration with actual transcription (mock)"""
        print("\n--- Test 13.2.11: Transcription Integration ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add dictionary entries for common transcription errors
        self.dictionary_manager.add_entry(word="wisper", replacement="Whisper")
        self.dictionary_manager.add_entry(word="transcribe", replacement="transcribe")
        
        # Simulate transcription result
        mock_result = {
            "text": "This is a wisper transcribe test.",
            "segments": [
                {"text": "This is a wisper transcribe test."}
            ]
        }
        
        # Apply dictionary (simulating what happens in transcribe method)
        mock_result['text'] = self.transcription_engine._apply_dictionary(mock_result['text'])
        for segment in mock_result['segments']:
            segment['text'] = self.transcription_engine._apply_dictionary(segment['text'])
        
        # Check results
        text_correct = "Whisper" in mock_result['text']
        segment_correct = "Whisper" in mock_result['segments'][0]['text']
        
        self.assert_test(
            text_correct and segment_correct,
            "Transcription integration",
            f"Text: '{mock_result['text']}'"
        )
    
    def test_phonetic_hints_storage(self):
        """Test 13.2.12: Phonetic hints are stored (for future use)"""
        print("\n--- Test 13.2.12: Phonetic Hints Storage ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry with phonetic hint
        entry = self.dictionary_manager.add_entry(
            word="GIF",
            replacement="Graphics Interchange Format",
            phonetic="jif"
        )
        
        # Verify phonetic hint is stored
        stored_entry = self.dictionary_manager.get_entry_by_id(entry['id'])
        
        self.assert_test(
            stored_entry['phonetic'] == "jif",
            "Phonetic hints storage",
            f"Phonetic: '{stored_entry['phonetic']}'"
        )
    
    def test_complex_multi_word_replacement(self):
        """Test 13.2.13: Multi-word phrase replacement"""
        print("\n--- Test 13.2.13: Multi-Word Replacement ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add multi-word entry
        self.dictionary_manager.add_entry(
            word="New York",
            replacement="New York City"
        )
        
        # Test text
        test_text = "I visited New York last summer."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        self.assert_test(
            "New York City" in result,
            "Multi-word replacement",
            f"Output: '{result}'"
        )
    
    def test_unicode_characters(self):
        """Test 13.2.14: Handle Unicode characters in dictionary"""
        print("\n--- Test 13.2.14: Unicode Characters ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add entry with Unicode
        self.dictionary_manager.add_entry(
            word="cafe",
            replacement="café"
        )
        
        # Test text
        test_text = "Let's meet at the cafe."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        self.assert_test(
            "café" in result,
            "Unicode character handling",
            f"Output: '{result}'"
        )
    
    def test_overlapping_patterns(self):
        """Test 13.2.15: Handle overlapping dictionary patterns"""
        print("\n--- Test 13.2.15: Overlapping Patterns ---")
        
        # Clear dictionary
        self.dictionary_manager.clear_dictionary()
        
        # Add overlapping entries
        self.dictionary_manager.add_entry(word="data", replacement="DATA")
        self.dictionary_manager.add_entry(word="database", replacement="DATABASE")
        
        # Test text
        test_text = "The data is in the database."
        result = self.transcription_engine._apply_dictionary(test_text)
        
        # Both should be replaced correctly
        has_both = "DATA" in result and "DATABASE" in result
        
        self.assert_test(
            has_both,
            "Overlapping patterns",
            f"Output: '{result}'"
        )
    
    def run_all_tests(self):
        """Run all tests"""
        self.setup()
        
        try:
            # Run all test methods
            self.test_dictionary_application_basic()
            self.test_case_sensitive_replacement()
            self.test_word_boundary_matching()
            self.test_multiple_replacements()
            self.test_technical_terminology()
            self.test_usage_count_tracking()
            self.test_empty_text_handling()
            self.test_no_dictionary_entries()
            self.test_special_characters_in_words()
            self.test_dictionary_reload()
            self.test_integration_with_transcription()
            self.test_phonetic_hints_storage()
            self.test_complex_multi_word_replacement()
            self.test_unicode_characters()
            self.test_overlapping_patterns()
            
        finally:
            self.teardown()
        
        # Print summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Total Tests: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        
        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED! Task 13.2 implementation is complete.")
        else:
            print(f"\n⚠️  {self.failed} test(s) failed. Please review.")
        
        print("="*70)
        
        return self.failed == 0


def main():
    """Main test execution"""
    print("\n" + "="*70)
    print("TASK 13.2: Integrate Dictionary with Whisper")
    print("="*70)
    print("\nThis test suite validates:")
    print("  • Dictionary word replacement in transcriptions")
    print("  • Case-sensitive and case-insensitive matching")
    print("  • Word boundary detection (no partial matches)")
    print("  • Multiple dictionary entries")
    print("  • Technical terminology handling")
    print("  • Usage count tracking")
    print("  • Special characters and Unicode support")
    print("  • Integration with transcription engine")
    
    tester = TestDictionaryIntegration()
    success = tester.run_all_tests()
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
