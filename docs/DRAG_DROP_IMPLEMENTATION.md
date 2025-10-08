# Drag-and-Drop Audio File Import - Implementation Guide

## Overview
This document describes the drag-and-drop functionality added to WisperFlow Local for importing audio files.

## What Was Implemented

### 1. Core Drag-and-Drop Support
- **Library**: Integrated `tkinterdnd2` library for cross-platform drag-and-drop support
- **Target Area**: Record panel accepts dropped audio files
- **Supported Formats**: WAV, MP3, M4A, FLAC, OGG, WMA, AAC

### 2. Visual Feedback System
When users drag files over the application:
- **Drag Enter**: A purple overlay appears with clear instructions
- **Overlay Contents**:
  - Large file icon (📁)
  - "Drop Audio Files Here" message
  - List of supported formats
  - Purple border matching the app's theme
- **Drag Leave**: Overlay disappears when files leave the drop zone
- **Drop**: Overlay hides and file processing begins

### 3. File Validation
The implementation includes robust file validation:
- Checks if dropped items are actual files (not folders)
- Validates file extensions against supported audio formats
- Provides feedback for unsupported file types
- Handles multiple files (currently processes the first valid file)

### 4. User Experience Features
- **Prevents recording conflicts**: Cannot drop files while recording is active
- **Clear feedback messages**: Status updates show file processing state
- **Error handling**: Graceful error messages for invalid files or processing failures
- **Subtitle hint**: Updated subtitle text to inform users about drag-and-drop capability

## Code Structure

### New Methods Added to `WisperFlowApp` class:

1. **`setup_drag_and_drop()`**
   - Registers the record panel as a drop target
   - Binds drag-and-drop events (DragEnter, DragLeave, Drop)

2. **`create_drag_overlay()`**
   - Creates the visual overlay frame
   - Styles with purple theme matching the app
   - Displays helpful information about supported formats

3. **`on_drag_enter(event)`**
   - Triggered when files are dragged over the window
   - Shows the overlay if not currently recording

4. **`on_drag_leave(event)`**
   - Triggered when files leave the drop zone
   - Hides the overlay

5. **`on_file_drop(event)`**
   - Handles the actual file drop
   - Parses file paths from event data
   - Validates audio file formats
   - Initiates file processing

6. **`parse_dropped_files(data)`**
   - Parses file paths from tkinterdnd2 event data
   - Handles platform-specific path formats
   - Manages file paths with spaces (enclosed in braces)

7. **`show_drag_overlay()` / `hide_drag_overlay()`**
   - Controls overlay visibility

8. **`process_dropped_audio_file(file_path)`**
   - Entry point for file processing
   - Updates UI to show processing status
   - Launches background thread for transcription

9. **`transcribe_imported_file(file_path)`**
   - **PLACEHOLDER**: Currently shows file was imported successfully
   - **TODO**: Next phase will implement actual transcription logic

## Visual Design

### Overlay Styling
- **Background Color**: Purple gradient (#8b5cf6, #7c3aed) matching app theme
- **Border**: 3px lighter purple (#a78bfa, #9333ea)
- **Text**: White with light purple accents
- **Icon**: 64px file folder emoji
- **Corner Radius**: 10px for modern look

### User Interface Updates
- Updated subtitle to include drag-and-drop hint
- Status label changes during file processing
- Action feedback messages for user confirmation

## Installation

### New Dependency
Add to your Python environment:
```bash
pip install tkinterdnd2==0.3.0
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

### Updated Files
1. **`src/main.py`**
   - Modified class inheritance to include `TkinterDnD.Tk`
   - Added drag-and-drop event handlers
   - Added visual overlay system
   - Added file validation logic

2. **`requirements.txt`**
   - Added `tkinterdnd2==0.3.0`

## How to Test

### Basic Drag-and-Drop Test
1. Run the application: `python src/main.py`
2. Navigate to the Record panel (should be default view)
3. Find an audio file on your system (WAV, MP3, M4A, etc.)
4. Drag the file over the application window
5. **Expected**: Purple overlay appears with "Drop Audio Files Here" message
6. Drop the file
7. **Expected**: File path and import confirmation message appears in transcription area

### Edge Cases to Test
1. **Invalid file format**: Drag a non-audio file (e.g., .txt, .jpg)
   - **Expected**: Error message showing unsupported format

2. **Multiple files**: Drag multiple audio files at once
   - **Expected**: Processes first file, shows feedback about which file is being processed

3. **Recording active**: Start recording, then try to drag a file
   - **Expected**: Overlay doesn't appear, shows error message if dropped

4. **File with spaces in name**: Drag a file with spaces in the filename
   - **Expected**: Correctly parses and processes the file

5. **Drag and leave**: Drag file over window but move away without dropping
   - **Expected**: Overlay appears then disappears, no processing occurs

## Current Limitations

### Placeholder Implementation
The `transcribe_imported_file()` method is currently a placeholder that:
- Displays the imported file path
- Shows confirmation that the file was recognized
- Does NOT actually transcribe the audio yet

### Next Phase Requirements
To complete the drag-and-drop feature, the next implementation phase should:
1. Integrate with the existing `TranscriptionEngine` class
2. Handle audio format conversion if needed (using pydub)
3. Pass the audio file to Whisper for transcription
4. Update the UI with transcription results
5. Save to history if auto-save is enabled
6. Enable copy/export buttons after successful transcription

### Current Single-File Limitation
- Only the first valid file is processed when multiple files are dropped
- Future enhancement could support batch processing

## Technical Notes

### Why tkinterdnd2?
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Native integration**: Works seamlessly with Tkinter/CustomTkinter
- **Event-driven**: Provides clean event handlers for drag operations
- **Path handling**: Built-in support for file path extraction

### Class Inheritance
The app now uses multiple inheritance:
```python
class WisperFlowApp(TkinterDnD.Tk, ctk.CTk):
```
- `TkinterDnD.Tk`: Provides drag-and-drop capabilities
- `ctk.CTk`: Provides CustomTkinter styling and widgets

Both are initialized in `__init__()` in the correct order to ensure both functionalities work.

### Thread Safety
- File processing runs in a background thread to prevent UI freezing
- UI updates are scheduled using `self.after()` to ensure thread safety
- Status messages are displayed asynchronously

## User Benefits

1. **Faster workflow**: Import existing audio files without navigating through file dialogs
2. **Clear visual feedback**: Users know exactly when and where to drop files
3. **Error prevention**: Cannot drop files during recording
4. **Format awareness**: Clear indication of supported formats
5. **Professional UX**: Smooth overlay animations and themed styling

## Future Enhancements

### Potential Improvements
1. **Batch processing**: Process multiple dropped files sequentially
2. **Progress indicator**: Show transcription progress for large files
3. **File preview**: Display audio duration and format info before transcription
4. **Drag from history**: Allow dragging entries from history panel
5. **Queue system**: Queue multiple files for processing
6. **Audio player**: Preview dropped audio before transcription

## Summary

The drag-and-drop implementation provides a modern, user-friendly way to import audio files into WisperFlow Local. The visual feedback system ensures users understand exactly what's happening at each step. While the transcription logic is currently a placeholder, the foundation is solid and ready for the full implementation in the next phase.

All file paths are validated, errors are handled gracefully, and the UI provides clear feedback throughout the process. The implementation follows best practices for Tkinter GUI development and maintains thread safety for background operations.
