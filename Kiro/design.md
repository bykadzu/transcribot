# Design Document

## Overview

WisperFlow Local is a desktop application built with Python and CustomTkinter that provides privacy-focused, local audio transcription. The system consists of four main layers:

1. **UI Layer (CustomTkinter)**: Handles user interface, navigation, and visual feedback
2. **Audio Processing Layer**: Manages microphone input and audio recording
3. **AI Transcription Layer**: Processes audio using OpenAI's Whisper model
4. **Data Management Layer**: Handles settings persistence and history storage

The application follows a modular architecture where each component has clear responsibilities and communicates through well-defined interfaces. All processing happens locally with no external API calls, ensuring complete data privacy.

## Architecture

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "UI Layer - CustomTkinter"
        A[Main Window] --> B[Record Panel]
        A --> C[History Panel]
        A --> D[Settings Panel]
        A --> E[Sidebar Navigation]
    end
    
    subgraph "Application Core"
        F[WisperFlowApp] --> G[Event Handlers]
        F --> H[State Management]
        F --> I[UI Updates]
    end
    
    subgraph "Processing Modules"
        J[AudioRecorder] --> K[SoundDevice]
        L[TranscriptionEngine] --> M[Whisper Model]
        N[HistoryManager] --> O[JSON Storage]
        P[SettingsManager] --> Q[JSON Storage]
    end
    
    subgraph "System Resources"
        R[Microphone Hardware]
        S[File System]
        T[Clipboard]
    end
    
    B --> F
    C --> F
    D --> F
    F --> J
    F --> L
    F --> N
    F --> P
    K --> R
    J --> S
    L --> S
    N --> S
    P --> S
    F --> T
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant App
    participant Recorder
    participant Engine
    participant History
    participant FS as File System
    
    User->>UI: Click Record Button
    UI->>App: toggle_recording()
    App->>Recorder: start_recording()
    Recorder->>FS: Create temp WAV file
    
    Note over Recorder: Recording audio...
    
    User->>UI: Click Stop Button
    UI->>App: toggle_recording()
    App->>Recorder: stop_recording()
    Recorder->>FS: Save audio file
    Recorder-->>App: Return file path
    
    App->>Engine: transcribe(audio_file)
    Engine->>FS: Load audio
    Engine->>Engine: Process with Whisper
    Engine-->>App: Return transcript
    
    App->>UI: Update transcription display
    App->>History: add_entry() [if autosave]
    History->>FS: Save to history.json
    App->>FS: Delete temp audio file
```

## Components and Interfaces

### 1. WisperFlowApp (main.py)

**Responsibilities:**
- Main application window and lifecycle management
- UI component creation and layout
- Event handling and user interactions
- Coordination between all modules
- State management (recording, transcription)

**Key Methods:**

```python
class WisperFlowApp(ctk.CTk):
    # Initialization
    __init__()
    create_ui()
    
    # Panel creation
    create_sidebar()
    create_record_panel()
    create_history_panel()
    create_settings_panel()
    
    # Navigation
    show_panel(panel_name)
    
    # Recording control
    toggle_recording()
    start_recording()
    stop_recording()
    on_keyboard_press(event)
    on_keyboard_release(event)
    
    # Transcription
    transcribe_audio(audio_file)
    
    # Actions
    copy_to_clipboard()
    export_transcription()
    clear_transcription()
    
    # History
    refresh_history()
    create_history_item(entry)
    
    # Settings callbacks
    on_language_change(value)
    on_model_change(value)
    on_device_change(value)
    on_samplerate_change(value)
    on_format_change(value)
    on_autosave_change()
    on_timestamp_change()
    
    # UI updates
    update_timer()
    update_word_count()
    update_device_indicator()
    show_action_feedback(message, color)
    show_error(message)
    reset_recording_ui()
    
    # Cleanup
    on_closing()
```

**UI Structure:**
- **Sidebar (250px)**: Navigation buttons, device indicator, version info
- **Main Content Area**: Switchable panels (Record, History, Settings)
- **Status Indicators**: Real-time feedback on application state

### 2. AudioRecorder (audio_recorder.py)

**Responsibilities:**
- Enumerate available audio input devices
- Capture audio from selected microphone
- Buffer audio data in memory
- Save recordings as WAV files
- Manage audio stream lifecycle

**Key Methods:**

```python
class AudioRecorder:
    def __init__(self, settings_manager)
    
    # Device management
    def get_input_devices() -> List[Dict]
    def get_device_id() -> Optional[int]
    
    # Recording control
    def start_recording() -> bool
    def stop_recording() -> Optional[str]
    def audio_callback(indata, frames, time, status)
    
    # Cleanup
    def cleanup()
