# WisperFlow Local - Audio File Import Guide

## Overview

WisperFlow Local now supports **two convenient methods** for importing audio files for transcription:

1. **Drag-and-Drop** (Task 12.1) - Drag files directly onto the window
2. **File Browser** (Task 12.2) - Click a button to browse and select files

Both methods provide the same high-quality transcription results using OpenAI Whisper.

---

## Method 1: Drag-and-Drop Import

### How to Use

1. **Open WisperFlow Local**
   ```bash
   python src/main.py
   ```

2. **Navigate to the Record panel** (default view)

3. **Drag an audio file** from your file explorer onto the WisperFlow window

4. **See the purple overlay** appear with "Drop Audio Files Here"

5. **Drop the file** to release it

6. **Review file information** in the confirmation dialog:
   - Filename
   - Format (WAV, MP3, etc.)
   - File size
   - Duration (for WAV files)
   - Warning for large files (>100MB)

7. **Click "Transcribe"** to start processing

8. **Wait for transcription** to complete

9. **Use the result:**
   - Copy to clipboard
   - Export to file (TXT, MD, JSON)
   - Clear and import another file

### Visual Feedback

When dragging files over the window, you'll see:
- **Purple overlay** with file icon (📁)
- **"Drop Audio Files Here"** message
- **List of supported formats**
- Smooth animations

### Advantages

- ✅ Quick and intuitive
- ✅ No need to navigate through folders
- ✅ Visual feedback during drag
- ✅ Works with files from any location

---

## Method 2: File Browser Import

### How to Use

1. **Open WisperFlow Local**
   ```bash
   python src/main.py
   ```

2. **Navigate to the Record panel** (default view)

3. **Click the "📁 Import Audio" button** (right side of action buttons)

4. **Browse and select** an audio file in the native file dialog

5. **Use the file type filter** to narrow down options:
   - Audio Files (all supported formats)
   - WAV Files
   - MP3 Files
   - M4A Files
   - FLAC Files
   - OGG Files
   - WMA Files
   - AAC Files
   - All Files

6. **Click "Open"** to proceed

7. **Review file information** in the confirmation dialog

8. **Click "Transcribe"** to start processing

9. **Wait for transcription** to complete

10. **Use the result** (same as drag-and-drop)

### Visual Feedback

- **Native OS file dialog** (familiar interface)
- **File type filters** for easy selection
- **Preview pane** (OS-dependent)
- **Recent locations** (OS-dependent)

### Advantages

- ✅ Familiar file selection interface
- ✅ Easy to navigate folder structure
- ✅ File type filters for quick finding
- ✅ Works well with keyboard navigation
- ✅ Access to recent files/favorites

---

## Supported Audio Formats

Both import methods support the same audio formats:

| Format | Extension | Description |
|--------|-----------|-------------|
| WAV | `.wav` | Waveform Audio File (uncompressed) |
| MP3 | `.mp3` | MPEG Audio Layer 3 (compressed) |
| M4A | `.m4a` | MPEG-4 Audio (compressed) |
| FLAC | `.flac` | Free Lossless Audio Codec |
| OGG | `.ogg` | Ogg Vorbis (compressed) |
| WMA | `.wma` | Windows Media Audio |
| AAC | `.aac` | Advanced Audio Coding |

**Note:** File extensions are case-insensitive (`.WAV`, `.Mp3`, `.FLAC` all work)

---

## Comparison: Which Method to Use?

### Use Drag-and-Drop When:
- ✅ You already have the file explorer open
- ✅ You want a quick, visual workflow
- ✅ You're importing files from desktop or recent folders
- ✅ You prefer minimal clicks

### Use File Browser When:
- ✅ You need to navigate through multiple folders
- ✅ You want to use file type filters
- ✅ You prefer the traditional file selection interface
- ✅ You want to use keyboard navigation
- ✅ You need to access network drives or special locations

### Both Methods Provide:
- ✅ Same file validation
- ✅ Same confirmation dialog
- ✅ Same transcription quality
- ✅ Same error handling
- ✅ Same integration with settings
- ✅ Same history management

---

## Confirmation Dialog

After selecting a file (either method), you'll see a confirmation dialog with:

### File Information
- **📄 Filename:** The name of your audio file
- **📊 Format:** Audio format (WAV, MP3, etc.)
- **💾 File Size:** Human-readable size (KB, MB, GB)
- **⏱️ Duration:** Length of audio (MM:SS format for WAV files)

### Warnings (if applicable)
- **⚠ Large File Warning:** For files over 100MB
  - "Large file - transcription may take several minutes"

### Actions
- **Transcribe Button:** Start transcription (purple)
- **Cancel Button:** Return to ready state (gray)

---

## Transcription Process

Once you click "Transcribe":

1. **UI Updates:**
   - Status changes to "● Processing File" (yellow)
   - Transcription area shows "Transcribing audio file..."
   - Action buttons disabled during processing

2. **Background Processing:**
   - Whisper model loads (if not already loaded)
   - Audio file is processed
   - Voice Activity Detection applied (if enabled)
   - Language detection or translation (based on settings)

