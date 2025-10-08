# Speaker Diarization Quick Reference

## Quick Setup

```bash
# 1. Install dependency
pip install pyannote.audio

# 2. Get HuggingFace token
# Visit: https://huggingface.co/settings/tokens

# 3. Accept model terms
# Visit: https://huggingface.co/pyannote/speaker-diarization-3.1

# 4. Set environment variable
set HUGGINGFACE_TOKEN=your_token_here  # Windows CMD
$env:HUGGINGFACE_TOKEN="your_token_here"  # PowerShell
export HUGGINGFACE_TOKEN=your_token_here  # Linux/Mac
```

## Quick Usage

### Enable in Settings
1. Open Settings panel
2. Toggle "Enable Speaker Diarization"
3. (Optional) Set "Number of Speakers"

### Record/Import Audio
- Record or import audio as usual
- Diarization happens automatically

### Customize Speaker Names
1. View transcript with SPEAKER_00, SPEAKER_01, etc.
2. Click "Edit Speaker Names"
3. Enter custom names
4. Click "Apply"

## Output Examples

### Basic Format
```
SPEAKER_00: Hello there.
SPEAKER_01: Hi, how are you?
```

### With Custom Names
```
John: Hello there.
Jane: Hi, how are you?
```

### With Timestamps
```
John: [00:00:00] Hello there.
Jane: [00:00:03] Hi, how are you?
```

## Settings

| Setting | Default | Description |
|---------|---------|-------------|
| Enable Speaker Diarization | Off | Turn on/off speaker detection |
| Number of Speakers | Auto | Hint for speaker count (blank = auto) |

## Best Practices

✓ **DO**:
- Use for 2-6 speakers
- Ensure clear audio quality
- Minimize background noise
- Keep speakers distinct

✗ **DON'T**:
- Use for solo recordings
- Use with 10+ speakers
- Use with heavy overlapping speech
- Expect real-time processing

## Performance

| Audio Length | Processing Time (CPU) | Processing Time (GPU) |
|--------------|----------------------|----------------------|
| < 1 minute   | +5-10 seconds       | +2-3 seconds        |
| 1-5 minutes  | +15-30 seconds      | +5-10 seconds       |
| > 5 minutes  | +30-60 seconds      | +10-20 seconds      |

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Token not found" | Set HUGGINGFACE_TOKEN environment variable |
| "Model loading failed" | Accept model terms at HuggingFace |
| Inaccurate detection | Improve audio quality or specify speaker count |
| Too slow | Install CUDA PyTorch for GPU acceleration |

## Export Formats

All export formats support speaker labels:
- Text (.txt)
- Markdown (.md)
- JSON (.json)
- Word (.docx)
- PDF (.pdf)
- Subtitles (.srt, .vtt)

## API Quick Reference

```python
# Enable in transcription
result = engine.transcribe(
    "audio.wav",
    use_diarization=True,
    num_speakers=2  # Optional
)

# Set speaker names
engine.set_speaker_name("SPEAKER_00", "John")
engine.set_speaker_name("SPEAKER_01", "Jane")

# Get formatted transcript
transcript = result.get('text_with_speakers', '')
```

## Keyboard Shortcuts

No specific shortcuts for diarization - use standard recording shortcuts:
- `Ctrl+Space`: Hold to record
- `Ctrl+C`: Copy transcript
- `Ctrl+E`: Export

## System Requirements

- **RAM**: 2-4 GB additional
- **VRAM**: 2-4 GB (if using GPU)
- **Internet**: Required for first-time model download
- **HuggingFace Account**: Required

## Privacy

✓ All processing is local  
✓ No data sent to servers  
✓ Speaker names stored locally  
✓ Model cached after first download  

---

**Quick Start**: Install → Get Token → Enable → Record → Customize Names → Export
