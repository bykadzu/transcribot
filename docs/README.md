# 🎙️ Whisper app Local

A privacy-focused desktop transcription application for Windows that uses OpenAI's Whisper model for **local**, **offline** audio transcription. No data is sent to external servers - everything runs on your computer.

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%2011-blue.svg)

## ✨ Features

- **🎤 Local Recording**: Record audio directly from your microphone
- **📁 Drag & Drop Import**: Import audio files by dragging them onto the window (WAV, MP3, M4A, FLAC, OGG, WMA, AAC)
- **🔒 Privacy-First**: All processing happens locally on your computer
- **🤖 AI-Powered**: Uses OpenAI's Whisper for accurate transcription
- **⚡ Real-Time Transcription**: See text appear as you speak (streaming mode)
- **🎯 Voice Activity Detection**: Automatically detects speech and segments by pauses
- **📖 Custom Dictionary**: Add technical terms and specialized vocabulary for improved accuracy
- **📜 History Management**: View and manage past transcriptions
- **📋 Quick Actions**: Copy to clipboard or export to files (.txt, .md, .json)
- **⚙️ Customizable Settings**:
  - Multiple language support
  - Audio device selection
  - Model quality selection (base, small, medium, large)
  - VAD sensitivity adjustment
  - Auto-save functionality
- **🎨 Modern UI**: Clean, intuitive interface built with CustomTkinter

## 📋 Requirements

- **Operating System**: Windows 11 (also compatible with Windows 10)
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB (8GB recommended for larger models)
- **Storage**: ~2-5GB for Whisper models
- **Microphone**: Any working audio input device

## 🚀 Installation

### Step 1: Install Python

