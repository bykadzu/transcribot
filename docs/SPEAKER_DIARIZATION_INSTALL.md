# Speaker Diarization Installation Guide

## Quick Install (5 minutes)

Follow these steps to enable speaker diarization in WisperFlow Local.

---

## Step 1: Install Python Package

Open your terminal/command prompt and run:

```bash
pip install pyannote.audio
```

**Expected output**:
```
Collecting pyannote.audio
  Downloading pyannote.audio-3.1.1-py3-none-any.whl
Installing collected packages: pyannote.audio
Successfully installed pyannote.audio-3.1.1
```

---

## Step 2: Create HuggingFace Account

1. Go to https://huggingface.co/join
2. Sign up with email or GitHub
3. Verify your email address

**Time**: ~2 minutes

---

## Step 3: Get HuggingFace Token

1. Go to https://huggingface.co/settings/tokens
2. Click "New token"
3. Enter a name (e.g., "wisperflow")
4. Select "Read" access
5. Click "Generate"
6. **Copy the token** (you'll need it in Step 5)

**Time**: ~1 minute

---

## Step 4: Accept Model Terms

1. Go to https://huggingface.co/pyannote/speaker-diarization-3.1
2. Click "Agree and access repository"
3. You should see "You have been granted access to this model"

**Time**: ~30 seconds

---

## Step 5: Set Environment Variable

### Windows (Command Prompt)

```cmd
set HUGGINGFACE_TOKEN=your_token_here
```

**To make it permanent**:
1. Search for "Environment Variables" in Windows
2. Click "Edit the system environment variables"
3. Click "Environment Variables"
4. Under "User variables", click "New"
5. Variable name: `HUGGINGFACE_TOKEN`
6. Variable value: `your_token_here`
7. Click OK

### Windows (PowerShell)

```powershell
$env:HUGGINGFACE_TOKEN="your_token_here"
```

**To make it permanent**:
```powershell
[System.Environment]::SetEnvironmentVariable('HUGGINGFACE_TOKEN', 'your_token_here', 'User')
```

### Linux/Mac

```bash
export HUGGINGFACE_TOKEN=your_token_here
```

**To make it permanent**, add to `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export HUGGINGFACE_TOKEN=your_token_here' >> ~/.bashrc
source ~/.bashrc
```

**Time**: ~1 minute

---

## Step 6: Verify Installation

Run the test script:

```bash
python test_speaker_diarization.py
```

**Expected output**:
```
============================================================
ALL TESTS PASSED ✓
============================================================
```

If you see this, installation is complete! ✅

---

## Step 7: Enable in WisperFlow

1. Open WisperFlow Local
2. Go to Settings panel
3. Toggle "Enable Speaker Diarization" to ON
4. (Optional) Set "Number of Speakers" or leave blank for auto-detect

---

## Troubleshooting

### "pyannote.audio not installed"

**Problem**: Package not installed

**Solution**:
```bash
pip install pyannote.audio
```

### "HUGGINGFACE_TOKEN not found"

**Problem**: Environment variable not set

**Solution**:
1. Check you set the variable correctly (Step 5)
2. Restart your terminal/command prompt
3. Restart WisperFlow Local

### "Model loading failed"

**Problem**: Haven't accepted model terms

**Solution**:
1. Go to https://huggingface.co/pyannote/speaker-diarization-3.1
2. Click "Agree and access repository"
3. Try again

### "Access denied"

**Problem**: Token doesn't have correct permissions

**Solution**:
1. Go to https://huggingface.co/settings/tokens
2. Create a new token with "Read" access
3. Update your environment variable

---

## System Requirements

### Minimum
- Python 3.8+
- 4 GB RAM
- 2 GB free disk space
- Internet connection (first-time only)

### Recommended
- Python 3.10+
- 8 GB RAM
- NVIDIA GPU with CUDA support
- 4 GB free disk space

---

## First-Time Use

The first time you use speaker diarization:

1. **Model Download**: ~1.5 GB will be downloaded
2. **Time**: 5-10 minutes depending on internet speed
3. **Location**: Models cached in `~/.cache/torch/pyannote`
4. **Offline**: After download, works completely offline

---

## Uninstall

To remove speaker diarization:

```bash
# Uninstall package
pip uninstall pyannote.audio

# Remove cached models (optional)
# Windows
rmdir /s /q %USERPROFILE%\.cache\torch\pyannote

# Linux/Mac
rm -rf ~/.cache/torch/pyannote

# Remove environment variable
# Windows: Remove from Environment Variables settings
# Linux/Mac: Remove from ~/.bashrc or ~/.zshrc
```

---

## Support

If you encounter issues:

1. Check this guide
2. Review [SPEAKER_DIARIZATION_GUIDE.md](SPEAKER_DIARIZATION_GUIDE.md)
3. Check troubleshooting section
4. Create GitHub issue with:
   - Error message
   - System information
   - Steps to reproduce

---

## Next Steps

After installation:

1. ✅ Record or import audio
2. ✅ Speaker detection happens automatically
3. ✅ Customize speaker names
4. ✅ Export with speaker labels

See [SPEAKER_DIARIZATION_QUICKREF.md](SPEAKER_DIARIZATION_QUICKREF.md) for usage guide.

---

**Installation complete!** 🎉

You're ready to use speaker diarization in WisperFlow Local.
