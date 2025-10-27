"""
Complete Test Suite Runner for WisperFlow Local
Runs both unit tests and integration tests
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def run_all_tests():
    """Run all unit and integration tests"""
    print("=" * 70)
    print("WisperFlow Local - Complete Test Suite")
    print("=" * 70)
    print()
    
    # Discover all tests
    loader = unittest.TestLoader()
    
    # Load unit tests
    print("Loading unit tests...")
    unit_test_modules = [
        'test_audio_recorder',
        'test_dictionary_manager',
        'test_history_manager',
        'test_settings_manager',
        'test_speaker_diarization',
        'test_transcription_engine'
    ]
    
    unit_suite = unittest.TestSuite()
    for module in unit_test_modules:
        try:
            tests = loader.loadTestsFromName(module)
            unit_suite.addTests(tests)
        except Exception as e:
            print(f"Warning: Could not load {module}: {e}")
    
    # Load integration tests
    print("Loading integration tests...")
    try:
        integration_suite = loader.loadTestsFromName('test_integration')
    except Exception as e:
        print(f"Warning: Could not load integration tests: {e}")
        integration_suite = unittest.TestSuite()
    
    # Combine all tests
    all_tests = unittest.TestSuite([unit_suite, integration_suite])
    
    print()
    print("=" * 70)
    print("Running All Tests")
    print("=" * 70)
    print()
    
    # Run with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(all_tests)
    
    # Print summary
    print()
    print("=" * 70)
    print("Complete Test Summary")
    print("=" * 70)
    print(f"Total tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.wasSuccessful():
        print()
        print("✅ ALL TESTS PASSED!")
    else:
        print()
        print("❌ SOME TESTS FAILED")
    
    print("=" * 70)
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    sys.exit(run_all_tests())
