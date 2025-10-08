# Subtitle/Caption Export Guide

## Overview

WisperFlow Local now supports exporting transcriptions as subtitle/caption files in industry-standard formats:
- **SRT (SubRip)** - Universal subtitle format supported by most video players and editors
- **VTT (WebVTT)** - Modern web-based subtitle format for HTML5 video

These formats include accurate timestamps for each segment of speech, making them perfect for:
- Adding captions to videos
- Creating subtitles for accessibility
- Synchronizing transcriptions with audio/video playback
- Professional video editing workflows

## Features

### SRT (SubRip) Format
- **File Extension**: `.srt`
- **Compatibility**: VLC, Windows Media Player, Adobe Premiere, Final Cut Pro, YouTube, and most video platforms
- **Format**: Sequential numbered entries with timestamps and text
- **Timestamp Format**: `HH:MM:SS,mmm` (comma separator for milliseconds)

### VTT (WebVTT) Format
- **File Extension**: `.vtt`
- **Compatibility**: HTML5 video players, modern web browsers, streaming platforms
- **Format**: WEBVTT header followed by timestamped text entries
- **Timestamp Format**: `HH:MM:SS.mmm` (period separator for milliseconds)
- **Advantages**: Better support for styling, positioning, and metadata

## How to Use

### Step 1: Record or Import Audio
1. Record audio using the microphone button, or
2. Import an audio file by dragging and dropping, or
3. Use the "Import Audio" button to browse for files

### Step 2: Wait for Transcription
- WisperFlow will automatically transcribe your audio
- The transcription includes timestamped segments for accurate subtitle generation

### Step 3: Configure Export Format
1. Navigate to **Settings** panel
2. Find **Export Settings** section
3. Select either:
   - **SRT Subtitle (.srt)** for universal compatibility
   - **VTT Subtitle (.vtt)** for web-based applications

### Step 4: Export
1. Return to the **Record** panel
2. Click the **💾 Export** button
3. Your subtitle file will be saved to the `exports` folder
4. The full file path will be displayed in the status message

## File Format Examples

### SRT Format Example
```
1
00:00:00,000 --> 00:00:02,500
Welcome to WisperFlow Local.

2
00:00:02,500 --> 00:00:05,800
This is an example of subtitle export.

3
00:00:05,800 --> 00:00:09,200
You can use these files with any video editor.
```

### VTT Format Example
```
WEBVTT

00:00:00.000 --> 00:00:02.500
Welcome to WisperFlow Local.

00:00:02.500 --> 00:00:05.800
This is an example of subtitle export.

00:00:05.800 --> 00:00:09.200
You can use these files with any video editor.
```

## Technical Details

### Timestamp Accuracy
- Timestamps are derived from Whisper's speech recognition segments
- Accuracy depends on the Whisper model used (larger models = better accuracy)
- Typical segment length: 2-10 seconds depending on speech patterns

### Segment Generation
- Each subtitle entry corresponds to a natural speech segment
- Whisper automatically detects pauses and sentence boundaries
- Long sentences may be split across multiple subtitle entries

### Fallback Behavior
If segment timing information is not available:
- A single subtitle entry is created spanning 0-10 seconds
- Contains the entire transcription text
- Useful for simple transcription exports without precise timing

## Use Cases

### 1. Video Captioning
**Workflow:**
1. Record or import your video's audio track
2. Transcribe with WisperFlow
3. Export as SRT or VTT
4. Import subtitle file into your video editor
5. Sync with video timeline (timestamps are already accurate)

**Compatible Video Editors:**
- Adobe Premiere Pro
- Final Cut Pro
- DaVinci Resolve
- iMovie
- Camtasia
- OBS Studio

### 2. YouTube/Vimeo Uploads
**Workflow:**
1. Transcribe your video audio
2. Export as SRT
3. Upload to YouTube/Vimeo along with your video
4. Platform automatically syncs captions

**Benefits:**
- Improved accessibility
- Better SEO (search engines index captions)
- Wider audience reach (non-native speakers)

