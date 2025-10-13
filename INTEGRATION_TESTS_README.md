# WisperFlow Local - Integration Tests

## Overview

Comprehensive integration test suite for WisperFlow Local that validates end-to-end workflows and component interactions.

## Test Coverage

### 1. Recording to Transcription Flow (`TestRecordingToTranscriptionFlow`)
Tests the complete workflow from audio recording to transcription and history storage.

**Test Cases:**
- `test_complete_recording_flow` - Start recording → Stop → Transcribe → Save to history
- `test_recording_with_dictionary_application` - Recording → Transcription → Dictionary replacement → History

**Coverage:**
- AudioRecorder integration with TranscriptionEngine
- Transcription result processing
- History entry creation
- Dictionary application during transcription

### 2. File Import and Batch Processing (`TestFileImportAndBatchProcessing`)
Tests file import workflows and batch processing capabilities.

**Test Cases:**
- `test_single_file_import` - Import audio file → Transcribe → Save to history
- `test_batch_file_processing` - Import multiple files → Batch transcribe → Save all
- `test_batch_processing_with_error_handling` - Batch processing with partial failures

**Coverage:**
- Single file import workflow
- Batch processing of multiple files
- Error handling and recovery
- History management for imported files

### 3. History Management Flow (`TestHistoryManagementFlow`)
Tests complete history management workflows including CRUD operations and persistence.

**Test Cases:**
- `test_add_search_filter_delete_flow` - Add → Search → Filter → Delete entries
- `test_history_persistence_flow` - Add → Save → Load → Verify
- `test_date_range_filtering` - Filter entries by date range

**Coverage:**
- Entry creation and retrieval
- Search functionality
- Language filtering
- Date range filtering
- Entry deletion
- Persistence (save/load)

### 4. Settings Application Flow (`TestSettingsApplicationFlow`)
Tests how settings changes affect application behavior.

**Test Cases:**
- `test_language_setting_application` - Change language → Verify transcription uses new language
- `test_model_setting_application` - Change model → Verify new model is loaded
- `test_settings_persistence` - Change settings → Save → Load → Verify

**Coverage:**
- Language setting application
- Model setting changes
- Settings persistence
- Settings reload

### 5. Export Functionality (`TestExportFunctionality`)
Tests all export formats and workflows.

**Test Cases:**
- `test_text_export` - Export transcription as TXT
- `test_json_export` - Export transcription as JSON with metadata
- `test_subtitle_export_srt` - Export with timestamps as SRT subtitles
- `test_history_export` - Export complete history

**Coverage:**
- TXT export format
- JSON export with metadata
- SRT subtitle format
- History export
- File creation and content verification

### 6. Speaker Diarization Integration (`TestSpeakerDiarizationIntegration`)
Tests speaker diarization integration with transcription.

**Test Cases:**
- `test_transcription_with_speaker_labels` - Transcribe → Apply diarization → Format with labels
- `test_custom_speaker_names` - Apply custom names to speakers

**Coverage:**
- Speaker segment merging
- Speaker label formatting
- Custom speaker names
- Multi-speaker transcription

## Running Integration Tests

### Quick Start (Windows)
```batch
run_integration_tests.bat
```

### Cross-Platform
```bash
python run_integration_tests.py
```

### Run All Tests (Unit + Integration)
```batch
# Windows
run_all_tests.bat

# Cross-platform
python run_all_tests.py
```

### Individual Test Classes
```bash
# Run specific test class
python -m unittest test_integration.TestRecordingToTranscriptionFlow
python -m unittest test_integration.TestFileImportAndBatchProcessing
python -m unittest test_integration.TestHistoryManagementFlow
python -m unittest test_integration.TestSettingsApplicationFlow
python -m unittest test_integration.TestExportFunctionality
python -m unittest test_integration.TestSpeakerDiarizationIntegration

# Run specific test
python -m unittest test_integration.TestRecordingToTranscriptionFlow.test_complete_recording_flow
```

### With Verbose Output
```bash
python -m unittest test_integration -v
```

## Test Structure

Integration tests follow this pattern:

```python
class TestWorkflowName(unittest.TestCase):
    def setUp(self):
        # Initialize components needed for workflow
        self.settings_manager = SettingsManager()
        self.transcription_engine = TranscriptionEngine(...)
        # etc.
    
    def tearDown(self):
        # Clean up temporary files and resources
        pass
    
    def test_complete_workflow(self):
        # Step 1: Initial action
        # Step 2: Process
        # Step 3: Verify results
        # Step 4: Verify persistence
        pass
```

