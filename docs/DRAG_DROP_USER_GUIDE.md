# 🎙️ WisperFlow - Drag & Drop User Guide

## Quick Start: Import Audio Files in 3 Easy Steps

---

### Step 1: Drag Your Audio File

![Drag Over Window]

**What to do:**
- Open your file explorer (Windows Explorer, Finder, etc.)
- Find an audio file (WAV, MP3, M4A, FLAC, OGG, WMA, or AAC)
- Click and drag the file over the WisperFlow window

**What you'll see:**
- A **purple overlay** appears over the Record panel
- Message: "Drop Audio Files Here"
- List of supported formats shown
- Large file icon (📁) in the center

**Tip:** The overlay only appears when you're NOT currently recording.

---

### Step 2: Drop the File

![Drop File]

**What to do:**
- While the purple overlay is visible
- Release your mouse button to drop the file

**What you'll see:**
- Purple overlay disappears
- A confirmation dialog pops up with file details:
  - 📄 **Filename:** name of your file
  - 📊 **Format:** audio type (WAV, MP3, etc.)
  - 💾 **File Size:** size in MB or KB
  - ⏱️ **Duration:** length of audio (if available)

**If your file is large (>100MB):**
- ⚠ Warning message appears: "Large file - transcription may take several minutes"
- You can still proceed

---

### Step 3: Transcribe

![Transcription Dialog]

**What to do:**
- Review the file information in the dialog
- Click the **"Transcribe"** button (purple)
  - OR click **"Cancel"** if you changed your mind

**What happens next:**
1. Status changes to "● Processing File"
2. Transcription area shows: "Transcribing audio file..."
3. Background processing begins (window stays responsive)
4. Progress updates appear

**When transcription completes:**
- ✓ Transcribed text appears in the text area
- ✓ Word count shows (e.g., "150 words • 850 chars")
- ✓ Copy, Export, and Clear buttons become active
- ✓ Success message: "Transcription complete! (150 words)"
- ✓ Automatically saved to history (if auto-save is on)

---

## Supported File Formats

### ✅ Fully Supported

| Format | Extension | Description |
|--------|-----------|-------------|
| WAV | `.wav` | Uncompressed audio, best quality |
| MP3 | `.mp3` | Common compressed format |
| M4A | `.m4a` | Apple/iTunes format |
| FLAC | `.flac` | Lossless compression |
| OGG | `.ogg` | Ogg Vorbis format |
| WMA | `.wma` | Windows Media Audio |
| AAC | `.aac` | Advanced Audio Coding |

### ❌ Not Supported

- Video files (MP4, AVI, MOV, etc.)
- Document files (TXT, DOC, PDF, etc.)
- Image files (JPG, PNG, GIF, etc.)
- Other audio formats not listed above

**Note:** If you drop an unsupported file, you'll see an error message in red at the bottom of the window.

---

## What You Can Do After Transcription

Once your file is transcribed, you have several options:

### 📋 Copy
- Click the **"Copy"** button
- Transcription is copied to your clipboard
- Paste anywhere (Ctrl+V / Cmd+V)

### 💾 Export
- Click the **"Export"** button
- Saves transcription to a file in the `/exports` folder
- Format depends on your settings (TXT, MD, or JSON)
- Includes timestamp and metadata

### 🗑️ Clear
- Click the **"Clear"** button
- Removes transcription from screen
- Prepares for next file or recording

### 📜 View in History
- Go to **History** panel (sidebar)
- See all previous transcriptions (if auto-save is enabled)
- Click "View" to reload any past transcription

---

## Tips & Tricks

### 💡 Quick Tips

**Multiple Files?**
- Currently, only the first valid audio file is processed
- Other files are ignored
- Batch processing coming in future update

**During Recording?**
- You cannot drop files while actively recording
- Finish your recording first, then drop files

**Large Files?**
- Files over 100MB will show a warning
- Transcription will still work, just takes longer
- Consider using a smaller model for faster processing

**File Not Showing Duration?**
- Duration extraction only works for WAV files
- Other formats will show "Unknown"
- This doesn't affect transcription quality

---

## Troubleshooting

### Problem: Purple overlay doesn't appear

**Possible Causes:**
- You're currently recording (stop recording first)
- File is not being dragged properly
- Application window is not active

**Solution:**
- Make sure you're in the Record panel
- Stop any active recordings
- Click on the WisperFlow window to focus it
- Try dragging again

---