1. Download Python 3.8+ from [python.org](https://www.python.org/downloads/)
2. **Important**: During installation, check "Add Python to PATH"
3. Verify installation by opening Command Prompt and running:
   ```cmd
   python --version
   ```

### Step 2: Install FFmpeg (Required for Whisper)

**Option A: Using Chocolatey (Recommended)**
1. Install Chocolatey from [chocolatey.org](https://chocolatey.org/install)
2. Open Command Prompt as Administrator and run:
   ```cmd
   choco install ffmpeg
   ```

**Option B: Manual Installation**
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to your System PATH:
   - Right-click "This PC" → Properties
   - Advanced system settings → Environment Variables
   - Under "System variables", select "Path" → Edit
   - Add new entry: `C:\ffmpeg\bin`
   - Click OK and restart Command Prompt

### Step 3: Install WisperFlow Local

1. Download/extract WisperFlow Local to a folder (e.g., `C:\WisperFlow`)

2. Open Command Prompt in the WisperFlow folder:
   ```cmd
   cd C:\WisperFlow
   ```

3. Install Python dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

   **Note**: This may take 5-10 minutes as it downloads PyTorch and Whisper models.

### Step 4: First Run

1. Navigate to the src folder:
   ```cmd
   cd src
   ```

2. Launch the application:
   ```cmd
   python main.py
   ```

3. On first run, Whisper will download the base model (~140MB). This happens once.

## 🎯 Quick Start

### Using the Launcher (Easiest Method)

Double-click `launch_wisperflow.bat` in the main folder.

### Manual Launch

```cmd
cd C:\WisperFlow\src
python main.py
```

## 📖 Usage Guide

### Recording Audio

1. Click the **microphone button** (🎤) to start recording
2. Speak clearly into your microphone
3. Click the **stop button** (⏹️) to stop recording
4. Wait for transcription to complete (processing time varies by audio length)

### Managing Transcriptions

- **Copy**: Click "📋 Copy" to copy text to clipboard
- **Export**: Click "💾 Export" to save as a file
- **Clear**: Click "🗑️ Clear" to remove current transcription

### Viewing History

1. Click **📜 History** in the sidebar
2. View all past transcriptions with timestamps
3. Click "View" to see full text
4. Click "🗑️" to delete an entry

### Using Custom Dictionary

1. Click **📖 Dictionary** in the sidebar
2. Add custom words:
   - Enter the word (e.g., "API")
   - Optionally add replacement text and phonetic hints
   - Check "Case sensitive" if needed
3. Click "➕ Add Entry"
4. Search, edit, or delete entries as needed
5. Export/import dictionaries for backup or sharing

**See [DICTIONARY_QUICKSTART.md](DICTIONARY_QUICKSTART.md) for detailed guide**

### Configuring Settings

1. Click **⚙️ Settings** in the sidebar
2. Configure:
   - **Language**: Select transcription language
   - **Model**: Choose quality (base is fast, large is most accurate)
   - **Audio Device**: Select your microphone
   - **Sample Rate**: Higher = better quality (but larger files)
   - **Export Format**: Choose default file format
   - **Auto-save**: Automatically save transcriptions to history

## 🎨 Keyboard Shortcuts

- `Ctrl+R`: Start/Stop recording
- `Ctrl+C`: Copy transcription to clipboard
- `Ctrl+E`: Export transcription
- `Ctrl+S`: Save notes (auto-save)

## ⚙️ Configuration

### Whisper Models

WisperFlow supports multiple Whisper models with different accuracy/speed tradeoffs:

| Model | Size | Speed | Accuracy | Recommended For |
|-------|------|-------|----------|-----------------|
| **base** | ~140MB | Fast | Good | Quick transcriptions, real-time use |
| **small** | ~460MB | Medium | Better | Balanced performance |
| **medium** | ~1.5GB | Slow | Great | High accuracy needs |
| **large** | ~2.9GB | Very Slow | Best | Maximum accuracy |

**Default**: `base` model (good balance for most users)

### Language Support

WisperFlow supports:
- English (US/UK)
- Spanish
- French
- German
- Italian
- Portuguese
- Chinese
- Japanese
- Auto-detect (automatically identifies language)

### Export Formats

- **Text (.txt)**: Plain text with optional timestamps
- **Markdown (.md)**: Formatted text with metadata
- **JSON (.json)**: Structured data with all information

## 🗂️ File Structure

```
wisperflow_local/
├── src/
│   ├── main.py                    # Main application
│   ├── audio_recorder.py          # Audio recording module
│   ├── transcription_engine.py    # Whisper integration
│   ├── history_manager.py         # History management
│   └── settings_manager.py        # Settings management
├── data/
│   ├── settings.json              # User settings
│   └── history.json               # Transcription history
├── exports/                       # Exported transcriptions
├── requirements.txt               # Python dependencies
├── launch_wisperflow.bat          # Windows launcher
└── README.md                      # This file
```

## 🔧 Troubleshooting

### "No module named 'customtkinter'"
**Solution**: Install dependencies again:
```cmd
pip install -r requirements.txt
```

### "FFmpeg not found"
**Solution**: 
1. Verify FFmpeg installation: `ffmpeg -version`
2. If not found, reinstall FFmpeg and add to PATH
3. Restart Command Prompt after adding to PATH

### "Cannot access microphone"
**Solution**:
1. Check Windows Privacy Settings → Microphone
2. Enable "Allow apps to access your microphone"
3. Ensure your microphone is connected and set as default device

### Transcription is very slow
**Solutions**:
1. Use a smaller model (base or small) in Settings
2. Reduce sample rate to 16000 Hz
3. Check if GPU support is available (requires CUDA-capable GPU and PyTorch with CUDA)

### "Out of memory" error
**Solutions**:
1. Use a smaller Whisper model (base or small)
2. Close other applications to free RAM
3. Record shorter audio clips

### Poor transcription quality
**Solutions**:
1. Use a larger model (medium or large) in Settings
2. Speak clearly and reduce background noise
3. Use a better quality microphone
4. Increase sample rate to 44100 Hz or 48000 Hz

### Application won't start
**Solution**:
1. Check Python version: `python --version` (must be 3.8+)
2. Reinstall dependencies: `pip install --upgrade -r requirements.txt`
3. Run from command prompt to see error messages:
   ```cmd
   cd src
   python main.py
   ```

### Whisper model won't download
**Solution**:
1. Check internet connection
2. Try downloading manually: Run Python and execute:
   ```python
   import whisper
   whisper.load_model("base")
   ```
3. If behind a firewall/proxy, configure Python proxy settings

## 🔐 Privacy & Security

- ✅ **100% Local Processing**: No data sent to external servers
- ✅ **No Internet Required**: Works completely offline (after initial model download)
- ✅ **Your Data Stays With You**: All transcriptions stored locally on your computer
- ✅ **No Telemetry**: No usage tracking or analytics
- ✅ **Open Source**: Full transparency - inspect the code yourself

## 🆘 Getting Help

### Common Issues

**Q: Can I use this without internet?**  
A: Yes! After the initial model download, WisperFlow works completely offline.

**Q: How accurate is the transcription?**  
A: Accuracy depends on the model (base ~85%, large ~95%), audio quality, and clarity of speech.

**Q: Does it work with other languages?**  
A: Yes! Whisper supports 90+ languages. Select your language in Settings.

**Q: Can I use it for real-time transcription?**  
A: Near real-time with the base model. Recording must finish before transcription begins.

**Q: Where are my transcriptions stored?**  
A: In `data/history.json` and exported files in `exports/` folder.

## 🎓 Tips for Best Results

1. **Use a good microphone**: Built-in laptop mics work, but external USB mics are better
2. **Reduce background noise**: Record in a quiet environment
3. **Speak clearly**: Enunciate words and maintain consistent volume
4. **Use proper model**: Start with base, upgrade to medium/large for better accuracy
5. **Check your recordings**: Listen to ensure good audio quality before transcribing
6. **Keep audio segments reasonable**: 1-30 minutes per recording for best performance
7. **Add custom vocabulary**: Use the Dictionary feature for technical terms and specialized vocabulary

## 📚 Additional Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide for new users
- **[USAGE_GUIDE.md](USAGE_GUIDE.md)** - Comprehensive usage instructions
- **[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)** - Detailed installation steps
- **[DICTIONARY_QUICKSTART.md](DICTIONARY_QUICKSTART.md)** - Custom dictionary quick start
- **[DICTIONARY_FEATURE_GUIDE.md](DICTIONARY_FEATURE_GUIDE.md)** - Complete dictionary documentation
- **[STREAMING_FEATURE_GUIDE.md](STREAMING_FEATURE_GUIDE.md)** - Real-time transcription guide
- **[VAD_FEATURE_GUIDE.md](VAD_FEATURE_GUIDE.md)** - Voice activity detection guide
- **[FILE_IMPORT_GUIDE.md](FILE_IMPORT_GUIDE.md)** - Audio file import documentation
- **[BATCH_PROCESSING_GUIDE.md](BATCH_PROCESSING_GUIDE.md)** - Batch processing guide

## 📝 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🙏 Acknowledgments

- **OpenAI Whisper**: For the amazing speech recognition model
- **CustomTkinter**: For the modern UI framework
- **SoundDevice**: For audio recording capabilities

## 📧 Support

For bugs, issues, or feature requests, please check the troubleshooting section first. For additional help, consult the project repository or community forums.

---

**Made with ❤️ for privacy-conscious users who want local, reliable transcription.**

Version 1.0.0 | Last Updated: October 2025
