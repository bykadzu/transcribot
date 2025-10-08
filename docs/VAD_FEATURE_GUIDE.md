# Voice Activity Detection (VAD) Feature Guide

## Overview

Voice Activity Detection (VAD) is an intelligent audio processing feature that automatically detects when you're speaking and segments your audio by natural pauses. This improves transcription accuracy and efficiency by:

- **Detecting Speech**: Identifies when actual speech is present in the audio
- **Segmenting by Pauses**: Automatically splits audio at natural pauses between sentences or phrases
- **Improving Accuracy**: Processes speech segments individually for better transcription quality
- **Reducing Processing**: Skips silent portions during streaming transcription

## How It Works

### Energy-Based Detection

The VAD processor uses energy-based detection to identify speech:

1. **Frame Analysis**: Audio is split into small frames (30ms each)
2. **Energy Calculation**: Each frame's energy (RMS) is calculated
3. **Speech Detection**: Frames above the energy threshold are marked as speech
4. **Segment Creation**: Continuous speech frames are grouped into segments

### Intelligent Segmentation

When VAD is enabled for transcription:

1. Audio is analyzed to find speech segments
2. Silent portions and pauses are identified
3. Audio is split at natural pause points
4. Each segment is transcribed separately
5. Results are combined into final transcription

### Streaming Integration

During real-time transcription:

- VAD checks each audio chunk before processing
- Silent chunks are skipped to save processing time
- Only chunks with detected speech are transcribed
- Provides faster, more efficient streaming

## Configuration

### Enable/Disable VAD

In the Settings panel:

1. Navigate to **Settings** → **Transcription Settings**
2. Toggle **Voice Activity Detection**
3. When enabled: "Auto-segment by pauses"

**Default**: Enabled

### VAD Sensitivity

Control how sensitive VAD is to detecting speech:

- **Low**: Only detects loud, clear speech
  - Best for: Noisy environments, loud speakers
  - Energy threshold: 0.05

- **Medium** (Default): Balanced detection
  - Best for: Normal recording conditions
  - Energy threshold: 0.01

- **High**: Detects quiet speech
  - Best for: Quiet speakers, good microphones
  - Energy threshold: 0.005

## Benefits

### 1. Improved Accuracy

By segmenting audio at natural pauses:
- Whisper processes smaller, focused chunks
- Better context for each segment
- Reduced errors from long audio files

### 2. Better Handling of Pauses

- Long pauses don't confuse the transcription
- Natural sentence boundaries are preserved
- Improved punctuation and formatting

### 3. Efficient Processing

During streaming:
- Silent portions are skipped
- CPU usage is reduced
- Faster response times

### 4. Automatic Segmentation

- No manual audio editing needed
- Handles various speaking patterns
- Works with different languages

## Technical Details

### VAD Parameters

The VAD processor uses these configurable parameters:

```python
# Frame processing
frame_duration_ms = 30          # 30ms frames
sample_rate = 16000             # 16kHz audio

# Detection thresholds
energy_threshold = 0.01         # Medium sensitivity
speech_pad_ms = 300             # 300ms padding around speech
min_speech_duration_ms = 250    # Minimum 250ms speech
min_silence_duration_ms = 500   # 500ms silence to split
```

### Algorithm

1. **Frame Extraction**
   ```python
   frame_size = sample_rate * frame_duration_ms / 1000
   frames = split_audio_into_frames(audio, frame_size)
   ```

2. **Energy Calculation**
   ```python
   energy = sqrt(mean(frame ** 2))  # RMS energy
   is_speech = energy > threshold
   ```

3. **Segment Detection**
   - Track consecutive speech frames
   - Add padding before/after speech
   - Split on silence longer than threshold
   - Filter segments shorter than minimum

4. **Transcription**
   - Extract each segment
   - Transcribe individually
   - Combine results

## Usage Examples

### Example 1: Standard Recording

```
User speaks: "Hello, this is a test."
[pause 1 second]
User speaks: "This is the second sentence."

VAD detects:
- Segment 1: 0.0s - 2.5s (with padding)
- Segment 2: 3.5s - 6.0s (with padding)

Result: Two segments transcribed separately and combined
```

