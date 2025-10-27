"""
Integration Test Runner for WisperFlow Local
Runs all integration tests with detailed reporting
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def run_integration_tests():
    """Run all integration tests"""
    print("=" * 70)
    print("WisperFlow Local - Integration Test Suite")
    print("=" * 70)
    print()
    
    # Discover and run integration tests
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName('test_integration')
    
    # Run with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 70)
    print("Integration Test Summary")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print("=" * 70)
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    sys.exit(run_integration_tests())
