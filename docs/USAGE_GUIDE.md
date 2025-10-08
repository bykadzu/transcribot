# 📚 WisperFlow Local - Complete Usage Guide

Learn how to use WisperFlow Local effectively for all your transcription needs.

---

## 🚀 Getting Started

### Launching the Application

**Method 1: Using the Launcher (Recommended)**
1. Navigate to your WisperFlow folder
2. Double-click `launch_wisperflow.bat`
3. Application opens in a few seconds

**Method 2: Command Line**
```cmd
cd C:\WisperFlow\src
python main.py
```

### First Look

When WisperFlow opens, you'll see:
- **Left Sidebar**: Navigation menu (Record, History, Settings)
- **Main Area**: Recording interface with large microphone button
- **Status Indicator**: Shows "Ready to Record" (top right)

---

## 🎤 Recording & Transcribing

### Basic Recording Workflow

#### Step 1: Start Recording
1. Click the large **microphone button** (🎤) in the center
2. Button turns red and changes to stop icon (⏹️)
3. Status shows "Recording... Speak now"
4. Timer starts counting

#### Step 2: Speak
- Speak clearly and naturally
- Maintain consistent distance from microphone
- Avoid background noise if possible
- Record for as long as needed (no time limit)

#### Step 3: Stop Recording
1. Click the **stop button** (⏹️) when finished
2. Status changes to "Transcribing..."
3. Wait for processing (time varies by length)

#### Step 4: View Results
- Transcription appears in the text area below
- Copy, export, or clear the text using buttons at bottom

### Recording Tips

✅ **DO**:
- Speak clearly and at normal pace
- Use a good quality microphone
- Record in a quiet environment
- Keep microphone 6-12 inches from your mouth
- Speak in complete sentences

❌ **DON'T**:
- Mumble or speak too fast
- Have loud background music or noise
- Be too far from the microphone
- Record in echo-prone rooms
- Cover the microphone

### Processing Times

Transcription speed depends on:
- **Audio Length**: Longer audio = more processing time
- **Model Used**: Base is fastest, large is slowest
- **Computer Speed**: Faster CPU/GPU = quicker processing

**Typical Processing Times (Base Model)**:
- 1 minute audio: ~10-15 seconds
- 5 minutes audio: ~45-60 seconds
- 10 minutes audio: ~2-3 minutes
- 30 minutes audio: ~6-8 minutes

---

## 📋 Managing Transcriptions

### Copy to Clipboard

1. After transcription completes, click **"📋 Copy"** button
2. Text is copied to your clipboard
3. Paste anywhere: `Ctrl+V`
4. Confirmation message appears

**Use Cases**:
- Paste into Word documents
- Add to emails
- Insert into notes apps
- Share via messaging

### Exporting Transcriptions

#### Basic Export

1. Click **"💾 Export"** button
2. File is automatically saved to `exports/` folder
3. Filename includes timestamp: `transcription_20251006_143022.txt`
4. Confirmation shows saved filename

#### Export Formats

Configure in **Settings** → **Export Settings**:

**Text (.txt)**
- Plain text format
- Optional timestamps and metadata
- Universal compatibility
- Smallest file size

**Markdown (.md)**
- Formatted text with headers
- Includes date and language metadata
- Great for documentation
- Compatible with note-taking apps

**JSON (.json)**
- Structured data format
- All metadata included
- Machine-readable
- Best for programmatic use

#### Custom Exports