```

**Audio Specifications:**
- **Format**: WAV (PCM)
- **Channels**: Mono (1 channel)
- **Sample Rate**: Configurable (16000-48000 Hz)
- **Bit Depth**: 16-bit (int16)
- **Storage**: Temporary directory during recording

**Implementation Details:**
- Uses `sounddevice` for cross-platform audio capture
- Buffers audio chunks in memory as numpy arrays
- Converts float32 to int16 for WAV file compatibility
- Generates timestamped filenames for temporary files


### 3. TranscriptionEngine (transcription_engine.py)

**Responsibilities:**
- Load and manage Whisper models
- Transcribe audio files to text
- Handle language selection and auto-detection
- Manage model caching and reloading

**Key Methods:**

```python
class TranscriptionEngine:
    def __init__(self, settings_manager)
    
    # Model management
    def load_model() -> bool
    def get_language_code(language_name) -> Optional[str]
    
    # Transcription
    def transcribe(audio_file) -> Optional[Dict]
```

**Whisper Model Options:**

| Model | Parameters | Size | Speed | Accuracy |
|-------|-----------|------|-------|----------|
| base | 74M | ~140MB | Fast | Good (85-88%) |
| small | 244M | ~460MB | Medium | Better (90-92%) |
| medium | 769M | ~1.5GB | Slow | Great (93-95%) |
| large | 1550M | ~2.9GB | Very Slow | Best (95-97%) |

**Language Support:**
- English, Spanish, French, German, Italian, Portuguese, Chinese, Japanese
- Auto-detect mode for automatic language identification
- Language codes mapped to Whisper's ISO 639-1 format

**Processing Flow:**
1. Load audio file from disk
2. Pass to Whisper model with language parameter
3. Receive transcription result with text and metadata
4. Delete temporary audio file
5. Return result to application

### 4. HistoryManager (history_manager.py)

**Responsibilities:**
- Store transcription history in JSON format
- Load and retrieve historical entries
- Delete individual entries or clear all history
- Format timestamps and durations

**Key Methods:**

```python
class HistoryManager:
    def __init__()
    
    # Data management
    def load_history() -> List[Dict]
    def save_history() -> bool
    
    # Entry operations
    def add_entry(text, duration, language) -> Optional[Dict]
    def get_entries(limit=None) -> List[Dict]
    def delete_entry(entry_id) -> bool
    def clear_history() -> bool
    
    # Utilities
    def format_duration(seconds) -> str
```

**History Entry Structure:**

```python
{
    "id": "uuid-string",
    "text": "Transcription text content...",
    "timestamp": "2025-10-06 14:30:00",
    "duration": "2m 30s",
    "language": "English"
}
```

**Storage:**
- File: `data/history.json`
- Format: JSON array of entry objects
- Encoding: UTF-8 for international character support
- Order: Newest entries first (prepended to array)

### 5. SettingsManager (settings_manager.py)

**Responsibilities:**
- Load and save user settings
- Provide default configuration values
- Persist settings changes immediately
- Validate setting values

**Key Methods:**

```python
class SettingsManager:
    def __init__()

    # Settings management
    def load_settings() -> Dict
    def save_settings() -> bool
    def get_default_settings() -> Dict

    # Individual settings
    def get_setting(key, default=None) -> Any
    def set_setting(key, value) -> bool
    def reset_settings() -> bool
