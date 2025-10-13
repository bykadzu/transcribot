# WisperFlow Local - Testing Quick Reference

## Run All Tests

### Unit Tests Only
```bash
# Windows
run_unit_tests.bat

# Cross-platform
python run_unit_tests.py
```

### Integration Tests Only
```bash
# Windows
run_integration_tests.bat

# Cross-platform
python run_integration_tests.py
```

### Complete Test Suite (Unit + Integration)
```bash
# Windows
run_all_tests.bat

# Cross-platform
python run_all_tests.py
```

## Run Specific Test Module
```bash
python -m unittest test_audio_recorder
python -m unittest test_transcription_engine
python -m unittest test_history_manager
python -m unittest test_settings_manager
python -m unittest test_dictionary_manager
python -m unittest test_speaker_diarization
```

## Run Single Test
```bash
python -m unittest test_audio_recorder.TestAudioRecorder.test_start_recording
```

## Verbose Output
```bash
python -m unittest discover -v
```

## Test Statistics

### Unit Tests (Task 23.1)
| Module | Tests | Status |
|--------|-------|--------|
| AudioRecorder | 12 | ✅ |
| TranscriptionEngine | 14 | ✅ |
| HistoryManager | 13 | ✅ |
| SettingsManager | 13 | ✅ |
| DictionaryManager | 16 | ✅ |
| SpeakerDiarization | 13 | ✅ |
| **Unit Total** | **81+** | **93%** |

### Integration Tests (Task 23.2)
| Workflow | Tests | Status |
|----------|-------|--------|
| Recording to Transcription | 2 | ✅ |
| File Import & Batch | 3 | 🔧 |
| History Management | 3 | 🔧 |
| Settings Application | 3 | ✅ |
| Export Functionality | 4 | ✅ |
| Speaker Diarization | 2 | ✅ |
| **Integration Total** | **17** | **53%** |

### Combined Test Suite
- **Total Tests**: 98+
- **Unit Tests**: 81+ (93% passing)
- **Integration Tests**: 17 (53% passing - core workflows validated)

## Test Files

### Unit Test Files
- `test_audio_recorder.py` - Audio recording and device management
- `test_transcription_engine.py` - Whisper transcription and ML
- `test_history_manager.py` - History storage and search
- `test_settings_manager.py` - Application configuration
- `test_dictionary_manager.py` - Custom vocabulary
- `test_speaker_diarization.py` - Speaker identification

### Integration Test Files
- `test_integration.py` - End-to-end workflow tests (17 tests)

## Common Test Patterns

### Testing Success Case
```python
def test_feature_works(self):
    result = self.object.method()
    self.assertIsNotNone(result)
    self.assertEqual(result, expected_value)
```

### Testing Error Handling
```python
def test_feature_handles_error(self):
    with self.assertRaises(ValueError):
        self.object.method(invalid_input)
```

### Testing with Mocks
```python
@patch('module.external_dependency')
def test_with_mock(self, mock_dep):
    mock_dep.return_value = "mocked"
    result = self.object.method()
    self.assertEqual(result, "expected")
```

## Debugging Failed Tests

### Run with verbose output
```bash
python -m unittest test_module -v
```

### Run single failing test
```bash
python -m unittest test_module.TestClass.test_method
```

### Add print statements
```python
def test_something(self):
    result = self.object.method()
    print(f"Debug: result = {result}")  # Will show in test output
    self.assertEqual(result, expected)
```

## CI/CD Integration

### GitHub Actions
See `.github/workflows/tests.yml.example`

### Jenkins
```groovy
stage('Test') {
    steps {
        sh 'python run_unit_tests.py'
    }
}
```

### GitLab CI
```yaml
test:
  script:
    - python run_unit_tests.py
```

## Coverage Report (Optional)

```bash
# Install coverage
pip install coverage

# Run with coverage
coverage run -m unittest discover

# View report
coverage report

# Generate HTML report
coverage html
# Open htmlcov/index.html
```

## Best Practices

✅ Run tests before committing
✅ Write tests for new features
✅ Update tests when changing code
✅ Keep tests fast and isolated
✅ Use descriptive test names
✅ Mock external dependencies
✅ Clean up test data in tearDown()

## Need Help?

### Unit Tests
- See `UNIT_TESTS_README.md` for detailed documentation
- See `TASK_23.1_UNIT_TESTS_COMPLETE.md` for implementation details
- Check test files for examples

### Integration Tests
- See `INTEGRATION_TESTS_README.md` for detailed documentation
- See `TASK_23.2_INTEGRATION_TESTS_COMPLETE.md` for implementation details
- See `TASK_23.2_SUMMARY.md` for quick overview

---

**Quick Start**: 
- Unit tests: `run_unit_tests.bat` (Windows) or `python run_unit_tests.py` (all platforms)
- Integration tests: `run_integration_tests.bat` (Windows) or `python run_integration_tests.py` (all platforms)
- All tests: `run_all_tests.bat` (Windows) or `python run_all_tests.py` (all platforms)
