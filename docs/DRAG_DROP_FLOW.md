# Drag-and-Drop Flow Diagram

## User Interaction Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    User starts dragging audio file              │
│                         from file explorer                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              File hovers over application window                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
                    ┌─────────┐
                    │DragEnter│  Event triggered
                    │ Event   │
                    └────┬────┘
                         │
                         ▼
              ┌──────────────────────┐
              │ Is recording active? │
              └──────┬───────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼────┐            ┌────▼────┐
    │   YES   │            │   NO    │
    └────┬────┘            └────┬────┘
         │                      │
         ▼                      ▼
   ┌─────────────┐      ┌──────────────────┐
   │ Do nothing  │      │ Show purple      │
   │             │      │ overlay with:    │
   │             │      │ • File icon      │
   │             │      │ • Drop message   │
   │             │      │ • Formats list   │
   └─────────────┘      └────────┬─────────┘
                                 │
                                 ▼
                        ┌────────────────┐
                        │ User sees      │
                        │ visual feedback│
                        └────────┬───────┘
                                 │
                    ┌────────────┴──────────────┐
                    │                           │
              ┌─────▼──────┐           ┌───────▼──────┐
              │ User drops │           │ User moves   │
              │    file    │           │  away file   │
              └─────┬──────┘           └───────┬──────┘
                    │                          │
                    │                          ▼
                    │                   ┌─────────────┐
                    │                   │ DragLeave   │
                    │                   │   Event     │
                    │                   └──────┬──────┘
                    │                          │
                    │                          ▼
                    │                   ┌─────────────┐
                    │                   │ Hide overlay│
                    │                   │ Return to   │
                    │                   │ normal view │
                    │                   └─────────────┘
                    │
                    ▼
             ┌─────────────┐
             │    Drop     │  Event triggered
             │    Event    │
             └──────┬──────┘
                    │
                    ▼
         ┌──────────────────────┐
         │  Hide overlay        │
         │  Parse file path(s)  │
         └──────┬───────────────┘
                │
                ▼
       ┌────────────────────┐
       │ Validate file path │
       └────────┬───────────┘
                │
    ┌───────────┴────────────┐
    │                        │
┌───▼────┐              ┌────▼─────┐
│ Valid  │              │ Invalid  │
│ file   │              │ format   │
└───┬────┘              └────┬─────┘
    │                        │
    │                        ▼
    │              ┌─────────────────┐
    │              │ Show error      │
    │              │ "Unsupported    │
    │              │  format: .xyz"  │
    │              └─────────────────┘
    │
    ▼
┌────────────────────────────┐
│ Update UI:                 │
│ • Status: "Processing File"│
│ • Show filename in text    │
│ • Clear previous content   │
└───────────┬────────────────┘
            │
            ▼
┌────────────────────────────┐
│ Launch background thread   │
│ for transcription          │
└───────────┬────────────────┘
            │
            ▼
┌────────────────────────────┐
│ transcribe_imported_file() │
│ (Currently placeholder)    │
└───────────┬────────────────┘
            │
            ▼
┌────────────────────────────┐
│ Show success message:      │
│ "File import ready -       │
│  transcription logic       │
│  to be implemented"        │
└────────────────────────────┘
```

## Event Handler Details

### 1. DragEnter Event
**File**: `src/main.py`
**Method**: `on_drag_enter(event)`

```python
Purpose: Show visual feedback when files enter drop zone
Actions:
  - Check if recording is active
  - If not recording:
    - Set is_dragging_over = True
    - Call show_drag_overlay()
```

### 2. DragLeave Event
**File**: `src/main.py`
**Method**: `on_drag_leave(event)`

```python
Purpose: Hide visual feedback when files leave drop zone
Actions:
  - Set is_dragging_over = False
  - Call hide_drag_overlay()
```

### 3. Drop Event
**File**: `src/main.py`
**Method**: `on_file_drop(event)`

```python
Purpose: Process dropped files
Actions:
  1. Hide overlay
  2. Check if recording (reject if true)
  3. Parse file paths from event.data
  4. Validate each file:
     - Check if file exists
     - Check extension against SUPPORTED_AUDIO_FORMATS
  5. Show feedback for invalid files
  6. Process first valid file:
     - Call process_dropped_audio_file()