```

**Settings Schema:**

```python
{
    "language": "English",           # Transcription language
    "model": "base",                 # Whisper model size
    "autosave": True,                # Auto-save to history
    "audio_device": "Default",       # Microphone device name
    "sample_rate": 16000,            # Audio sample rate (Hz)
    "export_format": "Text (.txt)",  # Default export format
    "include_timestamps": True,      # Include timestamps in exports
    "start_minimized": False,        # Start minimized to tray
    "global_hotkey": "ctrl+shift+r", # Global recording hotkey
    "minimize_to_tray": True,        # Minimize to tray instead of taskbar
    "show_notifications": True       # Show system notifications
}
```

**Storage:**
- File: `data/settings.json`
- Format: JSON object
- Encoding: UTF-8
- Persistence: Immediate on change

### 6. TrayManager (tray_manager.py) - NEW

**Responsibilities:**
- Create and manage system tray icon
- Handle tray menu interactions
- Show/hide main window
- Display notifications
- Manage application lifecycle from tray

**Key Methods:**

```python
class TrayManager:
    def __init__(self, app_instance, settings_manager)

    # Tray lifecycle
    def create_tray_icon()
    def start_tray()
    def stop_tray()

    # Window management
    def show_window()
    def hide_window()
    def toggle_window()

    # Menu handlers
    def on_show_window()
    def on_start_recording()
    def on_open_settings()
    def on_exit()

    # Notifications
    def show_notification(title, message, duration=3)
    def show_recording_notification()
    def show_transcription_notification(preview_text)

    # Icon management
    def update_icon_state(is_recording: bool)
```

**Tray Menu Structure:**

```
┌─────────────────────────────┐
│ 🎙️ WisperFlow              │
├─────────────────────────────┤
│ 👁️  Show Window             │
│ 🎤 Start Recording          │
│ ⚙️  Settings                │
├─────────────────────────────┤
│ 🚪 Exit                     │
└─────────────────────────────┘
```

**Icon States:**
- **Idle**: Standard microphone icon (gray)
- **Recording**: Animated or red microphone icon
- **Processing**: Loading/spinner overlay

**Implementation Details:**
- Uses `pystray` library for system tray integration
- Icon created from PIL Image with app logo
- Runs in separate thread to avoid blocking main UI
- Communicates with main app through callbacks

### 7. HotkeyManager (hotkey_manager.py) - NEW

**Responsibilities:**
- Register global keyboard shortcuts
- Listen for hotkey presses across entire system
- Trigger recording actions from any window
- Prevent conflicts with other applications

**Key Methods:**

```python
class HotkeyManager:
    def __init__(self, app_instance, settings_manager)

    # Hotkey management
    def register_hotkey(hotkey_string: str, callback)
    def unregister_hotkey(hotkey_string: str)
    def update_hotkey(old_hotkey: str, new_hotkey: str)

    # Lifecycle
    def start_listening()
    def stop_listening()

    # Callbacks
    def on_global_record_toggle()
    def on_global_show_window()
```

**Hotkey Format:**
- Format: `"modifier+modifier+key"` (e.g., `"ctrl+shift+r"`)
- Supported modifiers: `ctrl`, `alt`, `shift`, `win`
- Supported keys: All alphanumeric, function keys, special keys

**Default Hotkeys:**
- `Ctrl+Shift+R`: Toggle recording (start/stop)
- `Ctrl+Shift+W`: Show/hide main window

**Implementation Details:**
- Uses `keyboard` library for global hotkey detection
- Requires administrator privileges on Windows
- Validates hotkey strings before registration
- Gracefully handles conflicts with system shortcuts
- Can be disabled in settings if not needed

### Background Mode Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant Hotkey as HotkeyManager
    participant Tray as TrayManager
    participant App as WisperFlowApp
    participant Recorder
    participant Engine

    Note over User,Engine: Background Recording Flow

    User->>Hotkey: Press Ctrl+Shift+R (globally)
    Hotkey->>App: on_global_record_toggle()
    App->>Recorder: start_recording()
    App->>Tray: show_recording_notification()
    Tray->>User: Display "Recording started..."

    Note over Recorder: Recording audio in background...

    User->>Hotkey: Press Ctrl+Shift+R again
    Hotkey->>App: on_global_record_toggle()
    App->>Recorder: stop_recording()
    App->>Tray: show_notification("Processing...")

    Recorder-->>App: Return audio file path
    App->>Engine: transcribe(audio_file)
    Engine-->>App: Return transcription

    App->>Tray: show_transcription_notification(preview)
    Tray->>User: Display notification with preview

    User->>Tray: Click notification
    Tray->>App: show_window()
    App->>User: Display full transcription
```

### Tray and Hotkey Architecture Diagram

