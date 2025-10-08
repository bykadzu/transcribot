# ⚡ WisperFlow Local - Quick Start Guide

Get up and running with WisperFlow in 10 minutes!

---

## 🎯 What You Need

- Windows 10/11
- 5GB free space
- Internet connection (for setup)
- Microphone

---

## 📦 Installation (3 Simple Steps)

### Step 1: Install Python
1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download and run installer
3. ✅ **CHECK "Add Python to PATH"**
4. Click "Install Now"

### Step 2: Install FFmpeg
Open Command Prompt as Admin and run:
```cmd
choco install ffmpeg
```
*Don't have Chocolatey? See [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)*

### Step 3: Install WisperFlow
1. Extract WisperFlow to `C:\WisperFlow`
2. Open Command Prompt in that folder
3. Run:
```cmd
pip install -r requirements.txt
```
4. Wait 5-10 minutes

---

## 🚀 First Run

Double-click: **`launch_wisperflow.bat`**

*First time only: Whisper model downloads (~140MB, 2-5 minutes)*

---

## 🎤 Record Your First Transcription

1. Click the big **microphone button** 🎤
2. Say something (e.g., "Testing one two three")
3. Click **stop button** ⏹️
4. Wait a few seconds
5. See your transcription appear!
6. Click **"Copy"** to copy text

**Congratulations! You're transcribing! 🎉**

---

## ⚙️ Recommended First Settings

1. Click **Settings** in sidebar
2. Set your **Language**
3. Select your **Microphone** under Audio Device
4. Keep other defaults for now

---

## 📚 Learn More

- **Full Install Guide**: [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)
- **Complete Usage Guide**: [USAGE_GUIDE.md](USAGE_GUIDE.md)
- **Troubleshooting**: [README.md](README.md#troubleshooting)

---

## 🆘 Not Working?

### Python not found?
Reinstall Python with "Add to PATH" checked

### FFmpeg error?
Try: `ffmpeg -version` in Command Prompt
If error, reinstall FFmpeg

### Can't hear me?
Check Windows microphone permissions and settings

### Need more help?
See full [Installation Guide](INSTALLATION_GUIDE.md)

---

## 🎓 Quick Tips

✅ Speak clearly and naturally  
✅ Record in quiet environment  
✅ Use external mic for best results  
✅ Start with short recordings  
✅ Check History tab for past recordings  

---

**Ready to transcribe everything? Let's go! 🚀**
