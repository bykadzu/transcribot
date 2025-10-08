# PDF Export Guide

## Overview
WisperFlow Local now supports exporting your transcriptions as professionally formatted PDF documents. PDF (Portable Document Format) is a universal file format that preserves your transcription's formatting and can be opened on any device.

## Why Use PDF Export?

### Benefits
- **Universal Compatibility**: Opens on any device without special software
- **Professional Appearance**: Clean, formatted documents suitable for sharing
- **Print-Ready**: Formatted for standard letter-size (8.5" x 11") printing
- **Preserves Formatting**: Layout and styling remain consistent across all platforms
- **Archival Quality**: Perfect for long-term storage and documentation
- **Metadata Included**: Automatically includes date, time, and language information

### Best Use Cases
- Sharing transcriptions with colleagues or clients
- Creating formal documentation
- Archiving important conversations or meetings
- Printing physical copies
- Submitting transcriptions as part of reports or projects
- Legal or compliance documentation

## How to Export as PDF

### Step-by-Step Instructions

#### 1. Configure Export Settings
1. Click the **⚙️ Settings** button in the sidebar
2. Scroll to the **Export Settings** section
3. In the **Default Export Format** dropdown, select **"PDF (.pdf)"**
4. (Optional) Toggle **"Include timestamps in exports"** to add/remove metadata

#### 2. Create or Load a Transcription
You can export transcriptions from:
- **New recordings**: Click the microphone button to record
- **Imported audio files**: Drag and drop audio files or use "Import Audio" button
- **History**: View previous transcriptions from the History panel

#### 3. Export the Transcription
1. Ensure you have a transcription displayed in the text area
2. Click the **💾 Export** button
3. The PDF will be automatically saved to the `exports/` folder
4. A success message will show the file location

### File Location
- **Default folder**: `exports/` (in your WisperFlow Local directory)
- **Filename format**: `transcription_YYYYMMDD_HHMMSS.pdf`
- **Example**: `transcription_20241207_143022.pdf`

## PDF Document Structure

### What's Included in Your PDF

#### 1. Title Section
- Large, centered "Transcription" heading
- Professional formatting with bold text

#### 2. Metadata Section (Optional)
When "Include timestamps in exports" is enabled, the PDF includes:
- **Date**: Full date and time of export (YYYY-MM-DD HH:MM:SS)
- **Language**: The language used for transcription
- Formatted in bold for easy reference

#### 3. Transcription Content
- Your complete transcription text
- Proper paragraph spacing
- Easy-to-read 12-point font
- Automatic text wrapping
- Professional line spacing for readability

### Document Specifications
- **Page Size**: Letter (8.5" × 11")
- **Margins**: 1 inch on all sides
- **Title Font**: 24pt Helvetica Bold
- **Body Font**: 12pt Helvetica
- **Metadata Font**: 11pt Helvetica Bold
- **Line Spacing**: 16pt leading for comfortable reading

## Tips and Best Practices

### For Best Results
1. **Review Before Exporting**: Check your transcription for accuracy
2. **Use Descriptive Filenames**: Rename files after export for easy identification
3. **Enable Timestamps**: Include metadata for better documentation
4. **Organize Exports**: Create subfolders in the exports directory for different projects
5. **Test Print Settings**: If printing, check your printer's PDF settings first

### Handling Long Transcriptions
- PDFs automatically handle pagination
- Long transcriptions will span multiple pages
- Page breaks occur naturally between paragraphs
- No content is cut off or lost

### Special Characters
The PDF export properly handles:
- Punctuation marks
- Quotation marks
- Ampersands (&)
- Mathematical symbols
- International characters (depending on language)

## Comparing Export Formats

| Feature | PDF | DOCX | TXT | MD | JSON |
|---------|-----|------|-----|----|----|
| Professional formatting | ✅ | ✅ | ❌ | ⚠️ | ❌ |
| Universal compatibility | ✅ | ⚠️ | ✅ | ⚠️ | ⚠️ |
| Editable after export | ❌ | ✅ | ✅ | ✅ | ⚠️ |
| Preserves layout | ✅ | ✅ | ❌ | ⚠️ | ❌ |
| Print-ready | ✅ | ✅ | ⚠️ | ❌ | ❌ |
| Includes metadata | ✅ | ✅ | ⚠️ | ⚠️ | ✅ |
| File size | Medium | Medium | Small | Small | Small |