3. **Results Display:**
   - Transcribed text appears in the transcription area
   - Word count updates
   - Status changes to "● Ready to Record" (green)
   - Action buttons enabled (Copy, Export, Clear)

4. **Auto-Save (if enabled):**
   - Transcription saved to history
   - Includes timestamp, language, and metadata

---

## Settings Integration

Both import methods respect your settings:

### Language Settings
- **Auto-detect:** Automatically detect the audio language
- **Specific Language:** Transcribe in selected language
  - English, Spanish, French, German, Italian, Portuguese, Chinese, Japanese

### Model Settings
- **Tiny:** Fastest, least accurate
- **Base:** Fast, good accuracy
- **Small:** Balanced speed and accuracy
- **Medium:** Slower, better accuracy
- **Large:** Slowest, best accuracy

### VAD (Voice Activity Detection)
- **Enabled:** Only transcribe speech segments
- **Disabled:** Transcribe entire audio file

### Auto-Save
- **Enabled:** Automatically save to history
- **Disabled:** Manual save only

---

## Error Handling

### Common Errors and Solutions

#### "Unsupported format: .xyz"
- **Cause:** File format not supported
- **Solution:** Convert file to WAV, MP3, M4A, FLAC, OGG, WMA, or AAC

#### "Cannot import files while recording"
- **Cause:** Tried to import while recording is active
- **Solution:** Stop recording first, then import

#### "No speech detected in the audio file"
- **Cause:** Audio file contains no speech or very quiet audio
- **Solution:** 
  - Check audio file plays correctly
  - Disable VAD in settings
  - Increase microphone gain when recording

#### "Transcription failed"
- **Cause:** Various reasons (corrupted file, unsupported codec, etc.)
- **Solution:**
  - Try converting file to WAV format
  - Check file isn't corrupted
  - Try a different audio file

#### File dialog doesn't open
- **Cause:** Application focus issue
- **Solution:** Click on WisperFlow window first, then click Import button

---

## Tips and Best Practices

### For Best Results

1. **Audio Quality:**
   - Use clear, high-quality audio recordings
   - Minimize background noise
   - Ensure adequate volume levels

2. **File Size:**
   - Files under 100MB process faster
   - Consider splitting very long recordings
   - Use compressed formats (MP3, M4A) for large files

3. **Language Selection:**
   - Use "Auto-detect" for unknown languages
   - Select specific language for better accuracy
   - Match language setting to audio content

4. **Model Selection:**
   - Start with "Base" or "Small" for testing
   - Use "Medium" or "Large" for important transcriptions
   - Consider processing time vs. accuracy trade-off

5. **VAD Usage:**
   - Enable VAD for recordings with pauses
   - Disable VAD for continuous speech or music
   - Test both settings if unsure

### Workflow Optimization

1. **Batch Processing:**
   - Import and transcribe multiple files sequentially
   - Use consistent settings for similar files
   - Export all results at once

2. **File Organization:**
   - Keep audio files in organized folders
   - Use descriptive filenames
   - Create shortcuts to frequently used folders

3. **Settings Profiles:**
   - Configure settings before importing
   - Use same settings for similar content
   - Adjust settings based on results

---

## Keyboard Shortcuts

### Current Shortcuts
- **Ctrl+Space:** Hold to record (release to stop)
- **Tab:** Navigate between UI elements
- **Enter/Space:** Activate focused button

### Future Enhancements
- **Ctrl+O:** Open file browser (planned)
- **Ctrl+C:** Copy transcription (when focused)
- **Ctrl+E:** Export transcription (planned)

---

## Troubleshooting

### Import Button Not Visible
- **Check:** You're on the Record panel
- **Solution:** Click "Record" in the sidebar

### File Dialog Opens Behind Window
- **Cause:** Window focus issue
- **Solution:** Alt+Tab to bring dialog to front

### Transcription Takes Too Long
- **Cause:** Large file or slow model
- **Solution:**
  - Use smaller model (Tiny, Base, Small)
  - Split large files into smaller segments
  - Check system resources (CPU/RAM)

### Results Not Accurate
- **Cause:** Wrong language, poor audio, or small model
- **Solution:**
  - Select correct language (not auto-detect)
  - Use larger model (Medium, Large)
  - Improve audio quality
  - Enable/disable VAD

---

## Examples

### Example 1: Quick Voice Memo
1. Record a voice memo on your phone
2. Transfer to computer
3. Drag the file onto WisperFlow
4. Click "Transcribe"
5. Copy the text to your notes app

### Example 2: Meeting Recording
1. Record a meeting (WAV or MP3)
2. Click "📁 Import Audio" in WisperFlow
3. Browse to the meeting recording
4. Select appropriate language
5. Transcribe with "Medium" model
6. Export as Markdown with timestamps

### Example 3: Podcast Transcription
1. Download podcast episode (MP3)
2. Drag onto WisperFlow window
3. Use "Large" model for best accuracy
4. Enable VAD to skip music/ads
5. Export as JSON for further processing