## Key Differences from Unit Tests

| Aspect | Unit Tests | Integration Tests |
|--------|-----------|-------------------|
| **Scope** | Single component | Multiple components |
| **Dependencies** | Heavily mocked | Real interactions |
| **Speed** | Very fast (<1s) | Slower (1-5s) |
| **Purpose** | Verify individual functions | Verify workflows |
| **Isolation** | Complete isolation | Component integration |

## Mocking Strategy

Integration tests use **selective mocking**:

- ✅ **Mocked**: External dependencies (ML models, audio hardware)
- ✅ **Real**: Component interactions, data flow, persistence
- ✅ **Temporary**: File system operations use temp directories

Example:
```python
# Mock external dependencies
with patch('src.transcription_engine.whisper.load_model'):
    engine = TranscriptionEngine(settings, dictionary)
    engine.model = Mock()  # Mock the ML model

# Use real component interactions
history_manager = HistoryManager()  # Real history manager
result = engine.transcribe('file.wav')  # Real transcription flow
history_manager.add_entry(result['text'])  # Real history operation
```

## Test Data Management

Integration tests use temporary directories for isolation:

```python
def setUp(self):
    self.temp_dir = tempfile.mkdtemp()

def tearDown(self):
    import shutil
    shutil.rmtree(self.temp_dir)
```

## Continuous Integration

Integration tests can be added to CI/CD pipelines:

```yaml
# GitHub Actions example
- name: Run Integration Tests
  run: python run_integration_tests.py

- name: Run All Tests
  run: python run_all_tests.py
```

## Test Statistics

- **Test Classes**: 6
- **Test Cases**: 15+
- **Workflows Covered**: 
  - Recording to transcription
  - File import and batch processing
  - History management
  - Settings application
  - Export functionality
  - Speaker diarization

## Benefits

✅ **End-to-End Validation**: Ensures complete workflows function correctly
✅ **Integration Verification**: Validates component interactions
✅ **Regression Prevention**: Catches integration bugs early
✅ **Real-World Scenarios**: Tests actual user workflows
✅ **Confidence**: Provides assurance that features work together

## Common Assertions

```python
# Workflow completion
self.assertTrue(workflow_completed)

# Data flow verification
self.assertEqual(output, expected_output)

# Persistence verification
self.assertTrue(os.path.exists(saved_file))

# Component interaction
self.assertEqual(component_a.output, component_b.input)

# State verification
self.assertEqual(manager.get_state(), expected_state)
```

## Troubleshooting

### Tests Fail Due to Missing Dependencies
```bash
pip install -r requirements.txt
```

### Temporary Files Not Cleaned Up
Integration tests use `tempfile.mkdtemp()` which should auto-clean. If issues persist:
```python
def tearDown(self):
    import shutil
    if os.path.exists(self.temp_dir):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
```

### Mock Not Working
Ensure mocks are applied before component initialization:
```python
with patch('module.dependency'):
    component = Component()  # Initialized with mock
```

## Next Steps

Future integration test enhancements:
- UI component integration tests
- Performance benchmarks for workflows
- Load testing for batch processing
- Network/API integration tests (if added)
- Database integration tests (if added)

## Best Practices

1. **Test Real Workflows**: Focus on actual user scenarios
2. **Minimize Mocking**: Only mock external dependencies
3. **Use Temp Files**: Isolate file system operations
4. **Clean Up**: Always clean up resources in tearDown
5. **Verify State**: Check component state after operations
6. **Test Error Paths**: Include error handling scenarios
7. **Document Workflows**: Clearly describe what's being tested

## Example: Adding a New Integration Test

```python
class TestNewWorkflow(unittest.TestCase):
    """Test description of the workflow"""
    
    def setUp(self):
        """Initialize components"""
        self.temp_dir = tempfile.mkdtemp()
        self.component_a = ComponentA()
        self.component_b = ComponentB()
    
    def tearDown(self):
        """Clean up"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_workflow_name(self):
        """Test: Step 1 -> Step 2 -> Step 3"""
        # Arrange
        input_data = "test data"
        
        # Act - Step 1
        result_1 = self.component_a.process(input_data)
        
        # Act - Step 2
        result_2 = self.component_b.process(result_1)
        
        # Assert
        self.assertIsNotNone(result_2)
        self.assertEqual(result_2.status, 'success')
```

---

**Last Updated**: 2025-10-13
**Test Framework**: Python unittest
**Test Type**: Integration Tests
**Total Test Cases**: 15+