### Problem: "Unsupported format" error

**Cause:** File format is not supported

**Solution:**
- Check if your file is one of the supported formats
- Convert your file to WAV, MP3, or M4A
- Use an audio converter tool (Audacity, FFmpeg, online converters)

---

### Problem: Transcription fails

**Possible Causes:**
- Audio file is corrupted
- No speech in the audio
- Audio quality is too low
- Whisper model issue

**Solution:**
- Try a different audio file
- Check if the file plays in a media player
- Try recording a new sample instead
- Check Settings → Model (try different model)
- Restart the application

---

### Problem: "No speech detected"

**Cause:** Whisper couldn't detect any speech in the audio

**Solution:**
- Verify the audio file has actual speech
- Check audio volume/quality
- Try disabling VAD in Settings
- Try a different Whisper model

---

## Settings That Affect File Import

### Language
**Location:** Settings panel

- Set language for transcription
- "Auto-detect" works for most files
- Specific language improves accuracy

### Model
**Location:** Settings panel

- **base** (default): Fast, good for most files
- **small**: Better accuracy, slower
- **medium**: High accuracy, much slower
- **large**: Best accuracy, very slow (requires powerful PC)

### Auto-save Transcriptions
**Location:** Settings panel

- **ON** (default): Saves imported file transcriptions to history
- **OFF**: Transcriptions not saved automatically

### Voice Activity Detection (VAD)
**Location:** Settings panel

- **ON** (default): Segments audio by pauses
- **OFF**: Processes entire file at once
- Usually works well for imported files

---

## Keyboard Shortcuts

While drag & drop doesn't have dedicated shortcuts, these work after transcription:

- **Ctrl+C** - Copy transcription (when text is selected)
- **Ctrl+Space** - Start recording (hold to record)
- **F5** - Refresh (reload app if needed)

---

## Example Workflow: Transcribing an Interview

1. **Record your interview** with a voice recorder or phone
2. **Transfer the audio file** to your computer (e.g., `interview_2025.m4a`)
3. **Open WisperFlow** and go to Record panel
4. **Drag `interview_2025.m4a`** onto the window
5. **See confirmation dialog** with file details
6. **Click "Transcribe"** and wait
7. **Review the transcription** when complete
8. **Edit if needed** (future feature)
9. **Export as TXT or MD** for documentation
10. **Find in History** if you need it later

---

## Privacy & Security

### Your Files Stay Private

✅ **All processing is local**
- Files are processed on your computer
- No files uploaded to the internet
- No external API calls

✅ **Temporary files**
- Original files are not modified
- No copies stored (unless you export)

✅ **History storage**
- History saved locally in JSON format
- Located in your app directory
- Only you can access it

---

## Getting Help

### If drag & drop isn't working:

1. **Check dependencies**
   ```bash
   pip install tkinterdnd2==0.3.0
   ```

2. **Restart the application**
   ```bash
   python src/main.py
   ```

3. **Check console output** for error messages

4. **Try the test suite**
   ```bash
   python test_task_12.1.py
   ```

5. **Report issues** with details:
   - OS version (Windows 10, macOS, Linux)
   - Python version
   - Audio file format
   - Error message (if any)

---

## What's Next?

### Coming Soon (Task 12.2)
- **File browser import** - Click button to browse for files
- Same functionality, alternative to drag & drop

### Future (Task 12.3)
- **Batch processing** - Import multiple files at once
- Process entire folders
- Progress tracking for multiple files

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────┐
│  DRAG & DROP QUICK REFERENCE                    │
├─────────────────────────────────────────────────┤
│                                                 │
│  1. DRAG file over window                      │
│     → Purple overlay appears                    │
│                                                 │
│  2. DROP file                                   │
│     → Confirmation dialog shows                 │
│                                                 │
│  3. CLICK "Transcribe"                         │
│     → Processing begins                         │
│                                                 │
│  4. WAIT for completion                        │
│     → Transcription appears                     │
│                                                 │
│  5. USE Copy/Export/Clear buttons              │
│                                                 │
├─────────────────────────────────────────────────┤
│  Supported: WAV, MP3, M4A, FLAC, OGG, WMA, AAC │
│  Max file size: No limit (warning at 100MB)    │
│  Processing: Local (private & secure)          │
└─────────────────────────────────────────────────┘
```

---

**Enjoy transcribing! 🎉**

*WisperFlow Local - Privacy-focused transcription made easy*
