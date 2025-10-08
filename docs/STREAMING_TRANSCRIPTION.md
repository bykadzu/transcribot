# Streaming Transcription Feature

## Overview

WisperFlow Local now supports **real-time streaming transcription**, which displays partial transcription results as you speak during recording. This provides immediate feedback and a more interactive experience.

## How It Works

### Architecture

The streaming transcription feature works by:

1. **Chunked Processing**: Audio is processed in 3-second chunks during recording
2. **Progressive Updates**: Each chunk is transcribed and displayed immediately
3. **Accumulated Results**: Partial transcriptions are accumulated and shown in real-time
4. **Final Pass**: After recording stops, a final transcription pass ensures maximum accuracy

### Technical Implementation

- **Audio Buffer Access**: The `AudioRecorder` provides access to the current audio buffer via `get_audio_buffer()`
- **Streaming Worker**: A background thread (`_streaming_worker`) continuously processes audio chunks
- **UI Callbacks**: Partial results are sent to the UI via the `on_streaming_update()` callback
- **Thread Safety**: UI updates are scheduled on the main thread using `after()`

## User Experience

### During Recording

When streaming is enabled:
- Text appears in real-time as you speak
- A header indicates "Live Transcription (updating as you speak)..."
- The transcription area auto-scrolls to show the latest text
- Visual feedback shows the system is actively processing

### After Recording

- The system performs a final transcription pass for maximum accuracy
- The final result replaces the streaming text
- A success message confirms completion

## Settings

### Enable/Disable Streaming

Navigate to **Settings > Transcription Settings**:

- **Real-time transcription**: Toggle to enable/disable streaming
- Default: **Enabled**
- Label: "Show text as you speak"

### Performance Considerations

Streaming transcription:
- Processes audio every 3 seconds
- Uses the same Whisper model as regular transcription
- May increase CPU usage during recording
- Works best with faster models (base, small)

## Configuration

### Chunk Duration

The chunk duration (default: 3 seconds) can be adjusted in the code:

```python
chunk_duration = 3.0  # Process every 3 seconds of audio
```

Shorter durations provide faster updates but increase CPU usage.

### Model Selection

For best streaming performance:
- **base**: Fastest, good for real-time feedback
- **small**: Balanced speed and accuracy
- **medium**: Slower but more accurate
- **large**: Not recommended for streaming (very slow)

## Benefits

1. **Immediate Feedback**: See transcription results as you speak
2. **Error Detection**: Catch issues early during recording
3. **Confidence Building**: Visual confirmation that the system is working
4. **Better UX**: More engaging and interactive experience

## Limitations

1. **Partial Accuracy**: Streaming results may be less accurate than final transcription
2. **CPU Usage**: Increases processing load during recording
3. **Model Speed**: Slower models (medium, large) may lag behind speech
4. **Chunk Boundaries**: Text may be split awkwardly at chunk boundaries

## Troubleshooting

### Streaming Not Working

If streaming transcription doesn't appear:

1. Check that streaming is enabled in Settings
2. Verify the Whisper model is loaded successfully
3. Ensure sufficient CPU resources are available
4. Try using a faster model (base or small)

### Slow Updates

If updates are delayed:

1. Switch to a faster Whisper model
2. Close other CPU-intensive applications
3. Reduce chunk duration (requires code change)
4. Disable streaming for better performance

### Inaccurate Partial Results

This is normal behavior:
- Streaming results are optimized for speed
- The final transcription pass provides maximum accuracy
- Partial results improve as more context is available

## Code Examples

### Starting Streaming Transcription

```python
# In start_recording()
if self.streaming_enabled:
    self.transcription_engine.start_streaming_transcription(
        self.audio_recorder,
        self.on_streaming_update
    )
```

### Handling Streaming Updates

```python
def on_streaming_update(self, partial_text, is_final):
    """Callback for streaming transcription updates"""
    self.after(0, self._update_streaming_ui, partial_text, is_final)

def _update_streaming_ui(self, partial_text, is_final):
    """Update UI with streaming transcription"""
    self.transcription_text.configure(state="normal")
    self.transcription_text.delete("1.0", "end")
    
    if is_final:
        self.transcription_text.insert("1.0", partial_text)
    else:
        header = "🎙️ Live Transcription (updating as you speak)...\n\n"
        self.transcription_text.insert("1.0", header + partial_text)
    
    self.transcription_text.configure(state="disabled")
    self.transcription_text.see("end")
```

### Stopping Streaming Transcription

```python
# In stop_recording()
if self.streaming_enabled:
    self.transcription_engine.stop_streaming_transcription()
```

## Future Enhancements

Potential improvements for streaming transcription:

1. **Voice Activity Detection (VAD)**: Only process when speech is detected
2. **Confidence Scores**: Show confidence indicators for partial results
3. **Word-Level Timing**: Highlight words as they're spoken
4. **Adaptive Chunking**: Adjust chunk size based on CPU performance
5. **GPU Acceleration**: Use GPU for faster streaming on supported hardware

## Dependencies

The streaming feature requires:

- `soundfile`: For audio file I/O
- `numpy`: For audio buffer manipulation
- `threading`: For background processing
- `whisper`: For transcription

All dependencies are included in `requirements.txt`.

## Testing

Run the test script to verify streaming functionality:

```bash
python test_streaming.py
```

Expected output:
```
✓ All streaming methods are present
✓ TranscriptionEngine initialized successfully
✓ Streaming transcription feature is ready!
```

## Related Files

- `src/transcription_engine.py`: Streaming transcription implementation
- `src/audio_recorder.py`: Audio buffer access
- `src/main.py`: UI integration and callbacks
- `test_streaming.py`: Feature verification test
- `requirements.txt`: Updated dependencies

## Version History

- **v1.1.0**: Initial streaming transcription implementation
  - Real-time text display during recording
  - Configurable enable/disable toggle
  - Final accuracy pass after recording
  - Progressive UI updates with visual indicators