### When to Use Each Format
- **PDF**: Sharing, printing, archiving, formal documentation
- **DOCX**: When recipients need to edit the transcription
- **TXT**: Simple text storage, maximum compatibility
- **MD**: For use with markdown editors or documentation systems
- **JSON**: For programmatic processing or data analysis

## Troubleshooting

### Common Issues and Solutions

#### "Export failed" Error
**Possible causes:**
- Insufficient disk space
- Write permissions issue in exports folder
- ReportLab library not installed

**Solutions:**
1. Check available disk space
2. Ensure the exports folder exists and is writable
3. Reinstall dependencies: `pip install -r requirements.txt`

#### PDF Won't Open
**Possible causes:**
- Corrupted file
- Incompatible PDF reader

**Solutions:**
1. Try a different PDF reader (Adobe Acrobat, browser, etc.)
2. Re-export the transcription
3. Check the file size (should be > 0 bytes)

#### Missing Metadata
**Cause:** "Include timestamps in exports" is disabled

**Solution:**
1. Go to Settings
2. Enable "Include timestamps in exports"
3. Re-export the transcription

#### Text Appears Cut Off
**Cause:** Very long words or URLs without spaces

**Solution:**
- This is rare; PDF automatically wraps text
- If it occurs, try adding spaces or line breaks in the transcription before exporting

## Advanced Usage

### Batch Exporting
When processing multiple audio files:
1. Import multiple files using drag-and-drop or file browser
2. WisperFlow processes them sequentially
3. Each transcription is automatically saved to history
4. Export individual transcriptions from the History panel

### Organizing Your PDFs
Create a folder structure in the exports directory:
```
exports/
├── meetings/
├── interviews/
├── lectures/
└── personal/
```

Then move exported PDFs to appropriate folders for better organization.

### Printing PDFs
For best print results:
1. Open the PDF in your preferred PDF reader
2. Select File → Print
3. Choose "Fit to page" or "Actual size"
4. Use portrait orientation
5. Ensure margins are set to at least 0.5 inches

## Privacy and Security

### Local Processing
- All PDF generation happens locally on your computer
- No data is sent to external servers
- Your transcriptions remain private

### File Security
- PDFs are saved to your local exports folder
- You control who has access to the files
- Consider encrypting sensitive PDFs using third-party tools if needed

## Frequently Asked Questions

### Can I edit the PDF after exporting?
No, PDFs are not directly editable. If you need to make changes:
1. Edit the transcription in WisperFlow
2. Re-export as PDF, or
3. Export as DOCX format for editing in Word

### Can I change the page size?
Currently, PDFs use letter size (8.5" × 11"). Future updates may include A4 and other page sizes.

### Can I add a logo or header?
Not in the current version. This feature may be added in future updates.

### How large are PDF files?
Typical sizes:
- Short transcription (< 500 words): 2-5 KB
- Medium transcription (500-2000 words): 5-15 KB
- Long transcription (> 2000 words): 15-50 KB

### Can I password-protect PDFs?
WisperFlow doesn't include PDF encryption. Use third-party tools like Adobe Acrobat or online PDF tools to add password protection if needed.

## Getting Help

### If You Need Assistance
1. Check this guide for common solutions
2. Review the main USAGE_GUIDE.md for general help
3. Verify ReportLab is installed: `pip list | grep reportlab`
4. Check the exports folder permissions
5. Try exporting a simple test transcription

### Testing PDF Export
Run the test script to verify PDF export is working:
```bash
python test_task_14.2.py
```

This will create a test PDF and verify all functionality.

## Summary

PDF export provides a professional, universal format for sharing and archiving your transcriptions. With automatic formatting, metadata inclusion, and print-ready layout, it's ideal for formal documentation and long-term storage.

**Quick Start:**
1. Settings → Select "PDF (.pdf)" as export format
2. Record or import audio
3. Click Export
4. Find your PDF in the exports folder

Enjoy creating professional transcription documents with WisperFlow Local!
