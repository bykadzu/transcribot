# How to Run WisperFlow Desktop App

**A simple, beginner-friendly guide to get WisperFlow running on your computer.**

---

## Prerequisites (What You Need First)

Before running WisperFlow, you need to install two things:

### 1. Python (3.8 or newer)

**Why?** WisperFlow is built with Python and needs it to run.

**How to install:**
1. Go to [python.org/downloads](https://www.python.org/downloads/)
2. Download the latest version (3.8 or higher)
3. Run the installer
4. **IMPORTANT:** Check the box that says "Add Python to PATH" during installation
5. Click "Install Now"

**How to verify it worked:**
1. Open Command Prompt (search "cmd" in Windows)
2. Type: `python --version`
3. You should see something like "Python 3.12.0"

### 2. FFmpeg (Audio Processing Tool)

**Why?** Whisper (the AI that does transcription) needs FFmpeg to process audio files.

**Easiest method - Using Chocolatey:**
1. Install Chocolatey first from [chocolatey.org/install](https://chocolatey.org/install)
2. Open Command Prompt **as Administrator** (right-click → Run as Administrator)
3. Type: `choco install ffmpeg`
4. Press Enter and wait for it to finish

**Alternative method - Manual Installation:**
1. Download FFmpeg from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract the files to `C:\ffmpeg`
3. Add it to your PATH:
   - Search "Environment Variables" in Windows
   - Click "Environment Variables" button
   - Under "System variables", find and select "Path"
   - Click "Edit"
   - Click "New" and add: `C:\ffmpeg\bin`
   - Click OK on all windows
   - Restart Command Prompt

**How to verify it worked:**
1. Open Command Prompt
2. Type: `ffmpeg -version`
3. You should see version information

---

## Installing WisperFlow

### Step 1: Navigate to the WisperFlow Folder

1. Open Command Prompt
2. Use the `cd` command to go to the WisperFlow folder. For example:
   ```cmd
   cd C:\Users\gentl\OneDrive\Desktop\whispering
   ```
   *Replace with your actual folder path*

**Tip:** You can also:
- Hold Shift and right-click inside the WisperFlow folder
- Select "Open PowerShell window here" or "Open Command Prompt here"

### Step 2: Install Required Python Packages

This step downloads all the Python libraries WisperFlow needs.

1. In Command Prompt (in the WisperFlow folder), type:
   ```cmd
   pip install -r requirements.txt
   ```
2. Press Enter
3. Wait for installation to complete (this may take 5-15 minutes)

**What's happening?** Python is downloading PyTorch, Whisper, and other tools needed to run the app. This is a one-time setup.

---

## Running WisperFlow

### Method 1: Double-Click to Launch (Easiest)

If there's a file named `launch_wisperflow.bat` in the main folder:
1. Double-click it
2. The app will start automatically

### Method 2: Using Command Prompt

1. Open Command Prompt in the WisperFlow folder (see Step 1 above)
2. Navigate to the `src` folder:
   ```cmd
   cd src
   ```
3. Run the app:
   ```cmd
   python main.py
   ```
4. The WisperFlow window should appear

### First Run Note

The first time you run WisperFlow, it will download the Whisper AI model (about 140MB). This is a one-time download and will take a few minutes depending on your internet speed.

---

## Quick Test

Once the app opens:

1. Click the **microphone button** (🎤) to start recording
2. Say something like "Testing one two three"
3. Click the **stop button** (⏹️)
4. Wait a moment and your text should appear

Congratulations! WisperFlow is working!

---

## Common Problems & Solutions

### Problem: "Python is not recognized"

**What this means:** Python wasn't added to your PATH during installation.

**Solution:**
1. Uninstall Python
2. Reinstall it, making sure to check "Add Python to PATH"
3. Or manually add Python to PATH (similar to FFmpeg steps above)

### Problem: "pip is not recognized"

**What this means:** Same as above - Python PATH issue.

**Solution:** Same as above - reinstall Python with PATH option checked.

### Problem: "No module named 'customtkinter'" (or other module)

**What this means:** Python packages weren't installed properly.

**Solution:**
```cmd
pip install -r requirements.txt
```
Run this again in the main WisperFlow folder.

### Problem: "FFmpeg not found"

**What this means:** FFmpeg isn't installed or not in PATH.

**Solution:**
1. Test if FFmpeg is installed: Type `ffmpeg -version` in Command Prompt
2. If it says "not recognized", reinstall FFmpeg (see Prerequisites section)
3. Make sure to restart Command Prompt after adding FFmpeg to PATH

### Problem: App window opens but microphone doesn't work

**What this means:** Windows is blocking microphone access.

**Solution:**
1. Go to Windows Settings → Privacy → Microphone
2. Enable "Allow apps to access your microphone"
3. Make sure your microphone is plugged in and set as default device

### Problem: Transcription is taking forever

**What this means:** You might be using a large AI model or have a slow computer.

**Solution:**
1. In the WisperFlow app, click **Settings** (⚙️)
2. Change "Model" to "base" (fastest) or "small" (balanced)
3. Larger models (medium, large) are slower but more accurate

### Problem: "Out of memory" error

**What this means:** Your computer doesn't have enough RAM for the selected model.

**Solution:**
1. Use a smaller model (base or small) in Settings
2. Close other programs to free up memory
3. Record shorter audio clips

---

## Where Are My Files?

- **Transcriptions:** Saved in `data/history.json`
- **Exported files:** Saved in `exports/` folder
- **Settings:** Saved in `data/settings.json`

---

## Next Steps

Now that WisperFlow is running, you can:

- **Record audio:** Click the microphone button
- **Import files:** Drag and drop audio files onto the window
- **View history:** Click "History" to see past transcriptions
- **Customize:** Click "Settings" to change language, model, and more
- **Add terms:** Click "Dictionary" to add technical terms for better accuracy

For more detailed usage instructions, see [README.md](README.md)

---

## Still Having Issues?

1. Make sure Python 3.8+ is installed: `python --version`
2. Make sure FFmpeg is installed: `ffmpeg -version`
3. Try reinstalling Python packages: `pip install --upgrade -r requirements.txt`
4. Run the app from Command Prompt to see error messages:
   ```cmd
   cd src
   python main.py
   ```
5. Check the full README.md for more troubleshooting tips

---

**Happy transcribing! 🎙️**
