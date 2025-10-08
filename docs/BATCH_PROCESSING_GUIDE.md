# Batch Processing Guide - WisperFlow Local

## Quick Start

Batch processing allows you to transcribe multiple audio files at once, saving time and effort.

---

## How to Use Batch Processing

### Method 1: File Browser (Recommended)

1. **Click the "📁 Import Audio" button** in the Record panel

2. **Select multiple files:**
   - **Windows/Linux:** Hold `Ctrl` and click each file
   - **Mac:** Hold `Cmd` and click each file
   - **Range selection:** Click first file, hold `Shift`, click last file

3. **Click "Open"**

4. **Review the batch confirmation dialog:**
   - Check the list of files
   - Verify total size
   - Note any warnings for large batches

5. **Click "Start Processing"** to begin

6. **Watch the progress:**
   - Current file being processed
   - Progress counter (e.g., "Processing file 3 of 10")
   - List of completed files

7. **Review the summary:**
   - Total files processed
   - Success/failure counts
   - Detailed results for each file

### Method 2: Drag-and-Drop

1. **Open your file explorer**

2. **Select multiple audio files:**
   - Hold `Ctrl` (Windows/Linux) or `Cmd` (Mac)
   - Click each file you want to transcribe

3. **Drag the selected files** onto the WisperFlow window

4. **Drop the files** when you see the purple overlay

5. **Follow steps 4-7 from Method 1**

---

## Supported File Formats

- WAV (.wav)
- MP3 (.mp3)
- M4A (.m4a)
- FLAC (.flac)
- OGG (.ogg)
- WMA (.wma)
- AAC (.aac)

---

## Tips for Best Results

### File Selection
- ✅ Select files of similar length for predictable processing time
- ✅ Check file formats before selecting
- ✅ Remove any non-audio files from selection

### Batch Size
- **Small batches (2-5 files):** Quick processing, easy to manage
- **Medium batches (6-10 files):** Good balance of efficiency
- **Large batches (>10 files):** You'll see a warning, but it works fine

### During Processing
- ⏳ Processing happens one file at a time
- 📊 Progress updates in real-time
- ⚠️ Don't close the application during processing
- ✅ You can see which files are complete

---

## Understanding the Batch Summary

After processing completes, you'll see a detailed summary:

```
Batch Processing Complete

Total Files: 5
Successful: 4
Failed: 1

==================================================

✓ File 1: meeting_recording.wav
   Words: 1247
   Preview: Good morning everyone, thank you for...

✓ File 2: interview_audio.mp3
   Words: 892
   Preview: Thank you for taking the time to...

✗ File 3: silent_test.wav
   Error: No speech detected

✓ File 4: lecture_part1.m4a
   Words: 2156
   Preview: Welcome to Introduction to Computer...

✓ File 5: podcast_episode.flac
   Words: 3421
   Preview: Hello and welcome back to the Tech...
```

### What Each Section Means

- **✓ (Checkmark):** File transcribed successfully
- **✗ (X mark):** File failed to transcribe
- **Words:** Number of words in the transcription
- **Preview:** First 100 characters of the transcription
- **Error:** Reason for failure (if applicable)

---

## Accessing Your Transcriptions

All successfully transcribed files are automatically saved to your History:

1. Click the **"📜 History"** button in the sidebar
2. Find your transcriptions by timestamp
3. Click any entry to view the full transcription
4. Use the search feature to find specific transcriptions

---

## Common Issues and Solutions

### Issue: "No valid audio files selected"
**Solution:** Make sure you're selecting audio files with supported formats (WAV, MP3, M4A, FLAC, OGG, WMA, AAC)

### Issue: "Cannot import files while recording"
**Solution:** Stop any active recording before importing files

### Issue: Some files show "No speech detected"
**Solution:** These files may be silent or have very low audio quality. Check the original files.

### Issue: Processing is taking a long time
**Solution:** This is normal for large files or many files. Each file takes 30-60 seconds on average. You can see progress updates.

### Issue: "Unsupported format" error
**Solution:** Convert your files to a supported format (WAV, MP3, M4A, FLAC, OGG, WMA, or AAC)

---

## Performance Tips

### For Faster Processing
- Use smaller audio files when possible
- Process files in smaller batches
- Close other resource-intensive applications
- Use WAV format for fastest processing

### For Better Accuracy
- Use high-quality audio files
- Ensure clear speech in recordings
- Enable Voice Activity Detection (VAD) in Settings
- Select the appropriate language in Settings

---

## Keyboard Shortcuts

Currently, batch processing doesn't have dedicated keyboard shortcuts, but you can:

- Press `Tab` to navigate to the Import button
- Press `Enter` or `Space` to activate the button
- Use standard file dialog shortcuts (Ctrl+A to select all, etc.)

---

## Batch Processing vs. Single File

### Use Single File Processing When:
- You have just one file to transcribe
- You want to review each transcription immediately
- You're testing settings or quality

### Use Batch Processing When:
- You have multiple files to transcribe
- You want to save time
- You're processing similar files (e.g., multiple interviews)
- You want all transcriptions saved to history automatically

---

## Advanced Features

### Auto-Save
All successful batch transcriptions are automatically saved to your History if auto-save is enabled in Settings.

### Language Detection
The language setting in Settings applies to all files in the batch. For best results, process files in the same language together.

### Voice Activity Detection (VAD)
If enabled in Settings, VAD is applied to all batch files, improving transcription quality by filtering out silence.

---

## Example Workflows

### Workflow 1: Transcribe Multiple Interviews
```
1. Record 5 interviews as separate audio files
2. Click "Import Audio" button
3. Select all 5 interview files (Ctrl+Click)
4. Review batch dialog
5. Click "Start Processing"
6. Wait for completion (~5-10 minutes)
7. Access all transcriptions in History
8. Export each as needed
```

### Workflow 2: Process Meeting Recordings
```
1. Drag 3 meeting recordings onto WisperFlow
2. Review batch confirmation
3. Start processing
4. Review summary for any issues
5. Find transcriptions in History
6. Copy or export as needed
```

---

## Troubleshooting

### Batch Processing Won't Start
- Check that you selected valid audio files
- Ensure you're not currently recording
- Try restarting the application

### Some Files Failed
- Check the error message in the summary
- Verify the file is a valid audio file
- Try transcribing the failed file individually
- Check file permissions

### Application Freezes
- This shouldn't happen, but if it does:
- Wait a few moments (large files take time)
- Check Task Manager for CPU usage
- Restart the application if necessary

---

## FAQ

**Q: How many files can I process at once?**
A: There's no hard limit, but we recommend batches of 10-20 files for best performance.

**Q: Can I cancel batch processing?**
A: Currently, you need to let the batch complete. You can close the application, but processed files will be saved.

**Q: Are batch transcriptions as accurate as single files?**
A: Yes! Batch processing uses the same transcription engine with the same quality.

**Q: Can I process files in different languages?**
A: Yes, but set the language to "Auto-detect" in Settings for best results with mixed languages.

**Q: Where are my batch transcriptions saved?**
A: All successful transcriptions are saved to History (if auto-save is enabled) and can be exported individually.

---

## Need Help?

If you encounter issues not covered in this guide:

1. Check the main USAGE_GUIDE.md for general help
2. Review the INSTALLATION_GUIDE.md for setup issues
3. Check the project README.md for additional information

---

**Happy Batch Processing! 🎙️**