### 3. Accessibility Compliance
**Workflow:**
1. Transcribe educational or corporate content
2. Export as VTT for web videos
3. Add to HTML5 video player using `<track>` element
4. Meets WCAG 2.1 accessibility standards

**Example HTML:**
```html
<video controls>
  <source src="video.mp4" type="video/mp4">
  <track src="subtitles.vtt" kind="subtitles" srclang="en" label="English">
</video>
```

### 4. Podcast Transcription
**Workflow:**
1. Import podcast audio file
2. Transcribe with speaker detection (if using VAD)
3. Export as SRT for archival
4. Use timestamps to create chapter markers

### 5. Meeting Minutes with Timestamps
**Workflow:**
1. Record meeting audio
2. Transcribe with WisperFlow
3. Export as VTT
4. Use timestamps to reference specific discussion points
5. Share with team for review

## Best Practices

### For Best Results
1. **Use Higher Quality Models**: Select "medium" or "large" Whisper models for more accurate segment timing
2. **Enable VAD**: Voice Activity Detection improves segment boundaries
3. **Clear Audio**: Better audio quality = more accurate timestamps
4. **Appropriate Language**: Select the correct language in settings for optimal results

### Editing Subtitles
While WisperFlow generates accurate subtitles, you may want to:
- Adjust timing for better readability
- Split long segments for easier reading
- Fix any transcription errors
- Add speaker labels manually

**Recommended Subtitle Editors:**
- Subtitle Edit (Free, Windows)
- Aegisub (Free, Cross-platform)
- Subtitle Workshop (Free, Windows)
- Adobe Premiere Pro (Professional)

### File Management
- Subtitle files are saved to the `exports` folder
- Filenames include timestamps: `transcription_YYYYMMDD_HHMMSS.srt`
- Keep subtitle files with their corresponding video files
- Use descriptive names when organizing projects

## Troubleshooting

### No Timestamps in Export
**Problem**: Subtitle file has only one entry with generic timing

**Solution**: 
- Ensure you're using a recent transcription (not loaded from history)
- Segment data is only available for newly transcribed audio
- Re-transcribe the audio file to generate fresh segments

### Timestamps Don't Match Video
**Problem**: Subtitles appear at wrong times in video

**Possible Causes:**
1. Audio file doesn't match video (different edit/version)
2. Video has intro/outro not present in audio
3. Audio was trimmed before transcription

**Solutions:**
- Transcribe the exact audio track from your video
- Use video editing software to adjust subtitle timing offset
- Re-export audio from video and transcribe again

### Subtitles Too Long/Short
**Problem**: Text appears too briefly or stays too long

**Solution**:
- This is controlled by Whisper's automatic segmentation
- Use a subtitle editor to adjust timing manually
- Consider using a different Whisper model (larger models may segment differently)

### Special Characters Not Displaying
**Problem**: Accents, emojis, or special characters appear as boxes

**Solution**:
- Ensure your video player supports UTF-8 encoding
- Both SRT and VTT files are saved with UTF-8 encoding
- Try a different video player (VLC has excellent UTF-8 support)

### File Won't Import to Video Editor
**Problem**: Video editor rejects subtitle file

**Solution**:
- Verify file extension (.srt or .vtt)
- Check if editor supports the format (some only support SRT)
- Try converting between formats using a subtitle editor
- Ensure file isn't corrupted (open in text editor to verify)

## Format Comparison

| Feature | SRT | VTT |
|---------|-----|-----|
| **Compatibility** | Universal | Modern/Web |
| **File Size** | Smaller | Slightly larger |
| **Styling Support** | Limited | Extensive |
| **Positioning** | Basic | Advanced |
| **Metadata** | None | Supported |
| **Web Browsers** | Limited | Native |
| **Video Editors** | All | Most modern |
| **Streaming Platforms** | All | Most |
| **Recommended For** | General use, maximum compatibility | Web videos, modern platforms |

## Advanced Features

### Customizing Subtitle Appearance
While WisperFlow generates the subtitle content and timing, appearance is controlled by your video player or editor:

**VLC Player:**
- Tools → Preferences → Subtitles/OSD
- Adjust font, size, color, position

**YouTube:**
- Automatically styles subtitles
- Viewers can customize appearance in player settings

**HTML5 Video:**
- Use CSS to style VTT subtitles
- Control position, color, background, font

### Batch Processing
To create subtitles for multiple videos:
1. Use the batch import feature (drag multiple audio files)
2. WisperFlow processes each file sequentially
3. Each transcription is saved to history
4. Export each one individually as SRT/VTT

### Integration with Other Tools
Subtitle files can be used with:
- **Translation Services**: Translate subtitles to other languages
- **Text-to-Speech**: Generate audio from subtitles
- **Search Tools**: Index video content by subtitle text
- **Analytics**: Analyze speech patterns and timing

## Keyboard Shortcuts

While working with subtitle exports:
- **Ctrl+C**: Copy transcription text
- **Ctrl+Space**: Quick record (hold to record)
- **Export Button**: Click to save in selected format

## File Locations

### Default Export Directory
```
WisperFlow Local/
└── exports/
    ├── transcription_20240101_120000.srt
    ├── transcription_20240101_120000.vtt
    └── ...
```

### Accessing Exported Files
1. Export creates files in the `exports` folder
2. Full path is displayed after successful export
3. Click the path to open in file explorer (if supported)
4. Files are named with timestamp for easy organization

## Frequently Asked Questions

### Q: Can I edit the subtitle files after export?
**A:** Yes! Both SRT and VTT are plain text formats. You can edit them with any text editor or specialized subtitle editing software.

### Q: Which format should I choose?
**A:** Use SRT for maximum compatibility with video editors and players. Use VTT for web-based videos and modern streaming platforms.

### Q: Do subtitles work with all languages?
**A:** Yes! WisperFlow supports multiple languages, and subtitle files use UTF-8 encoding to support all characters.

### Q: Can I use these subtitles commercially?
**A:** Yes! The subtitle files you create are yours to use however you like. WisperFlow processes everything locally.

### Q: How accurate are the timestamps?
**A:** Timestamp accuracy depends on the Whisper model used. Larger models (medium, large) provide more accurate timing. Typical accuracy is within 0.1-0.5 seconds.

### Q: Can I merge multiple subtitle files?
**A:** Yes, using subtitle editing software. You can also transcribe longer audio files as a single session for continuous subtitles.

### Q: Do subtitles include speaker identification?
**A:** Currently, subtitles show the transcribed text without speaker labels. Speaker diarization is a planned future feature.

## Support and Resources

### Getting Help
- Check the main README.md for general WisperFlow documentation
- Review USAGE_GUIDE.md for basic application usage
- See TROUBLESHOOTING.md for common issues

### External Resources
- **SRT Format Specification**: https://en.wikipedia.org/wiki/SubRip
- **WebVTT Specification**: https://www.w3.org/TR/webvtt1/
- **Subtitle Edit Tool**: https://www.nikse.dk/subtitleedit
- **Aegisub Editor**: http://www.aegisub.org/

### Reporting Issues
If you encounter problems with subtitle export:
1. Check the console output for error messages
2. Verify the transcription completed successfully
3. Try exporting in a different format
4. Check that the exports directory is writable

## Version History

### Version 1.0.0 (Task 14.3)
- ✨ Added SRT subtitle export
- ✨ Added VTT subtitle export
- ✨ Automatic timestamp generation from Whisper segments
- ✨ Fallback mode for transcriptions without segments
- ✨ UTF-8 encoding support for all languages
- ✨ Integration with existing export system

## Future Enhancements

Planned improvements for subtitle export:
- Speaker labels in subtitles (requires diarization)
- Customizable subtitle length/duration
- Automatic subtitle splitting for readability
- Preview subtitle timing before export
- Direct video player integration
- Subtitle translation support

---

**Note**: Subtitle export is part of WisperFlow Local's commitment to providing professional-grade transcription tools while maintaining complete privacy through local processing.