```mermaid
graph TB
    subgraph "Main Application"
        App[WisperFlowApp]
        Recorder[AudioRecorder]
        Engine[TranscriptionEngine]
    end

    subgraph "Background Services"
        Tray[TrayManager<br/>pystray thread]
        Hotkey[HotkeyManager<br/>keyboard listener]
    end

    subgraph "System Integration"
        SysTray[System Tray]
        Notif[Windows Notifications]
        GlobalHook[Global Keyboard Hook]
    end

    App --> Tray
    App --> Hotkey
    Tray --> SysTray
    Tray --> Notif
    Hotkey --> GlobalHook

    Tray -.->|callbacks| App
    Hotkey -.->|callbacks| App

    App --> Recorder
    App --> Engine
```

## Data Models

### Transcription Entry Model

```python
class TranscriptionEntry:
    id: str                    # UUID v4
    text: str                  # Full transcription text
    timestamp: str             # "YYYY-MM-DD HH:MM:SS"
    duration: str              # Formatted duration (e.g., "2m 30s")
    language: str              # Language name (e.g., "English")
```

### Audio Recording Model

```python
class AudioRecording:
    sample_rate: int           # Hz (16000-48000)
    channels: int              # Always 1 (mono)
    dtype: str                 # "float32" during capture, "int16" in file
    data: np.ndarray          # Audio samples
    filepath: str              # Temporary WAV file path
```

### Settings Model

```python
class Settings:
    language: str              # Transcription language
    model: str                 # Whisper model ("base", "small", "medium", "large")
    autosave: bool            # Auto-save transcriptions
    audio_device: str         # Device name or "Default"
    sample_rate: int          # Audio sample rate
    export_format: str        # Export file format
    include_timestamps: bool  # Include timestamps in exports
```

### Whisper Result Model

```python
class WhisperResult:
    text: str                  # Transcribed text
    segments: List[Dict]       # Timestamped segments
    language: str              # Detected/specified language
```

## Error Handling

### Error Categories and Strategies

**1. Microphone Access Errors**
- **Detection**: Catch exceptions during `start_recording()`
- **Recovery**: Display error dialog with permission instructions
- **User Guidance**: 
  - Check microphone is connected
  - Verify device selected in Settings
  - Check Windows privacy settings
  - Ensure microphone permissions granted

**2. Audio Recording Errors**
- **Detection**: Monitor audio callback status and stream errors
- **Recovery**: Stop recording gracefully, clean up resources
- **User Guidance**: 
  - Try different audio device
  - Reduce sample rate
  - Check for device conflicts

**3. Whisper Model Loading Errors**
- **Detection**: Catch exceptions during `load_model()`
- **Recovery**: Retry with base model, display error message
- **User Guidance**:
  - Check internet connection (first download)
  - Ensure sufficient disk space (~2-5GB)
  - Verify sufficient RAM (4GB+ recommended)

**4. Transcription Errors**
- **Detection**: Catch exceptions during `transcribe()`
- **Recovery**: Display error, allow retry, preserve audio file temporarily
- **User Guidance**:
  - Try smaller model
  - Check audio file integrity
  - Ensure sufficient RAM

**5. File System Errors**
- **Detection**: Catch I/O exceptions during save/load operations
- **Recovery**: Display error, attempt alternative paths
- **User Guidance**:
  - Check disk space
  - Verify write permissions
  - Check file path validity

**6. Export Errors**
- **Detection**: Catch exceptions during file export
- **Recovery**: Retry once, offer clipboard copy as fallback
- **User Guidance**:
  - Check export directory exists
  - Verify write permissions
  - Ensure valid filename

### Error Display Strategy

```python
def show_error(message: str):
    """Display error dialog with user-friendly message"""
    # Use CTkMessagebox or similar for modal error display
    # Include:
    # - Clear error description
    # - Possible causes
    # - Suggested actions
    # - Option to view detailed logs
```

### Logging Strategy

```python
# Console logging for development
print(f"INFO: {message}")
print(f"ERROR: {error_message}")
print(f"DEBUG: {debug_info}")

# Future: File-based logging
# - Log file: logs/wisperflow.log
# - Rotation: Daily or size-based
# - Levels: DEBUG, INFO, WARNING, ERROR
```


## Testing Strategy

### Unit Testing

**AudioRecorder Tests:**
- Test device enumeration
- Test recording start/stop
- Test audio callback handling
- Test WAV file creation
- Test cleanup on errors

**TranscriptionEngine Tests:**
- Test model loading
- Test language code mapping
- Test transcription with sample audio files
- Test error handling for invalid files
- Test model switching

**HistoryManager Tests:**
- Test entry creation
- Test entry retrieval
- Test entry deletion
- Test history persistence
- Test duration formatting