Want to export to a specific location?
1. Export normally (saves to exports/)
2. Navigate to `WisperFlow\exports\`
3. Copy/move file to desired location

### Clearing Transcriptions

1. Click **"🗑️ Clear"** button
2. Transcription area is reset
3. Ready for next recording

**Note**: Clearing doesn't delete from history (if auto-save is on)

---

## 📜 Using History

### Viewing History

1. Click **"📜 History"** in sidebar
2. See all past transcriptions listed chronologically
3. Each entry shows:
   - Date and time
   - Preview text (first 100 characters)
   - Duration of recording
   - Language used

### Managing History Items

#### View Full Transcription
1. Click **"View"** button on any history item
2. Switches to Record panel
3. Shows full transcription
4. Can copy or export from there

#### Delete History Item
1. Click **"🗑️"** button on item
2. Item is immediately removed
3. Cannot be undone

#### Empty History?
- If you see "No transcription history yet"
- Start recording to create your first entry
- Auto-save must be enabled in Settings

### History Storage

- History is saved in `data/history.json`
- Persists between sessions
- No automatic deletion
- Manually delete old entries to save space

---

## ⚙️ Configuring Settings

### Accessing Settings

1. Click **"⚙️ Settings"** in sidebar
2. Scroll to see all options
3. Changes save automatically

### Transcription Settings

#### Language Selection

**Options**:
- English (default)
- Spanish
- French
- German
- Italian
- Portuguese
- Chinese
- Japanese
- Auto-detect

**How to Use**:
1. Select your primary language
2. Whisper will optimize for that language
3. Use "Auto-detect" if you switch languages often

**Best Practices**:
- Set specific language for better accuracy
- Use auto-detect only when necessary
- Auto-detect may be slower

#### Model Selection

Choose transcription quality:

**base** (Default - Recommended)
- Size: ~140MB
- Speed: Fast
- Accuracy: Good (85-90%)
- Best for: Everyday use, quick notes

**small**
- Size: ~460MB  
- Speed: Medium
- Accuracy: Better (90-93%)
- Best for: Important transcriptions

**medium**
- Size: ~1.5GB
- Speed: Slow
- Accuracy: Great (93-95%)
- Best for: Professional use

**large**
- Size: ~2.9GB
- Speed: Very slow
- Accuracy: Best (95-97%)
- Best for: Critical accuracy needs

**Changing Models**:
1. Select new model in Settings
2. First use will download model (one-time)
3. New recordings use selected model

#### Auto-Save Toggle

- **ON** (Recommended): Transcriptions automatically save to history
- **OFF**: Manual saving only

### Audio Settings

#### Input Device Selection

1. Click dropdown to see available microphones
2. Select your preferred microphone
3. "Default" uses system default

**Tips**:
- External USB microphones appear here
- Bluetooth devices may have latency
- Test different devices for best quality

#### Sample Rate

**Options**:
- 16000 Hz: Standard quality, smaller files
- 22050 Hz: Good quality
- 44100 Hz: CD quality (recommended)
- 48000 Hz: Professional quality

**Trade-offs**:
- Higher = better quality but larger files
- Lower = faster processing
- 16000 Hz is sufficient for speech

### Export Settings

#### Default Format

Set your preferred export format:
- Text (.txt)
- Markdown (.md)  
- JSON (.json)

#### Include Timestamps

- **ON**: Adds date/time to exported files
- **OFF**: Plain text only

---

## 💡 Advanced Tips & Tricks

### Optimizing for Speed

1. Use **base** model
2. Set sample rate to **16000 Hz**
3. Record shorter segments (5-10 minutes)
4. Close other applications

### Maximizing Accuracy

1. Use **medium** or **large** model
2. Set sample rate to **44100 Hz**
3. Use quality external microphone
4. Record in quiet environment
5. Speak clearly and articulate

### Batch Processing

For multiple recordings:
1. Record first clip
2. Let it transcribe
3. Export immediately
4. Clear transcription
5. Repeat for next clip

### Long Recordings

For recordings over 30 minutes:
1. Consider splitting into segments
2. Use base model to preview
3. Re-transcribe with better model if needed
4. Take breaks to avoid fatigue

### Multilingual Recording

If switching between languages:
1. Set language to "Auto-detect"
2. Or change language in Settings for each recording
3. Auto-detect may reduce accuracy slightly

---

## 🎯 Common Use Cases

### Meeting Notes

1. Start recording at beginning of meeting
2. Let it run for entire meeting
3. Stop when meeting ends
4. Export as Markdown for documentation
5. Edit exported file to add headings/structure

### Interviews

1. Set to highest quality model (medium/large)
2. Enable timestamps in Settings
3. Record full interview
4. Export for later review
5. Use history to revisit any interview

### Lectures & Courses

1. Use medium model for balance
2. Record each lecture
3. Auto-save creates organized history
4. Review history to study
5. Export key lectures for notes

### Voice Journaling

1. Quick record daily thoughts
2. Base model for speed
3. History becomes your journal
4. Export monthly for archiving

### Podcast Transcription

1. Import audio file (if supported)
2. Or play through speakers while recording
3. Use large model for accuracy
4. Export as text for show notes

---

## ⌨️ Keyboard Shortcuts

**Note**: Some shortcuts may not work while recording

- `Ctrl+R`: Start/Stop recording
- `Ctrl+C`: Copy to clipboard (in text area)
- `Ctrl+E`: Export transcription
- `Ctrl+S`: Auto-save (if enabled)

---

## 🔄 Workflow Examples

### Quick Voice Note

```
1. Open WisperFlow
2. Click microphone
3. Speak your note (30 seconds)
4. Click stop
5. Wait 5 seconds for transcription
6. Click Copy
7. Paste in note app
Total time: ~45 seconds
```

### Professional Interview

```
1. Configure Settings:
   - Model: large
   - Sample rate: 44100 Hz
   - Include timestamps: ON
