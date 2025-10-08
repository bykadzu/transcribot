# WisperFlow Local - Distribution Package

## What is WisperFlow Local?

WisperFlow Local is a privacy-focused desktop transcription application that runs entirely on your computer. It uses OpenAI's Whisper model to convert speech to text without sending any data to the cloud.

## Features

- **Local Processing**: All transcription happens on your computer - no internet required
- **Multi-language Support**: Transcribe in 99+ languages
- **Real-time Recording**: Record and transcribe audio in real-time
- **File Import**: Import existing audio files (MP3, WAV, M4A, etc.)
- **Batch Processing**: Process multiple files at once
- **Speaker Diarization**: Identify different speakers in conversations
- **Custom Dictionary**: Add custom words and terminology
- **Multiple Export Formats**: TXT, MD, JSON, DOCX, PDF, SRT, VTT
- **History Management**: Search and filter past transcriptions
- **Theme Customization**: Dark mode, light mode, and custom themes
- **Comprehensive Help**: Built-in help system and tooltips

## System Requirements

### Minimum Requirements
- Windows 10 (64-bit) or higher
- 4GB RAM
- 3GB free disk space
- Microphone (for recording)

### Recommended Requirements
- Windows 10/11 (64-bit)
- 8GB RAM or more
- 5GB free disk space
- NVIDIA GPU with CUDA support (for faster transcription)
- Good quality microphone

## Installation

### Option 1: Using the Installer (Recommended)

1. Download `WisperFlow_Setup.exe`
2. Double-click to run the installer
3. Follow the installation wizard
4. Launch from Start Menu or Desktop shortcut

### Option 2: Portable Version

1. Download and extract `WisperFlow_Portable.zip`
2. Navigate to the extracted folder
3. Run `WisperFlow.exe`
4. No installation required - can run from USB drive

## First Run

On first launch, WisperFlow will:
1. Create necessary directories for data and exports
2. Download the default Whisper model (~150MB)
3. Initialize settings with defaults

This may take a few minutes depending on your internet connection.

## Quick Start

1. **Record Audio**
   - Click "Start Recording" button
   - Speak into your microphone
   - Click "Stop Recording" when done
   - Click "Transcribe" to convert speech to text

2. **Import Audio File**
   - Click "Import Audio" button
   - Select an audio file (MP3, WAV, M4A, etc.)
   - Click "Transcribe"

3. **View Results**
   - Transcription appears in the main text area
   - Edit text if needed
   - Export to your preferred format

## Documentation

Full documentation is available in the application:
- Press `F1` for help dialog
- Hover over buttons for tooltips
- Check the Help menu for guides

## Privacy & Security

- **No Cloud Processing**: All transcription happens locally
- **No Data Collection**: We don't collect or transmit any data
- **No Internet Required**: Works completely offline (after initial model download)
- **Your Data Stays Yours**: All files remain on your computer

## Troubleshooting

### Application Won't Start

- Make sure you have Windows 10 or higher (64-bit)
- Try running as administrator
- Check antivirus isn't blocking the application
- Ensure you have enough disk space

### Transcription is Slow

- Use a smaller Whisper model (tiny, base, small)
- Close other applications to free up RAM
- Consider using GPU acceleration if you have NVIDIA GPU
- Process shorter audio segments

### Microphone Not Working

- Check Windows sound settings
- Ensure microphone is set as default recording device
- Grant microphone permissions to the application
- Test microphone in Windows Sound Recorder

### Out of Memory Errors

- Use a smaller Whisper model
- Process shorter audio files
- Close other applications
- Increase virtual memory in Windows

## Support

For issues, questions, or feedback:
- Check the built-in help system (F1)
- Review the documentation files
- Check the logs in the application (View > Logs)

## Updates

To update WisperFlow Local:
1. Download the latest version
2. Run the new installer (it will update the existing installation)
3. Your settings and history will be preserved

## Uninstallation

### If Installed with Installer
1. Go to Windows Settings > Apps
2. Find "WisperFlow Local"
3. Click Uninstall

Or use the uninstaller from Start Menu

### If Using Portable Version
Simply delete the folder - no registry entries or system files

## License

See LICENSE file for details.

## Credits

- Built with OpenAI Whisper
- Uses PyAnnote for speaker diarization
- GUI built with CustomTkinter

---

**Version**: 1.0.0
**Build Date**: 2025

Thank you for using WisperFlow Local!