### Example 4: Language Learning
1. Record yourself speaking in target language
2. Import via file browser
3. Select target language (not auto-detect)
4. Transcribe to check pronunciation
5. Compare with native speaker recordings

---

## Technical Details

### File Processing Pipeline

```
User Action (Drag-Drop or File Browser)
    ↓
File Validation (format, existence)
    ↓
File Metadata Extraction (size, duration, format)
    ↓
Confirmation Dialog (user review)
    ↓
User Confirms (clicks "Transcribe")
    ↓
UI Update (status, disable buttons)
    ↓
Background Thread (transcription)
    ↓
Whisper Processing (model inference)
    ↓
VAD Processing (if enabled)
    ↓
Result Display (transcription text)
    ↓
UI Update (enable buttons, word count)
    ↓
Auto-Save (if enabled)
    ↓
Ready for Next Action
```

### Code Architecture

Both import methods use the same processing pipeline:

- **`open_file_browser()`** - File browser method (Task 12.2)
- **`on_file_drop()`** - Drag-and-drop method (Task 12.1)
- **`process_dropped_audio_file()`** - Shared processing logic
- **`get_audio_file_info()`** - Shared metadata extraction
- **`show_import_confirmation_dialog()`** - Shared confirmation UI
- **`transcribe_imported_file()`** - Shared transcription logic

This architecture ensures:
- ✅ No code duplication
- ✅ Consistent behavior
- ✅ Easy maintenance
- ✅ Single source of truth

---

## Performance

### Expected Processing Times

| File Size | Model | Approximate Time |
|-----------|-------|------------------|
| 1 minute | Tiny | 5-10 seconds |
| 1 minute | Base | 10-20 seconds |
| 1 minute | Small | 20-40 seconds |
| 1 minute | Medium | 40-80 seconds |
| 1 minute | Large | 80-160 seconds |

**Note:** Times vary based on:
- CPU speed
- Available RAM
- Audio complexity
- VAD settings
- Background processes

### Optimization Tips

1. **Use GPU Acceleration** (if available)
   - Significantly faster processing
   - Requires CUDA-compatible GPU
   - Future enhancement

2. **Close Other Applications**
   - Free up CPU and RAM
   - Reduce background noise
   - Improve processing speed

3. **Choose Appropriate Model**
   - Don't always use "Large"
   - Test with smaller models first
   - Balance speed vs. accuracy

---

## FAQ

### Q: Can I import multiple files at once?
**A:** Not yet. This is planned for Task 12.3 (Batch Processing). Currently, import one file at a time.

### Q: What's the maximum file size?
**A:** No hard limit, but files over 100MB will show a warning. Very large files may take a long time to process.

### Q: Can I import video files?
**A:** Not directly. Extract the audio track first using tools like FFmpeg, then import the audio file.

### Q: Does it work with phone recordings?
**A:** Yes! Most phone recordings are in M4A or MP3 format, which are fully supported.

### Q: Can I import from cloud storage?
**A:** Yes, if the cloud storage is mounted as a local drive. Otherwise, download the file first.

### Q: What happens to the original file?
**A:** Nothing. The original file is never modified or deleted. WisperFlow only reads the file.

### Q: Can I cancel during transcription?
**A:** Not currently. This is a future enhancement. For now, wait for transcription to complete.

### Q: Does it work offline?
**A:** Yes! All processing is done locally. No internet connection required after initial setup.

---

## Related Features

### Already Implemented
- ✅ **Real-time Transcription** (Task 11.1) - See transcription as you speak
- ✅ **Voice Activity Detection** (Task 11.2) - Automatically detect speech
- ✅ **Drag-and-Drop Import** (Task 12.1) - Drag files onto window
- ✅ **File Browser Import** (Task 12.2) - Browse and select files

### Coming Soon
- ⏳ **Batch Processing** (Task 12.3) - Import multiple files at once
- ⏳ **Custom Dictionary** (Task 13) - Add custom words and terminology
- ⏳ **Advanced Export** (Task 14) - DOCX, PDF, SRT, VTT formats
- ⏳ **Post-Editing** (Task 15) - Edit transcriptions in-app
- ⏳ **Search and Filter** (Task 16) - Search history by content/date

---

## Support

### Getting Help

1. **Check this guide** for common issues
2. **Review error messages** for specific problems
3. **Check settings** are configured correctly
4. **Try different audio files** to isolate issues
5. **Restart application** if experiencing glitches

### Reporting Issues

When reporting issues, include:
- WisperFlow version
- Operating system
- Audio file format and size
- Selected settings (language, model, VAD)
- Error message (if any)
- Steps to reproduce

---

## Conclusion

WisperFlow Local's dual import system provides flexibility and convenience:

- **Drag-and-Drop:** Quick and visual
- **File Browser:** Traditional and familiar

Both methods deliver the same high-quality transcription results using OpenAI Whisper, with full privacy protection through local processing.

Choose the method that fits your workflow, and enjoy effortless audio transcription!

---

**Last Updated:** 2025-10-07
**Version:** 1.0
**Tasks Completed:** 12.1, 12.2