**SettingsManager Tests:**
- Test default settings
- Test setting get/set operations
- Test settings persistence
- Test reset functionality

### Integration Testing

**Recording to Transcription Flow:**
- Test complete cycle from record to transcription
- Test with different audio devices
- Test with different sample rates
- Test with different languages
- Test error recovery

**History Management Flow:**
- Test auto-save functionality
- Test manual save
- Test history display
- Test entry deletion
- Test persistence across app restarts

**Settings Application:**
- Test settings changes take effect
- Test model reloading on change
- Test device switching
- Test export format changes

### Manual Testing Scenarios

**1. Basic Recording:**
- Record 10-second audio
- Verify transcription accuracy
- Check word count
- Test copy to clipboard
- Test export to file

**2. Different Audio Devices:**
- Test with built-in microphone
- Test with USB microphone
- Test with Bluetooth headset
- Verify device switching

**3. Language Testing:**
- Test English transcription
- Test Spanish transcription
- Test auto-detect mode
- Verify Unicode handling

**4. Model Comparison:**
- Compare base vs. small model accuracy
- Measure processing time differences
- Test with technical jargon
- Test with accents

**5. History Management:**
- Create multiple entries
- View history
- Delete entries
- Clear all history
- Verify persistence

**6. Export Formats:**
- Export as TXT
- Export as MD
- Export as JSON
- Verify file contents
- Test with/without timestamps

## Performance Optimization

### 1. Model Caching
- Load Whisper model once on first use
- Keep model in memory between transcriptions
- Only reload when model size changes
- Reduces transcription startup time

### 2. Audio Buffering
- Use efficient numpy arrays for audio data
- Stream audio directly to memory
- Minimize disk I/O during recording
- Clear buffer after successful transcription

### 3. UI Responsiveness
- Run transcription in separate thread
- Update UI with progress indicators
- Use threading for long-running operations
- Prevent UI freezing during processing

### 4. File Management
- Delete temporary audio files immediately after transcription
- Use system temp directory for recordings
- Clean up on application exit
- Limit history size (optional future feature)

### 5. Memory Management
- Release audio buffers after use
- Close audio streams properly
- Unload unused resources
- Monitor memory usage with large models

## Security Considerations

### 1. Data Privacy
- All processing happens locally
- No network requests after model download
- No telemetry or analytics
- User data never leaves the computer

### 2. File System Security
- Store data in application directory
- Use appropriate file permissions
- Validate file paths before operations
- Sanitize filenames for exports

### 3. Input Validation
- Validate settings before saving
- Check audio device availability
- Verify file paths exist
- Handle malformed JSON gracefully

### 4. Resource Protection
- Limit audio buffer size
- Prevent excessive disk usage
- Handle out-of-memory conditions
- Clean up resources on errors

## Deployment and Distribution

### Build Configuration

**Platform**: Windows 11 (primary), Windows 10 (compatible)

**Python Version**: 3.8+

**Distribution Method**: 
- Source code with requirements.txt
- Batch launcher script
- Future: PyInstaller executable

### Installation Requirements

**System Requirements:**
- OS: Windows 10/11 64-bit
- Python: 3.8 or higher
- RAM: 4GB minimum, 8GB recommended
- Storage: 2-5GB for Whisper models
- Microphone: Any audio input device

**Dependencies:**
- CustomTkinter for UI
- SoundDevice for audio
- OpenAI Whisper for transcription
- PyTorch for ML backend
- NumPy for array operations

### First-Run Experience

**Initial Setup:**
1. User installs Python and dependencies
2. User runs application for first time
3. Application creates data directory
4. Default settings are initialized
5. User selects audio device
6. On first transcription, base model downloads automatically

### Update Strategy

**Current**: Manual updates via Git pull or download
**Future**: 
- Auto-update checker
- In-app update notifications
- Changelog display

## System Tray Implementation Notes

### Dependencies to Add

```python
# requirements.txt additions
pystray>=0.19.4        # System tray icon support
keyboard>=0.13.5       # Global hotkey detection
plyer>=2.1.0          # Cross-platform notifications (alternative to win10toast)
```

### Icon Assets Required

**System Tray Icons:**
- `assets/icon_idle.png` - 64x64px, gray microphone (idle state)
- `assets/icon_recording.png` - 64x64px, red microphone (recording state)
- `assets/icon_processing.png` - 64x64px, yellow/orange microphone (processing)