### Example 2: Streaming Transcription

```
Real-time recording with VAD:

Chunk 1 (0-3s): Speech detected → Transcribe → "Hello this is"
Chunk 2 (3-6s): Silence detected → Skip
Chunk 3 (6-9s): Speech detected → Transcribe → "a test recording"

Result: Faster processing, only 2 chunks transcribed
```

### Example 3: Sensitivity Adjustment

**Low Sensitivity** (Noisy environment):
- Only loud speech detected
- Background noise ignored
- May miss quiet words

**High Sensitivity** (Quiet environment):
- Picks up quiet speech
- Better for soft-spoken users
- May detect background sounds

## Best Practices

### When to Use VAD

✅ **Use VAD when:**
- Recording long sessions with pauses
- Speaking in natural sentences
- Using streaming transcription
- Want improved accuracy

❌ **Consider disabling when:**
- Recording continuous speech without pauses
- Audio has consistent background noise
- Processing pre-recorded audio files
- Need fastest possible processing

### Optimal Settings

**For Presentations/Lectures:**
- VAD: Enabled
- Sensitivity: Medium
- Streaming: Enabled

**For Dictation:**
- VAD: Enabled
- Sensitivity: High
- Streaming: Enabled

**For Noisy Environments:**
- VAD: Enabled
- Sensitivity: Low
- Streaming: Optional

**For Continuous Speech:**
- VAD: Disabled
- Streaming: Optional

## Troubleshooting

### Issue: Words are cut off

**Solution**: Increase VAD sensitivity
- Go to Settings → VAD Sensitivity → High
- This will detect quieter speech

### Issue: Background noise triggers VAD

**Solution**: Decrease VAD sensitivity
- Go to Settings → VAD Sensitivity → Low
- This will ignore low-level sounds

### Issue: Segments are too short

**Cause**: Natural speaking pattern with many pauses
**Solution**: This is normal - VAD is working correctly

### Issue: No segmentation happening

**Check**:
1. VAD is enabled in Settings
2. Audio contains actual pauses
3. Sensitivity is appropriate for volume

## Performance Impact

### With VAD Enabled

**Pros:**
- Better transcription accuracy
- Efficient streaming (skips silence)
- Natural segmentation

**Cons:**
- Slight overhead for VAD processing
- May take longer for continuous speech

### Processing Time

- VAD analysis: ~1-2% of audio duration
- Segmented transcription: Similar to standard
- Streaming: Faster (skips silence)

**Example**: 60-second recording
- VAD analysis: ~0.6-1.2 seconds
- Transcription: Depends on model and segments

## API Reference

### VADProcessor Class

```python
from vad_processor import VADProcessor

# Initialize
vad = VADProcessor(sample_rate=16000, frame_duration_ms=30)

# Set sensitivity (0-3)
vad.set_sensitivity(2)  # Medium

# Process audio
segments = vad.process_audio(audio_data)
# Returns: [(start_sample, end_sample), ...]

# Check if speaking
is_speaking = vad.is_speaking(audio_chunk)
# Returns: True/False

# Extract segments
audio_segments = vad.extract_segments(audio_data, segments)
# Returns: [segment1, segment2, ...]
```

### TranscriptionEngine Integration

```python
# Transcribe with VAD
result = transcription_engine.transcribe(
    audio_file,
    use_vad=True  # Enable VAD segmentation
)

# Streaming with VAD
transcription_engine.start_streaming_transcription(
    audio_recorder,
    update_callback
)
# VAD automatically used during streaming
```

## Future Enhancements

Potential improvements for VAD:

1. **Adaptive Thresholds**: Automatically adjust based on environment
2. **Speaker Diarization**: Detect different speakers
3. **Noise Profiling**: Learn background noise patterns
4. **Custom Pause Duration**: User-configurable pause thresholds
5. **Visual Feedback**: Show VAD activity in UI

## Conclusion

Voice Activity Detection is a powerful feature that enhances WisperFlow Local's transcription capabilities. By intelligently detecting and segmenting speech, it provides:

- More accurate transcriptions
- Efficient processing
- Better handling of natural speech patterns
- Improved streaming performance

Enable VAD in Settings to experience these benefits in your transcription workflow!