```

## File Path Parsing

### Challenge
tkinterdnd2 returns file paths in different formats:
- Single file: `C:\path\to\file.wav`
- File with spaces: `{C:\path\to\my file.wav}`
- Multiple files: `{C:\path\file1.wav} {C:\path\file2.wav}`

### Solution: `parse_dropped_files(data)`

```python
Algorithm:
  1. Strip whitespace from data
  2. Remove outer braces if present
  3. Iterate through each character:
     - If '{': set in_braces = True
     - If '}': set in_braces = False, save path
     - If ' ' and not in_braces: save path
     - Otherwise: add to current_path
  4. Return list of paths
```

## Visual Overlay System

### Overlay Structure
```
┌─────────────────────────────────────────┐
│ drag_overlay (CTkFrame)                 │
│ • Purple background (#8b5cf6)           │
│ • 3px border (#a78bfa)                  │
│ • Corner radius: 10px                   │
│ • Covers entire record_panel            │
│                                         │
│    ┌─────────────────────────────┐     │
│    │  overlay_content (Frame)    │     │
│    │  • Centered content         │     │
│    │                             │     │
│    │    📁 (64px icon)           │     │
│    │                             │     │
│    │  "Drop Audio Files Here"   │     │
│    │  (24px bold white text)    │     │
│    │                             │     │
│    │  "Supported: WAV, MP3..."  │     │
│    │  (14px light purple text)  │     │
│    └─────────────────────────────┘     │
└─────────────────────────────────────────┘
```

### Show/Hide Logic
```python
show_drag_overlay():
  - overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
  - overlay.lift()  # Bring to front

hide_drag_overlay():
  - overlay.place_forget()  # Remove from view
```

## State Management

### Application States

1. **Ready State** (default)
   - Can accept drag-and-drop
   - Shows overlay on drag enter

2. **Recording State**
   - Cannot accept drag-and-drop
   - No overlay shown on drag enter
   - Shows error if file dropped

3. **Dragging State**
   - Overlay visible
   - Waiting for drop or drag leave

4. **Processing State**
   - File being transcribed
   - UI shows processing status
   - Overlay hidden

### State Variables
```python
self.is_recording: bool          # True if currently recording
self.is_dragging_over: bool      # True if files hovering over window
self.current_transcription: str  # Current transcription text
```

## Error Handling

### Error Cases

1. **Unsupported file format**
   ```
   User drops: document.txt
   Action: Show error "Unsupported format: document.txt"
   Result: No processing, ready for next drop
   ```

2. **Drop during recording**
   ```
   User drops file while recording
   Action: Show error "Cannot import files while recording"
   Result: Continue recording, ignore drop
   ```

3. **Multiple files**
   ```
   User drops 3 files
   Action: Show warning "Processing first file: audio1.wav"
   Result: Process only first valid file
   ```

4. **Invalid file path**
   ```
   File doesn't exist or is inaccessible
   Action: Show error "Error processing dropped files"
   Result: No processing, ready for next drop
   ```

## Next Phase Integration

### To complete the transcription functionality:

```python
def transcribe_imported_file(self, file_path):
    """
    Full implementation will:

    1. Validate audio file format
    2. Convert if necessary (using pydub)
    3. Call transcription_engine.transcribe(file_path)
    4. Update UI with results
    5. Save to history if auto-save enabled
    6. Enable copy/export buttons
    """

    # Use existing transcription engine
    result = self.transcription_engine.transcribe(
        file_path,
        use_vad=self.settings_manager.get_setting("use_vad", True)
    )

    # Update UI with transcription
    self.current_transcription = result['text']
    # ... rest of implementation
```

## Performance Considerations

### Thread Safety
- File processing runs in background thread
- UI updates use `self.after()` for thread-safe execution
- No blocking operations on main UI thread

### Memory Management
- Overlay created once during initialization
- Shown/hidden using place_forget() (no recreation)
- File paths processed and released immediately

### User Experience
- Instant overlay feedback (no delay)
- Smooth show/hide transitions
- Clear status messages throughout process
- Non-blocking UI during file processing
