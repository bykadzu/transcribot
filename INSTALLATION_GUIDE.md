# 📦 WisperFlow Local - Complete Installation Guide for Windows

This guide will walk you through installing WisperFlow Local on Windows 11/10 step by step.

## 📌 Prerequisites Checklist

Before starting, ensure you have:
- [ ] Windows 10 or Windows 11
- [ ] Administrator access to your computer
- [ ] Active internet connection (for initial setup)
- [ ] At least 5GB free disk space
- [ ] A working microphone

---

## 🔧 Step-by-Step Installation

### Part 1: Install Python

#### 1.1 Download Python

1. Visit [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Click the yellow **"Download Python 3.x.x"** button (get the latest version)
3. Save the installer to your Downloads folder

#### 1.2 Install Python

1. **Double-click** the downloaded installer
2. **IMPORTANT**: ✅ Check **"Add Python to PATH"** at the bottom
3. Click **"Install Now"**
4. Wait for installation to complete (2-3 minutes)
5. Click **"Close"** when finished

#### 1.3 Verify Python Installation

1. Press `Win + R` keys
2. Type `cmd` and press Enter
3. In the Command Prompt window, type:
   ```cmd
   python --version
   ```
4. You should see something like: `Python 3.11.x`
5. Also verify pip:
   ```cmd
   pip --version
   ```

✅ If both commands work, Python is installed correctly!

---

### Part 2: Install FFmpeg

FFmpeg is required by Whisper for audio processing.

#### Option A: Install Using Chocolatey (Easiest)

**2.1 Install Chocolatey**

1. Press `Win + X` and select **"Windows PowerShell (Admin)"**
2. Copy and paste this command:
   ```powershell
   Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
   ```
3. Press Enter and wait for installation
4. Close PowerShell

**2.2 Install FFmpeg**

1. Open a **new** Command Prompt as Administrator
2. Type:
   ```cmd
   choco install ffmpeg
   ```
3. Type `Y` when prompted
4. Wait for installation to complete

**2.3 Verify FFmpeg**

1. Open a new Command Prompt
2. Type:
   ```cmd
   ffmpeg -version
   ```
3. You should see FFmpeg version information

#### Option B: Manual Installation (Alternative)

If Chocolatey doesn't work, follow these steps:

**2.1 Download FFmpeg**

1. Visit [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Click on **Windows** icon
3. Download the **"gyan.dev"** builds (full version)
4. Extract the downloaded ZIP to `C:\ffmpeg`

**2.2 Add FFmpeg to PATH**

1. Press `Win + X` and click **"System"**
2. Click **"Advanced system settings"** (right side)
3. Click **"Environment Variables"** button
4. Under **"System variables"**, find and select **"Path"**
5. Click **"Edit"**
6. Click **"New"**
7. Add: `C:\ffmpeg\bin`
8. Click **"OK"** three times
9. **Restart your computer**

**2.3 Verify Installation**

After restarting:
1. Open Command Prompt
2. Type: `ffmpeg -version`
3. Should show FFmpeg information

---

### Part 3: Install WisperFlow Local

#### 3.1 Download WisperFlow

1. Extract the WisperFlow folder to an easy location, such as:
   - `C:\WisperFlow\` (recommended)
   - `C:\Users\YourName\Desktop\WisperFlow\`

#### 3.2 Install Python Dependencies

1. Open Command Prompt
2. Navigate to WisperFlow folder:
   ```cmd
   cd C:\WisperFlow
   ```
   (Replace with your actual path)

3. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

4. Wait for installation (5-10 minutes)
   - This downloads PyTorch (~800MB) and other libraries
   - Progress bars will show download status

**Common Installation Messages (Normal)**:
- "Downloading torch..." - This is normal, be patient
- "Installing collected packages..." - Normal
- "Successfully installed..." - Great!

#### 3.3 First Time Launch

1. Double-click **`launch_wisperflow.bat`** in the WisperFlow folder

   OR

   In Command Prompt:
   ```cmd
   cd C:\WisperFlow\src
   python main.py
   ```

2. **First run only**: Whisper will download the base model (~140MB)
   - You'll see: "Downloading model..."
   - This happens once
   - Takes 2-5 minutes depending on internet speed

3. The WisperFlow application window should open!

---

## 🎉 Installation Complete!

You should now see the WisperFlow Local application with:
- A sidebar with Record, History, and Settings
- A large microphone button in the center
- Modern purple-themed interface

### Quick Test:

1. Click the **microphone button** (🎤)
2. Say "Testing one, two, three"
3. Click the **stop button** (⏹️)
4. Wait for transcription
5. See your text appear!

---

## ⚠️ Common Installation Problems

### Problem: "Python is not recognized"

**Solution**:
1. Reinstall Python
2. **MUST CHECK** "Add Python to PATH" during installation
3. Restart Command Prompt

### Problem: "pip is not recognized"

**Solution**:
1. Python wasn't installed correctly
2. Reinstall Python with "Add to PATH" checked

### Problem: "FFmpeg not found"

**Solution**:
1. Verify FFmpeg installation: `ffmpeg -version`
2. If error, reinstall FFmpeg
3. Make sure PATH was updated
4. Restart Command Prompt

### Problem: "Microsoft Visual C++ Redistributable required"

**Solution**:
1. Download from: [https://aka.ms/vs/17/release/vc_redist.x64.exe](https://aka.ms/vs/17/release/vc_redist.x64.exe)
2. Install and restart computer

### Problem: Dependencies won't install

**Solution**:
1. Update pip first:
   ```cmd
   python -m pip install --upgrade pip
   ```
2. Try installing again:
   ```cmd
   pip install -r requirements.txt
   ```

### Problem: "SSL Certificate Error" during installation

**Solution**:
1. Try:
   ```cmd
   pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
   ```

---

## 🚀 Next Steps

1. **Configure Settings**: Open Settings to select your microphone and language
2. **Try Recording**: Record a short audio clip to test
3. **Explore History**: See your transcriptions in the History tab
4. **Read README**: Check README.md for full usage guide

---

## 📋 Quick Reference

### Run WisperFlow:
- **Double-click**: `launch_wisperflow.bat`
- **Or Command Prompt**:
  ```cmd
  cd C:\WisperFlow\src
  python main.py
  ```

### Update WisperFlow:
```cmd
cd C:\WisperFlow
pip install --upgrade -r requirements.txt
```

### Uninstall:
1. Delete the WisperFlow folder
2. (Optional) Uninstall Python and FFmpeg if not needed for other apps

---

## 🆘 Still Having Issues?

1. Check the **Troubleshooting** section in README.md
2. Make sure all steps were followed exactly
3. Restart your computer and try again
4. Check that you have administrator privileges

---

## 📊 What Gets Installed?

### Disk Space Usage:
- Python: ~100MB
- FFmpeg: ~80MB
- WisperFlow code: ~1MB
- Python libraries: ~2GB
- Whisper base model: ~140MB
- **Total**: ~2.5GB

### Installation Time:
- Python: 2-3 minutes
- FFmpeg: 1-2 minutes
- Dependencies: 5-10 minutes
- First model download: 2-5 minutes
- **Total**: 15-20 minutes

---

**Congratulations! You're ready to use WisperFlow Local! 🎉**

For full usage instructions, see [README.md](README.md)