2. Test microphone
3. Start recording
4. Conduct interview (30 minutes)
5. Stop recording
6. Wait for transcription (6-8 minutes)
7. Export as Markdown
8. Edit and format
Total time: ~40 minutes
```

### Daily Journaling

```
Morning:
1. Open WisperFlow
2. Record morning thoughts
3. Auto-saves to history

Evening:
1. Open WisperFlow
2. Record evening reflection
3. Auto-saves to history

Monthly:
1. Go to History
2. Export all entries
3. Compile into journal document
```

---

## 📊 Performance Expectations

### Accuracy by Model

| Model | Clean Audio | Noisy Audio | Accents | Technical Terms |
|-------|------------|-------------|---------|-----------------|
| base | 85-90% | 70-75% | 75-80% | 70-75% |
| small | 90-93% | 78-83% | 82-87% | 78-83% |
| medium | 93-95% | 85-88% | 88-91% | 85-88% |
| large | 95-97% | 90-93% | 92-95% | 90-93% |

### Real-World Results

**Good Results Expected**:
- Clear speech in quiet environment
- Native or near-native pronunciation
- Common vocabulary
- Good quality microphone

**Challenges**:
- Heavy accents
- Technical jargon
- Overlapping voices
- Poor audio quality
- Background noise

---

## 🆘 Troubleshooting Usage Issues

### Transcription is inaccurate

**Try**:
1. Switch to better model (medium/large)
2. Improve recording quality
3. Speak more clearly
4. Reduce background noise
5. Use better microphone

### Recording not working

**Check**:
1. Microphone is connected
2. Microphone permissions enabled
3. Correct device selected in Settings
4. Microphone not muted
5. Try different audio device

### Export not working

**Verify**:
1. Transcription is complete
2. `exports` folder exists
3. Write permissions
4. Disk space available

### History not saving

**Check**:
1. Auto-save is enabled in Settings
2. `data` folder exists
3. `history.json` is not corrupted
4. Write permissions

---

## 📈 Getting Better Results Over Time

### Learning Curve

- **Day 1**: Getting familiar with interface
- **Week 1**: Understanding optimal settings
- **Month 1**: Mastering techniques
- **Month 3**: Expert user with optimized workflow

### Progressive Improvement

1. **Start Simple**: Use defaults, short recordings
2. **Experiment**: Try different models and settings
3. **Optimize**: Find your perfect configuration
4. **Master**: Develop efficient workflows

---

**Happy Transcribing! 🎉**

Remember: WisperFlow gets better as you learn to use it effectively. Don't hesitate to experiment with settings to find what works best for your needs.

For technical issues, see [README.md](README.md) troubleshooting section.
