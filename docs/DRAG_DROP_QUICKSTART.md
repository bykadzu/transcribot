# Drag-and-Drop Feature - Quick Start Guide

## Installation

### 1. Install New Dependency
The drag-and-drop feature requires the `tkinterdnd2` library:

```bash
pip install tkinterdnd2==0.3.0
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

### 2. Verify Installation
```bash
python -c "import tkinterdnd2; print('tkinterdnd2 installed successfully')"
```

Expected output: `tkinterdnd2 installed successfully`

## Testing the Feature

### Test 1: Basic Drag-and-Drop

1. **Start the application:**
   ```bash
   python src/main.py
   ```

2. **Prepare a test audio file:**
   - Find any audio file on your system (WAV, MP3, M4A, FLAC, OGG, WMA, or AAC)
   - Or download a sample: https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3

3. **Test the drag:**
   - Drag the audio file from your file explorer
   - Hover it over the WisperFlow window
   - **You should see:** Purple overlay appears with "Drop Audio Files Here"
   - **Color:** Purple background with lighter purple border
   - **Text:** Shows supported formats

4. **Test the drop:**
   - Release the file (drop it)
   - **You should see:**
     - Overlay disappears
     - Status changes to "Processing File"
     - Transcription area shows: "Audio file imported: [filename]"
     - Success message appears

### Test 2: Invalid File Format

1. **Drag a non-audio file** (e.g., .txt, .jpg, .pdf)
2. **Expected behavior:**
   - Overlay still appears (showing supported formats)
   - When dropped: Error message "Unsupported format: [filename]"
   - No processing occurs

### Test 3: Drag and Leave

1. **Drag an audio file** over the window
2. **Move it away** without dropping
3. **Expected behavior:**
   - Overlay appears when file enters
   - Overlay disappears when file leaves
   - No error messages
   - Application returns to normal state

### Test 4: Drop During Recording

1. **Click the record button** to start recording
2. **Drag an audio file** over the window
3. **Expected behavior:**
   - Overlay does NOT appear
   - If you drop anyway: Error message "Cannot import files while recording"
   - Recording continues uninterrupted

### Test 5: Multiple Files

1. **Select multiple audio files** in file explorer
2. **Drag them together** onto the window
3. **Expected behavior:**
   - Message: "Processing first file: [filename]"
   - Only the first file is processed
   - Others are ignored (for now)

## Visual Reference

### What You Should See

#### 1. Normal State (Ready to Record)
```
┌─────────────────────────────────────────┐
│ 🎙️ WisperFlow Local          ● Ready    │
│                                         │
│         Audio Transcription             │
│  Click the microphone button to start   │
│   recording, or drag audio files here   │
│                                         │
│              🎤                         │
│      Click to start recording           │
│              00:00                      │
│                                         │
│     Your transcription will appear...   │
└─────────────────────────────────────────┘
```

#### 2. Dragging Over Window
```
┌─────────────────────────────────────────┐
│                                         │
│ ╔═══════════════════════════════════╗   │
│ ║  🎙️ WisperFlow Local      ● Ready ║   │
│ ║                                   ║   │
│ ║           📁                      ║   │
│ ║                                   ║   │
│ ║    Drop Audio Files Here          ║   │
│ ║                                   ║   │
│ ║  Supported: WAV, MP3, M4A,        ║   │
│ ║             FLAC, OGG, WMA, AAC   ║   │
│ ║                                   ║   │
│ ╚═══════════════════════════════════╝   │
│                                         │
└─────────────────────────────────────────┘
```
*Purple overlay with border*

#### 3. File Processing
```
┌─────────────────────────────────────────┐
│ 🎙️ WisperFlow Local  ● Processing File  │
│                                         │
│         Audio Transcription             │
│                                         │
│  Transcription:                         │
│  ┌───────────────────────────────────┐  │
│  │ Audio file imported: song.mp3     │  │
│  │                                   │  │
│  │ File path: C:\Users\...\song.mp3 │  │
│  │                                   │  │
│  │ Transcription functionality will  │  │
│  │ be implemented in the next phase. │  │
│  └───────────────────────────────────┘  │
│                                         │
│  ✓ Importing: song.mp3                  │
└─────────────────────────────────────────┘
```

## Troubleshooting

### Issue: Overlay doesn't appear

**Possible causes:**
1. tkinterdnd2 not installed
   - **Solution:** `pip install tkinterdnd2`

2. Application is recording
   - **Solution:** Stop recording first

3. Wrong window (not on record panel)
   - **Solution:** Navigate to the Record tab

### Issue: "Cannot import files while recording"

**Cause:** You're trying to drop a file while recording is active

**Solution:**
- Click the record button to stop recording
- Then drop the file

### Issue: "Unsupported format" error

**Cause:** File format is not supported

**Solution:**
- Convert file to supported format (WAV, MP3, M4A, FLAC, OGG, WMA, AAC)
- Use online converter or audio software

### Issue: File drops but nothing happens

**Check:**
1. File actually exists at that path
2. File has correct extension
3. Check console for error messages
4. Ensure Python has read permissions for the file

## Automated Tests

Run the test script to verify functionality:

```bash
python test_drag_drop.py
```

Expected output:
```
============================================================
Drag-and-Drop Functionality Tests
============================================================
Testing file path parsing...
  Test 1: PASSED
  Test 2: PASSED
  Test 3: PASSED
  Test 4: PASSED
  Test 5: PASSED

Testing file extension validation...
  Supported formats: .wav, .mp3, .m4a, .flac, .ogg, .wma, .aac
  .wav: VALID
  .mp3: VALID
  .m4a: VALID
  .flac: VALID
  .ogg: VALID
  .wma: VALID
  .aac: VALID

  Unsupported formats should be rejected:
  .txt: CORRECTLY REJECTED
  .jpg: CORRECTLY REJECTED
  .pdf: CORRECTLY REJECTED
  .doc: CORRECTLY REJECTED
  .mp4: CORRECTLY REJECTED

Testing drag overlay creation...
  Drag overlay: CREATED
  Initial state: HIDDEN (correct)

============================================================
All tests PASSED!
============================================================
```

## Current Limitations

### What Works Now:
- Drag-and-drop UI with visual feedback
- File validation (format checking)
- Multiple file handling (first file only)
- Error handling and user feedback
- Integration with existing UI

### What's Not Implemented Yet:
- **Actual transcription of dropped files**
  - Currently shows placeholder message
  - Will be implemented in next phase
- **Batch processing of multiple files**
  - Only first file is processed
- **Audio format conversion**
  - May be needed for some formats

## Next Steps

After testing, the next implementation phase will add:

1. **File transcription logic** in `transcribe_imported_file()`
2. **Format conversion** using pydub if needed
3. **Integration** with existing TranscriptionEngine
4. **History saving** for imported files
5. **Progress indication** for large files

## Questions or Issues?

If you encounter any problems:

1. **Check dependencies:**
   ```bash
   pip list | grep tkinterdnd2
   ```

2. **Check Python version:**
   ```bash
   python --version
   ```
   Required: Python 3.8+

3. **Check console output:**
   - Run from terminal to see error messages
   - Look for import errors or exceptions

4. **Review documentation:**
   - DRAG_DROP_IMPLEMENTATION.md - Full implementation details
   - DRAG_DROP_FLOW.md - Visual flow diagrams

## Summary

The drag-and-drop feature is now ready for testing! The UI implementation is complete with:
- Beautiful purple overlay showing when files are dragged
- Clear visual feedback and status messages
- File format validation
- Error handling

The placeholder transcription function is ready to be replaced with actual transcription logic in the next development phase.

Happy testing!