**Icon Creation:**
```python
from PIL import Image, ImageDraw

def create_tray_icon(color):
    """Create a simple microphone icon for system tray"""
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Draw microphone shape
    draw.ellipse([20, 10, 44, 40], fill=color)  # Mic head
    draw.rectangle([28, 40, 36, 55], fill=color)  # Mic handle
    draw.rectangle([20, 55, 44, 60], fill=color)  # Mic base
    return img
```

### Settings UI Updates

**New Settings Section: "Background Mode"**

```python
# In Settings Panel
background_frame = ctk.CTkFrame(settings_panel)

# Start minimized checkbox
start_minimized_check = ctk.CTkCheckBox(
    background_frame,
    text="Start minimized to tray",
    command=on_start_minimized_change
)

# Minimize to tray checkbox
minimize_to_tray_check = ctk.CTkCheckBox(
    background_frame,
    text="Minimize to tray instead of taskbar",
    command=on_minimize_behavior_change
)

# Show notifications checkbox
show_notifications_check = ctk.CTkCheckBox(
    background_frame,
    text="Show notifications for recording and transcription",
    command=on_notifications_change
)

# Global hotkey configuration
hotkey_label = ctk.CTkLabel(background_frame, text="Global recording hotkey:")
hotkey_entry = ctk.CTkEntry(
    background_frame,
    placeholder_text="ctrl+shift+r"
)
hotkey_button = ctk.CTkButton(
    background_frame,
    text="Set Hotkey",
    command=set_global_hotkey
)
```

### Threading Considerations

**Main Thread:**
- UI updates
- Window management
- Settings changes

**Tray Thread:**
- System tray icon
- Menu handling
- Icon updates

**Hotkey Thread:**
- Global keyboard listening
- Hotkey detection
- Callback triggering

**Transcription Thread:**
- Audio processing
- Whisper inference
- File operations

### Security and Permissions

**Windows Requirements:**
- Administrator privileges for global hotkeys (keyboard library)
- Microphone permissions (already required)
- No additional firewall rules needed (local only)

**User Consent:**
- Show dialog on first run explaining global hotkey permissions
- Allow user to decline and use app without global hotkeys
- Provide option to enable/disable in settings

## Future Enhancements

### Phase 2 Features (Mostly Complete)
- ✅ Real-time transcription display during recording
- ✅ Import audio files for transcription
- ✅ Batch processing multiple files
- ✅ Custom vocabulary/dictionary
- ✅ Speaker diarization
- ✅ Timestamp markers in transcription

### Phase 3 Features (Mostly Complete)
- ✅ Post-editing interface with corrections
- ✅ Search functionality in history
- ✅ Export to more formats (DOCX, PDF, SRT, VTT)
- ❌ Cloud sync option (conflicts with privacy-first design)
- 🔄 Multiple transcription profiles (planned)
- 🔄 Keyboard shortcuts customization (in progress with global hotkeys)

### Technical Improvements (In Progress)
- ✅ Package as standalone executable (PyInstaller)
- ✅ Add comprehensive logging system
- 🔄 Implement automated tests (planned)
- ❌ Add performance profiling (developer tool, not user-facing)
- 🔄 Optimize memory usage for large models (as needed)
- 🔄 GPU acceleration support (CUDA) (as needed)

### UI Enhancements (Mostly Complete)
- ✅ Dark/light theme toggle
- ✅ Customizable color schemes
- ✅ Resizable panels
- ✅ Drag-and-drop audio file import
- ❌ Waveform visualization (low value, high complexity)
- ❌ Real-time audio level meter (already works reliably)

## Architecture Decisions

### Why CustomTkinter?
- Modern, themed UI out of the box
- Cross-platform compatibility
- Active development and community
- Easy to learn and use
- Good performance for desktop apps

### Why Local Processing?
- Complete data privacy
- No API costs
- Works offline
- Faster for short recordings
- User owns their data

### Why Whisper?
- State-of-the-art accuracy
- Multi-language support
- Open source and free
- Active development
- Good documentation

### Why JSON for Storage?
- Human-readable format
- Easy to debug and edit
- No database setup required
- Portable across systems
- Simple backup and restore

### Why Modular Architecture?
- Easy to test individual components
- Clear separation of concerns
- Easier to maintain and extend
- Reusable components
- Better code organization
