# DOCX Export Feature - User Guide

## Overview
WisperFlow now supports exporting transcriptions as Microsoft Word documents (.docx) with professional formatting and metadata.

## How to Use

### Setting Up DOCX Export

1. **Open WisperFlow**
2. **Navigate to Settings** (click Settings in the sidebar)
3. **Under "Export Settings"**, find the "Default Format" dropdown
4. **Select "Word (.docx)"** from the dropdown menu

Your export format is now set to DOCX for all future exports!

### Exporting a Transcription

1. **Record or Import Audio**
   - Use the Record panel to record audio, or
   - Import an audio file using drag-and-drop or the Import button

2. **Wait for Transcription**
   - WisperFlow will transcribe your audio automatically

3. **Click the "Export" Button**
   - Located in the Record panel below your transcription
   - The file will be saved to the `exports/` folder

4. **Find Your File**
   - Open the `exports/` folder in your WisperFlow directory
   - Look for: `transcription_YYYYMMDD_HHMMSS.docx`
   - Example: `transcription_20251007_143022.docx`

## Document Format

Your exported DOCX file will include:

### Document Structure
```
┌─────────────────────────────────┐
│      Transcription (Title)      │  ← Centered heading
├─────────────────────────────────┤
│ Date: 2025-10-07 14:30:22      │  ← Bold, 11pt
│ Language: English               │  ← Bold, 11pt
│ ________________________________│
│                                 │
│ [Your transcription text here]  │  ← Normal, 12pt
│                                 │
└─────────────────────────────────┘
```

### Styling Details
- **Title**: "Transcription" - Large, centered heading
- **Metadata**: Bold text showing date/time and language
- **Separator**: Horizontal line separating metadata from content
- **Content**: Your transcription in clean, readable 12pt font

## Settings

### Include Timestamps
Control whether metadata appears in your DOCX files:

- **ON** (default): Shows date, time, and language
- **OFF**: Shows only the title and transcription content

**To toggle**:
1. Go to Settings panel
2. Find "Include timestamps" switch
3. Toggle on/off as desired

## Opening DOCX Files

Your exported documents can be opened with:
- ✅ Microsoft Word (2007 or later)
- ✅ Google Docs
- ✅ LibreOffice Writer
- ✅ Apple Pages
- ✅ Any Office-compatible application

## File Locations

### Default Export Location
```
whispering/
└── exports/
    ├── transcription_20251007_143022.docx
    ├── transcription_20251007_143045.docx
    └── ...
```

### Full Path Example
```
C:\Users\YourName\Desktop\whispering\exports\transcription_20251007_143022.docx
```

## Tips & Best Practices

### 1. Organizing Exports
Consider creating subfolders in the `exports/` directory:
```
exports/
├── meetings/
├── lectures/
├── interviews/
└── notes/
```

Then move exported files to the appropriate folder.

### 2. Editing After Export
Once exported, you can:
- Edit text in Word
- Add formatting (bold, italic, colors)
- Insert images or tables
- Add comments
- Change fonts and styles
- Save as PDF from Word

### 3. Quick Export Workflow
For fastest export:
1. Set DOCX as default format (one time)
2. Record → Export (two clicks)
3. File is ready in `exports/` folder

## Example Use Cases

### Meeting Minutes
- Record meeting
- Export as DOCX
- Open in Word
- Add attendee list, action items
- Share with team

### Lecture Notes
- Record lecture
- Export as DOCX
- Add your own notes
- Highlight key points
- Study from formatted document

### Interview Transcripts
- Record interview
- Export as DOCX
- Review and edit
- Add time codes or speaker labels
- Archive for research

## Troubleshooting

### "Export failed" Error
**Problem**: Export button shows error message

**Solutions**:
1. Check that `python-docx` is installed:
   ```bash
   pip install python-docx==1.1.0
   ```
2. Ensure you have a transcription to export
3. Check write permissions for the `exports/` folder

### Can't Find Exported File
**Problem**: File was exported but can't be found

**Solutions**:
1. Check the `exports/` folder in your WisperFlow directory
2. Look at the success message - it shows the full path
3. Search your computer for `transcription_*.docx`

### File Won't Open in Word
**Problem**: DOCX file won't open

**Solutions**:
1. Ensure you have Word 2007 or later
2. Try opening in Google Docs or LibreOffice
3. Check file size (should be >30KB)
4. Re-export the transcription

## Comparison: Export Formats

| Format | Best For | File Size | Editable | Formatting |
|--------|----------|-----------|----------|------------|
| Text (.txt) | Simple backup, email | Smallest | Yes | None |
| Markdown (.md) | GitHub, technical docs | Small | Yes | Basic |
| JSON (.json) | Data processing, APIs | Small | Yes | None |
| **Word (.docx)** | **Professional docs** | **Medium** | **Yes** | **Full** |

## Advanced Tips

### Custom Formatting
After export, you can:
1. Apply Word themes
2. Change color scheme
3. Add headers/footers
4. Insert page numbers
5. Create multi-column layout

### Batch Processing
To export multiple transcriptions:
1. Process each audio file
2. Export each as DOCX
3. Files are automatically timestamped (won't overwrite)

### Sharing Documents
DOCX files are perfect for:
- Email attachments
- Cloud storage (Google Drive, OneDrive)
- Collaboration (Word comments)
- Professional presentations

## Future Enhancements

Planned improvements for DOCX export:
- Custom templates
- Color themes
- Logo insertion
- Header/footer customization
- Style presets

## Support

If you encounter issues:
1. Check that `python-docx==1.1.0` is installed
2. Verify write permissions on `exports/` folder
3. Review the full documentation: `TASK_14.1_COMPLETE.md`
4. Check the test script: `test_docx_export.py`

---

**Feature Added**: Task 14.1 - DOCX Export
**Version**: WisperFlow Local
**Last Updated**: 2025-10-07
