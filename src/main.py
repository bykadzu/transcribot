"""
WisperFlow Local - Main Application
A privacy-focused desktop transcription application using OpenAI Whisper
"""

import customtkinter as ctk
import threading
import os
import sys
from datetime import datetime
from tkinterdnd2 import DND_FILES, TkinterDnD
from tkinter import filedialog

# Add src directory to path
sys.path.append(os.path.dirname(__file__))

from audio_recorder import AudioRecorder
from transcription_engine import TranscriptionEngine
from history_manager import HistoryManager
from settings_manager import SettingsManager
from dictionary_manager import DictionaryManager
from correction_manager import CorrectionManager
from speaker_diarization import SpeakerDiarization
from theme_manager import ThemeManager
from help_manager import HelpManager, HelpDialog, add_tooltip
from logging_manager import get_logging_manager, get_logger
from log_viewer import LogViewerDialog
from tray_manager import TrayManager
from hotkey_manager import HotkeyManager
from platform_utils import (
    is_macos, is_windows, is_linux, 
    get_platform_specific_settings,
    setup_macos_permissions,
    print_platform_info
)

# Appearance mode and color theme will be set by ThemeManager


class WisperFlowApp(ctk.CTk, TkinterDnD.DnDWrapper):
    """
    Main application class with drag-and-drop support.
    Inherits from CustomTkinter CTk and uses DnDWrapper for drag-and-drop functionality.
    """
    def __init__(self):
        # Initialize CustomTkinter first
        super().__init__()

        # Initialize TkinterDnD support using DnDWrapper
        self.TkdndVersion = TkinterDnD._require(self)
        
        # Configure window
        self.title("WisperFlow Local")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Initialize logging first
        self.logging_manager = get_logging_manager()
        self.logger = get_logger("Main")
        self.logger.info("Initializing WisperFlow Local application")
        
        # Platform-specific initialization
        if is_macos():
            self.logger.info("Running on macOS - applying platform-specific settings")
            setup_macos_permissions()
        elif is_windows():
            self.logger.info("Running on Windows")
        elif is_linux():
            self.logger.info("Running on Linux")
        
        # Print platform info for debugging
        print_platform_info()
        
        # Initialize managers
        self.settings_manager = SettingsManager()
        self.theme_manager = ThemeManager(self.settings_manager)
        self.history_manager = HistoryManager()
        self.dictionary_manager = DictionaryManager()
        self.correction_manager = CorrectionManager()
        self.audio_recorder = AudioRecorder(self.settings_manager)
        self.transcription_engine = TranscriptionEngine(self.settings_manager, self.dictionary_manager)
        self.help_manager = HelpManager()
        self.tray_manager = TrayManager(self, self.settings_manager, self.logger)
        self.hotkey_manager = HotkeyManager(self, self.settings_manager, self.logger)

        self.logger.info("All managers initialized successfully")
        
        # State variables
        self.is_recording = False
        self.current_transcription = ""
        self.current_segments = []  # Store timestamped segments for subtitle export
        self.recording_start_time = None
        self.is_key_held = False  # Track if shortcut key is being held
        self.streaming_enabled = True  # Enable streaming transcription by default
        self.partial_transcription = ""  # Store partial streaming results
        self.is_dragging_over = False  # Track if files are being dragged over the window
        
        # Speaker diarization state
        self.speaker_segments = []  # Store speaker diarization results
        self.speaker_colors = {}  # Map speaker IDs to colors for UI display
        
        # Batch processing state
        self.is_batch_processing = False
        self.batch_files = []
        self.batch_current_index = 0
        self.batch_results = []

        # Supported audio file extensions
        self.SUPPORTED_AUDIO_FORMATS = {'.wav', '.mp3', '.m4a', '.flac', '.ogg', '.wma', '.aac'}
        
        # Create UI
        self.create_ui()

        # Start system tray icon
        self.after(200, self.tray_manager.start_tray)
        self.logger.info("System tray initialization scheduled")

        # Start global hotkey listener
        self.after(300, self.hotkey_manager.start_listening)
        self.logger.info("Global hotkey initialization scheduled")

        # Bind local keyboard shortcuts based on recording mode
        self.update_local_hotkey_bindings()

        # Bind F1 for help
        self.bind("<F1>", self.open_help)

        # Protocol for window close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_ui(self):
        """Create the main user interface"""
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.create_main_content()
        
        # Show record panel by default
        self.show_panel("record")
        
    def create_sidebar(self):
        """Create the sidebar with navigation"""
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)
        
        # Logo/Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="🎙️ WisperFlow Local",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))
        
        # Navigation buttons
        self.nav_buttons = {}
        nav_items = [
            ("record", "🎤 Record", 1),
            ("history", "📜 History", 2),
            ("dictionary", "📖 Dictionary", 3),
            ("edit", "✏️ Edit", 4),
            ("settings", "⚙️ Settings", 5),
            ("help", "❓ Help", 6)
        ]
        
        for key, text, row in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                command=lambda k=key: self.show_panel(k),
                height=45,
                font=ctk.CTkFont(size=14),
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w"
            )
            btn.grid(row=row, column=0, padx=20, pady=5, sticky="ew")
            self.nav_buttons[key] = btn
        
        # Current device indicator
        self.device_label = ctk.CTkLabel(
            self.sidebar,
            text="",
            font=ctk.CTkFont(size=10),
            text_color="#b0b0b0",
            wraplength=210,
            justify="left"
        )
        self.device_label.grid(row=9, column=0, padx=20, pady=(10, 5), sticky="w")
        self.update_device_indicator()

        # Version info at bottom
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text="Version 1.0.0\nPrivacy-First Transcription",
            font=ctk.CTkFont(size=10),
            text_color="#b0b0b0"
        )
        self.version_label.grid(row=10, column=0, padx=20, pady=20)
        
    def create_main_content(self):
        """Create the main content area"""
        self.main_content = ctk.CTkFrame(self, corner_radius=0)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
        
        # Create all panels
        self.create_record_panel()
        self.create_history_panel()
        self.create_dictionary_panel()
        self.create_edit_panel()
        self.create_settings_panel()
        self.create_help_panel()
        
    def create_record_panel(self):
        """Create the recording panel with drag-and-drop support"""
        self.record_panel = ctk.CTkFrame(self.main_content)

        # Setup drag-and-drop for the record panel
        self.setup_drag_and_drop()

        # Create drag overlay (hidden by default)
        self.create_drag_overlay()

        # Header
        header_frame = ctk.CTkFrame(self.record_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Audio Transcription",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")
        
        self.status_label = ctk.CTkLabel(
            header_frame,
            text="● Ready to Record",
            font=ctk.CTkFont(size=14),
            text_color="#4ade80"
        )
        self.status_label.pack(side="right")
        
        # Subtitle with drag-and-drop hint
        subtitle = ctk.CTkLabel(
            self.record_panel,
            text="Click the microphone button to start recording, drag audio files here, or import from file browser",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.pack(padx=20, pady=(0, 20))
        
        # Recording button container
        recording_container = ctk.CTkFrame(self.record_panel, fg_color="transparent")
        recording_container.pack(pady=30)
        
        # Main record button
        self.record_button = ctk.CTkButton(
            recording_container,
            text="🎤",
            width=120,
            height=120,
            corner_radius=60,
            font=ctk.CTkFont(size=48),
            command=self.toggle_recording,
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        self.record_button.pack()
        recording_mode = self.settings_manager.get_setting("recording_mode", "toggle")
        tooltip_text = "Click to start/stop recording\n"
        if recording_mode == "hold":
            tooltip_text += "Or hold Ctrl+Space to record"
        else:
            tooltip_text += "Or press Ctrl+Space to toggle"
        add_tooltip(self.record_button, tooltip_text)
        
        self.record_status_label = ctk.CTkLabel(
            recording_container,
            text="Click to start recording",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.record_status_label.pack(pady=10)
        
        self.timer_label = ctk.CTkLabel(
            recording_container,
            text="00:00",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        self.timer_label.pack()

        # Keyboard shortcut hint (dynamic based on mode)
        recording_mode = self.settings_manager.get_setting("recording_mode", "toggle")
        hint_text = "⌨️ Press Ctrl+Space to toggle" if recording_mode == "toggle" else "⌨️ Hold Ctrl+Space to record"
        self.shortcut_hint_label = ctk.CTkLabel(
            recording_container,
            text=hint_text,
            font=ctk.CTkFont(size=12),
            text_color="#b0b0b0"
        )
        self.shortcut_hint_label.pack(pady=(10, 0))
        
        # Transcription area
        transcription_frame = ctk.CTkFrame(self.record_panel)
        transcription_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Transcription header with word count
        trans_header_frame = ctk.CTkFrame(transcription_frame, fg_color="transparent")
        trans_header_frame.pack(fill="x", padx=10, pady=(10, 5))

        transcription_label = ctk.CTkLabel(
            trans_header_frame,
            text="Transcription",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        transcription_label.pack(side="left")

        self.word_count_label = ctk.CTkLabel(
            trans_header_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        self.word_count_label.pack(side="right")
        
        self.transcription_text = ctk.CTkTextbox(
            transcription_frame,
            font=ctk.CTkFont(size=13),
            wrap="word"
        )
        self.transcription_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.transcription_text.insert("1.0", "Your transcription will appear here...")
        self.transcription_text.configure(state="disabled")
        
        # Action buttons
        button_frame = ctk.CTkFrame(self.record_panel, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.copy_button = ctk.CTkButton(
            button_frame,
            text="📋 Copy",
            command=self.copy_to_clipboard,
            width=120,
            state="disabled"
        )
        self.copy_button.pack(side="left", padx=5)
        add_tooltip(self.copy_button, "Copy transcription to clipboard (Ctrl+C)")

        self.export_button = ctk.CTkButton(
            button_frame,
            text="💾 Export",
            command=self.export_transcription,
            width=120,
            state="disabled"
        )
        self.export_button.pack(side="left", padx=5)
        add_tooltip(self.export_button, "Export transcription to file\nSupports TXT, MD, JSON, DOCX, PDF, SRT, VTT")

        self.clear_button = ctk.CTkButton(
            button_frame,
            text="🗑️ Clear",
            command=self.clear_transcription,
            width=120,
            fg_color="gray",
            hover_color="darkgray",
            state="disabled"
        )
        self.clear_button.pack(side="left", padx=5)
        add_tooltip(self.clear_button, "Clear current transcription (Ctrl+E)")

        self.import_button = ctk.CTkButton(
            button_frame,
            text="📁 Import Audio",
            command=self.open_file_browser,
            width=140,
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        self.import_button.pack(side="right", padx=5)
        add_tooltip(self.import_button, "Import audio files for transcription\nOr drag and drop files onto the window")

        # Status feedback label
        self.action_status_label = ctk.CTkLabel(
            self.record_panel,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#4ade80"
        )
        self.action_status_label.pack(padx=20, pady=(0, 20))

    def setup_drag_and_drop(self):
        """
        Setup drag-and-drop event handlers for audio file import.
        Uses tkinterdnd2 library to handle drag-and-drop operations.
        """
        try:
            # Register the record panel as a drop target for files
            self.record_panel.drop_target_register(DND_FILES)

            # Bind drag-and-drop events
            # <<DragEnter>>: Triggered when dragged item enters the widget
            self.record_panel.dnd_bind('<<DragEnter>>', self.on_drag_enter)

            # <<DragLeave>>: Triggered when dragged item leaves the widget
            self.record_panel.dnd_bind('<<DragLeave>>', self.on_drag_leave)

            # <<Drop>>: Triggered when item is dropped on the widget
            self.record_panel.dnd_bind('<<Drop>>', self.on_file_drop)

            self.logger.info("Drag-and-drop support enabled")
        except Exception as e:
            self.logger.warning(f"Drag-and-drop initialization failed: {e}")
            self.logger.info("App will continue without drag-and-drop support. Use 'Import File' button instead.")

    def create_drag_overlay(self):
        """
        Create a visual overlay that appears when files are dragged over the window.
        This provides clear visual feedback to users that they can drop files here.
        """
        # Create overlay frame (initially hidden)
        self.drag_overlay = ctk.CTkFrame(
            self.record_panel,
            fg_color=("#8d64ec", "#7e44e1"),  # Purple color matching app theme
            corner_radius=10,
            border_width=3,
            border_color=("#a78bfa", "#9333ea")  # Lighter purple border
        )

        # Overlay content
        overlay_content = ctk.CTkFrame(
            self.drag_overlay,
            fg_color="transparent"
        )
        overlay_content.place(relx=0.5, rely=0.5, anchor="center")

        # Icon
        icon_label = ctk.CTkLabel(
            overlay_content,
            text="📁",
            font=ctk.CTkFont(size=64)
        )
        icon_label.pack(pady=(0, 10))

        # Text
        text_label = ctk.CTkLabel(
            overlay_content,
            text="Drop Audio Files Here",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="white"
        )
        text_label.pack(pady=5)

        # Supported formats
        formats_label = ctk.CTkLabel(
            overlay_content,
            text="Supported: WAV, MP3, M4A, FLAC, OGG, WMA, AAC",
            font=ctk.CTkFont(size=14),
            text_color=("#e9d5ff", "#ddd6fe")  # Light purple
        )
        formats_label.pack(pady=5)

        # Keep overlay hidden initially
        self.drag_overlay.place_forget()

    def on_drag_enter(self, event):
        """
        Handle drag enter event - show visual feedback when files are dragged over.

        Args:
            event: The drag event containing information about dragged items
        """
        if not self.is_recording:  # Only allow drops when not recording
            self.is_dragging_over = True
            self.show_drag_overlay()

    def on_drag_leave(self, event):
        """
        Handle drag leave event - hide visual feedback when files leave the drop zone.

        Args:
            event: The drag event
        """
        self.is_dragging_over = False
        self.hide_drag_overlay()

    def on_file_drop(self, event):
        """
        Handle file drop event - process dropped audio files.

        Args:
            event: The drop event containing file path(s)
        """
        # Hide overlay
        self.is_dragging_over = False
        self.hide_drag_overlay()

        # Check if we're currently recording
        if self.is_recording:
            self.show_action_feedback("Cannot import files while recording", "#ef4444")
            return

        try:
            # Get file paths from event
            # tkinterdnd2 returns paths as a string, potentially with curly braces
            file_paths = self.parse_dropped_files(event.data)

            if not file_paths:
                self.show_action_feedback("No valid files dropped", "#ef4444")
                return

            # Validate that files are audio files
            valid_files = []
            invalid_files = []

            for file_path in file_paths:
                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(file_path.lower())
                    if ext in self.SUPPORTED_AUDIO_FORMATS:
                        valid_files.append(file_path)
                    else:
                        invalid_files.append(os.path.basename(file_path))

            # Show feedback for invalid files
            if invalid_files:
                invalid_names = ", ".join(invalid_files[:3])  # Show first 3
                if len(invalid_files) > 3:
                    invalid_names += f" and {len(invalid_files) - 3} more"
                self.show_action_feedback(f"Unsupported format: {invalid_names}", "#ef4444")

            # Process valid files
            if valid_files:
                if len(valid_files) == 1:
                    # Single file - process immediately
                    self.process_dropped_audio_file(valid_files[0])
                else:
                    # Multiple files - use batch processing
                    self.process_batch_files(valid_files)

        except Exception as e:
            print(f"Error handling file drop: {e}")
            self.show_action_feedback(f"Error processing dropped files: {str(e)[:50]}", "#ef4444")

    def parse_dropped_files(self, data):
        """
        Parse file paths from drag-and-drop event data.
        tkinterdnd2 returns paths in various formats depending on the platform.

        Args:
            data: The raw data from the drop event

        Returns:
            List of file path strings
        """
        # Handle Windows/Unix path formats
        # Paths may be enclosed in curly braces and separated by spaces
        paths = []

        # Remove outer curly braces if present
        data = data.strip()
        if data.startswith('{') and data.endswith('}'):
            data = data[1:-1]

        # Split by spaces, but handle spaces in file names (enclosed in braces)
        current_path = ""
        in_braces = False

        for char in data:
            if char == '{':
                in_braces = True
            elif char == '}':
                in_braces = False
                if current_path:
                    paths.append(current_path.strip())
                    current_path = ""
            elif char == ' ' and not in_braces:
                if current_path:
                    paths.append(current_path.strip())
                    current_path = ""
            else:
                current_path += char

        # Add last path if any
        if current_path:
            paths.append(current_path.strip())

        # If no braces were used, just split by space
        if not paths and data:
            paths = [data]

        return paths

    def show_drag_overlay(self):
        """Show the drag-and-drop overlay with animation effect."""
        self.drag_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        # Lift overlay to top
        self.drag_overlay.lift()

    def hide_drag_overlay(self):
        """Hide the drag-and-drop overlay."""
        self.drag_overlay.place_forget()

    def get_audio_file_info(self, file_path):
        """
        Get information about an audio file.

        Args:
            file_path: Path to the audio file

        Returns:
            Dictionary with file info
        """
        from pathlib import Path

        file_info = {
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'size': 0,
            'size_str': '',
            'format': '',
            'duration_str': 'Unknown'
        }

        try:
            path = Path(file_path)
            file_info['size'] = path.stat().st_size
            file_info['format'] = path.suffix.upper().replace('.', '')

            # Format size
            size_bytes = file_info['size']
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size_bytes < 1024.0:
                    file_info['size_str'] = f"{size_bytes:.1f} {unit}"
                    break
                size_bytes /= 1024.0
            else:
                file_info['size_str'] = f"{size_bytes:.1f} TB"

            # Try to get duration using wave module for WAV files
            if path.suffix.lower() == '.wav':
                try:
                    import wave
                    with wave.open(file_path, 'rb') as wav_file:
                        frames = wav_file.getnframes()
                        rate = wav_file.getframerate()
                        duration = frames / float(rate)
                        minutes = int(duration // 60)
                        seconds = int(duration % 60)
                        file_info['duration_str'] = f"{minutes}:{seconds:02d}"
                except:
                    pass
        except Exception as e:
            print(f"Error getting file info: {e}")

        return file_info

    def show_import_confirmation_dialog(self, file_info):
        """
        Show confirmation dialog for file import.

        Args:
            file_info: Dictionary with file information

        Returns:
            True if user confirms, False otherwise
        """
        # Create dialog window
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm File Import")
        dialog.geometry("500x400")
        dialog.resizable(False, False)

        # Center on main window
        dialog.transient(self)
        dialog.grab_set()

        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text="Import Audio File for Transcription",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header_label.pack(pady=(20, 10))

        # File info frame
        info_frame = ctk.CTkFrame(dialog)
        info_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Display file information
        info_items = [
            ("📄 Filename:", file_info['filename']),
            ("📊 Format:", file_info['format']),
            ("💾 File Size:", file_info['size_str']),
            ("⏱️ Duration:", file_info['duration_str']),
        ]

        for i, (label, value) in enumerate(info_items):
            label_widget = ctk.CTkLabel(
                info_frame,
                text=label,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w"
            )
            label_widget.grid(row=i, column=0, sticky="w", padx=15, pady=10)

            value_widget = ctk.CTkLabel(
                info_frame,
                text=value,
                font=ctk.CTkFont(size=13),
                anchor="w",
                wraplength=300
            )
            value_widget.grid(row=i, column=1, sticky="w", padx=15, pady=10)

        # Warning for large files
        if file_info['size'] > 100 * 1024 * 1024:  # 100MB
            warning_label = ctk.CTkLabel(
                info_frame,
                text="⚠ Large file - transcription may take several minutes",
                text_color="#fbbf24",
                font=ctk.CTkFont(size=12)
            )
            warning_label.grid(row=len(info_items), column=0, columnspan=2, pady=15)

        # Info message
        info_label = ctk.CTkLabel(
            dialog,
            text="Click 'Transcribe' to start processing this audio file",
            font=ctk.CTkFont(size=12),
            text_color="#b0b0b0"
        )
        info_label.pack(pady=10)

        # Result variable
        result = {'confirmed': False}

        # Button frame
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(pady=20)

        def on_confirm():
            result['confirmed'] = True
            dialog.destroy()

        def on_cancel():
            result['confirmed'] = False
            dialog.destroy()

        # Transcribe button
        confirm_btn = ctk.CTkButton(
            button_frame,
            text="Transcribe",
            command=on_confirm,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        confirm_btn.pack(side="left", padx=10)

        # Cancel button
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=on_cancel,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="gray",
            hover_color="darkgray"
        )
        cancel_btn.pack(side="left", padx=10)

        # Wait for dialog to close
        self.wait_window(dialog)

        return result['confirmed']

    def open_file_browser(self):
        """
        Open a file browser dialog to select audio file(s) for import.
        Supports WAV, MP3, M4A, FLAC, OGG, WMA, and AAC formats.
        Allows multiple file selection for batch processing.
        """
        # Check if currently recording
        if self.is_recording:
            self.show_action_feedback("Cannot import files while recording", "#ef4444")
            return

        # Define file types for the dialog
        filetypes = [
            ("Audio Files", "*.wav *.mp3 *.m4a *.flac *.ogg *.wma *.aac"),
            ("WAV Files", "*.wav"),
            ("MP3 Files", "*.mp3"),
            ("M4A Files", "*.m4a"),
            ("FLAC Files", "*.flac"),
            ("OGG Files", "*.ogg"),
            ("WMA Files", "*.wma"),
            ("AAC Files", "*.aac"),
            ("All Files", "*.*")
        ]

        # Open file dialog with multiple selection enabled
        file_paths = filedialog.askopenfilenames(
            title="Select Audio File(s) to Transcribe",
            filetypes=filetypes,
            parent=self
        )

        # Check if user selected any files
        if not file_paths:
            # User cancelled the dialog
            return

        # Convert to list (askopenfilenames returns tuple)
        file_paths = list(file_paths)

        # Validate file formats
        valid_files = []
        invalid_files = []

        for file_path in file_paths:
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext in self.SUPPORTED_AUDIO_FORMATS:
                valid_files.append(file_path)
            else:
                invalid_files.append(os.path.basename(file_path))

        # Show feedback for invalid files
        if invalid_files:
            invalid_names = ", ".join(invalid_files[:3])
            if len(invalid_files) > 3:
                invalid_names += f" and {len(invalid_files) - 3} more"
            self.show_action_feedback(f"Skipped unsupported files: {invalid_names}", "#fbbf24")

        # Process valid files
        if not valid_files:
            self.show_action_feedback("No valid audio files selected", "#ef4444")
            return

        if len(valid_files) == 1:
            # Single file - use existing single file processing
            self.process_dropped_audio_file(valid_files[0])
        else:
            # Multiple files - use batch processing
            self.process_batch_files(valid_files)

    def process_dropped_audio_file(self, file_path):
        """
        Process a dropped audio file for transcription.

        Args:
            file_path: Absolute path to the audio file
        """
        print(f"Processing dropped audio file: {file_path}")

        # Get file information
        file_info = self.get_audio_file_info(file_path)

        # Show confirmation dialog
        if not self.show_import_confirmation_dialog(file_info):
            # User cancelled
            self.show_action_feedback("Import cancelled", "#fbbf24")
            return

        # Update UI to show processing
        self.status_label.configure(text="● Processing File", text_color="#fbbf24")
        self.show_action_feedback(f"Transcribing: {file_info['filename']}", "#4ade80")

        # Clear previous transcription
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", f"Transcribing audio file: {file_info['filename']}\n\nPlease wait, this may take a few moments...")
        self.transcription_text.configure(state="disabled")

        # Disable action buttons during transcription
        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")

        # Start transcription in separate thread
        threading.Thread(
            target=self.transcribe_imported_file,
            args=(file_path, file_info),
            daemon=True
        ).start()

    def transcribe_imported_file(self, file_path, file_info):
        """
        Transcribe an imported audio file using the transcription engine.

        Args:
            file_path: Path to the audio file to transcribe
            file_info: Dictionary with file information
        """
        try:
            # Use VAD setting from preferences
            use_vad = self.settings_manager.get_setting("use_vad", True)
            
            # Use speaker diarization settings
            use_diarization = self.settings_manager.get_setting("enable_diarization", False)
            num_speakers = self.settings_manager.get_setting("num_speakers", None)

            # Perform transcription
            result = self.transcription_engine.transcribe(
                file_path, 
                use_vad=use_vad,
                use_diarization=use_diarization,
                num_speakers=num_speakers
            )

            if result and 'text' in result:
                transcription_text = result['text'].strip()

                if transcription_text:
                    # Update UI with successful transcription (on main thread)
                    def update_success():
                        self.current_transcription = transcription_text
                        # Store segments for subtitle export and speaker data
                        self.current_segments = result.get('segments', [])
                        self.speaker_segments = result.get('speaker_segments', [])
                        
                        # Display transcription with speaker formatting if available
                        if use_diarization and self.speaker_segments:
                            self.display_speaker_transcript()
                        else:
                            # Regular display
                            self.transcription_text.configure(state="normal")
                            self.transcription_text.delete("1.0", "end")
                            self.transcription_text.insert("1.0", self.current_transcription)
                            self.transcription_text.configure(state="disabled")

                        # Update word count
                        self.update_word_count()

                        # Enable buttons
                        self.copy_button.configure(state="normal")
                        self.export_button.configure(state="normal")
                        self.clear_button.configure(state="normal")

                        # Reset status
                        self.status_label.configure(text="● Ready to Record", text_color="#4ade80")
                        
                        # Show feedback with speaker info if available
                        if use_diarization and self.speaker_segments:
                            unique_speakers = self.transcription_engine.speaker_diarization.get_unique_speakers(self.speaker_segments)
                            self.show_action_feedback(
                                f"✓ Transcription complete! ({len(transcription_text.split())} words, {len(unique_speakers)} speakers)", 
                                "#4ade80"
                            )
                        else:
                            self.show_action_feedback(f"✓ Transcription complete! ({len(transcription_text.split())} words)", "#4ade80")

                        # Save to history if auto-save enabled
                        if self.settings_manager.get_setting("autosave", True):
                            self.history_manager.add_entry(
                                text=self.current_transcription,
                                duration=0,  # Duration not available for imported files
                                language=self.settings_manager.get_setting("language", "English")
                            )

                    self.after(0, update_success)
                else:
                    # No speech detected
                    def update_no_speech():
                        self.transcription_text.configure(state="normal")
                        self.transcription_text.delete("1.0", "end")
                        self.transcription_text.insert("1.0", "No speech detected in the audio file.\n\nThe file may be silent or the audio quality may be too low.")
                        self.transcription_text.configure(state="disabled")
                        self.status_label.configure(text="● Ready to Record", text_color="#4ade80")
                        self.show_action_feedback("No speech detected in file", "#fbbf24")

                    self.after(0, update_no_speech)
            else:
                # Transcription failed
                def update_error():
                    self.transcription_text.configure(state="normal")
                    self.transcription_text.delete("1.0", "end")
                    self.transcription_text.insert("1.0", "Transcription failed.\n\nPlease try a different audio file or check the file format.")
                    self.transcription_text.configure(state="disabled")
                    self.status_label.configure(text="● Ready to Record", text_color="#4ade80")
                    self.show_action_feedback("✗ Transcription failed", "#ef4444")

                self.after(0, update_error)

        except Exception as e:
            print(f"Error transcribing imported file: {e}")
            import traceback
            traceback.print_exc()

            # Update UI with error (on main thread)
            def update_error():
                self.transcription_text.configure(state="normal")
                self.transcription_text.delete("1.0", "end")
                self.transcription_text.insert("1.0", f"Error during transcription:\n\n{str(e)}\n\nPlease check that the file is a valid audio file and try again.")
                self.transcription_text.configure(state="disabled")
                self.status_label.configure(text="● Ready to Record", text_color="#4ade80")
                self.show_action_feedback(f"✗ Error: {str(e)[:40]}", "#ef4444")

            self.after(0, update_error)

    def process_batch_files(self, file_paths):
        """
        Process multiple audio files in batch mode.
        
        Args:
            file_paths: List of file paths to process
        """
        # Initialize batch processing state
        self.is_batch_processing = True
        self.batch_files = file_paths
        self.batch_current_index = 0
        self.batch_results = []
        
        # Show batch confirmation dialog
        if not self.show_batch_confirmation_dialog(file_paths):
            # User cancelled
            self.is_batch_processing = False
            self.show_action_feedback("Batch processing cancelled", "#fbbf24")
            return
        
        # Start batch processing
        self.show_action_feedback(f"Starting batch processing of {len(file_paths)} files...", "#4ade80")
        self.process_next_batch_file()
    
    def show_batch_confirmation_dialog(self, file_paths):
        """
        Show confirmation dialog for batch processing.
        
        Args:
            file_paths: List of file paths to process
            
        Returns:
            True if user confirms, False otherwise
        """
        # Create dialog window
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirm Batch Processing")
        dialog.geometry("600x500")
        dialog.resizable(False, False)
        
        # Center on main window
        dialog.transient(self)
        dialog.grab_set()
        
        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text="Batch Process Audio Files",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header_label.pack(pady=(20, 10))
        
        # Info message
        info_label = ctk.CTkLabel(
            dialog,
            text=f"You have selected {len(file_paths)} audio files for transcription.\nFiles will be processed sequentially.",
            font=ctk.CTkFont(size=13),
            text_color="#b0b0b0"
        )
        info_label.pack(pady=10)
        
        # File list frame with scrollbar
        list_frame = ctk.CTkFrame(dialog)
        list_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        list_label = ctk.CTkLabel(
            list_frame,
            text="Files to process:",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        list_label.pack(padx=10, pady=(10, 5), anchor="w")
        
        # Scrollable file list
        file_list = ctk.CTkTextbox(
            list_frame,
            font=ctk.CTkFont(size=11),
            wrap="none"
        )
        file_list.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Populate file list with file info
        total_size = 0
        for i, file_path in enumerate(file_paths, 1):
            file_info = self.get_audio_file_info(file_path)
            total_size += file_info['size']
            file_list.insert("end", f"{i}. {file_info['filename']}\n")
            file_list.insert("end", f"   Format: {file_info['format']} | Size: {file_info['size_str']} | Duration: {file_info['duration_str']}\n\n")
        
        file_list.configure(state="disabled")
        
        # Summary info
        summary_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        summary_frame.pack(pady=10)
        
        # Format total size
        size_bytes = total_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                total_size_str = f"{size_bytes:.1f} {unit}"
                break
            size_bytes /= 1024.0
        else:
            total_size_str = f"{size_bytes:.1f} TB"
        
        summary_label = ctk.CTkLabel(
            summary_frame,
            text=f"Total: {len(file_paths)} files | {total_size_str}",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        summary_label.pack()
        
        # Warning for large batches
        if len(file_paths) > 10:
            warning_label = ctk.CTkLabel(
                summary_frame,
                text="⚠ Large batch - processing may take considerable time",
                text_color="#fbbf24",
                font=ctk.CTkFont(size=11)
            )
            warning_label.pack(pady=5)
        
        # Result variable
        result = {'confirmed': False}
        
        # Button frame
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(pady=20)
        
        def on_confirm():
            result['confirmed'] = True
            dialog.destroy()
        
        def on_cancel():
            result['confirmed'] = False
            dialog.destroy()
        
        # Start Processing button
        confirm_btn = ctk.CTkButton(
            button_frame,
            text="Start Processing",
            command=on_confirm,
            width=160,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        confirm_btn.pack(side="left", padx=10)
        
        # Cancel button
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=on_cancel,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="gray",
            hover_color="darkgray"
        )
        cancel_btn.pack(side="left", padx=10)
        
        # Wait for dialog to close
        self.wait_window(dialog)
        
        return result['confirmed']
    
    def process_next_batch_file(self):
        """Process the next file in the batch queue."""
        if self.batch_current_index >= len(self.batch_files):
            # Batch processing complete
            self.finish_batch_processing()
            return
        
        # Get current file
        file_path = self.batch_files[self.batch_current_index]
        file_info = self.get_audio_file_info(file_path)
        
        # Update UI
        progress_text = f"Processing file {self.batch_current_index + 1} of {len(self.batch_files)}"
        self.status_label.configure(text=f"● {progress_text}", text_color="#fbbf24")
        self.show_action_feedback(f"{progress_text}: {file_info['filename']}", "#4ade80")
        
        # Update transcription area with progress
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", f"Batch Processing Progress\n\n")
        self.transcription_text.insert("end", f"Current: {file_info['filename']}\n")
        self.transcription_text.insert("end", f"Progress: {self.batch_current_index + 1}/{len(self.batch_files)}\n\n")
        
        # Show completed files
        if self.batch_results:
            self.transcription_text.insert("end", "Completed:\n")
            for result in self.batch_results:
                status_icon = "✓" if result['success'] else "✗"
                self.transcription_text.insert("end", f"{status_icon} {result['filename']}\n")
        
        self.transcription_text.configure(state="disabled")
        
        # Disable action buttons during batch processing
        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        self.import_button.configure(state="disabled")
        
        # Start transcription in separate thread
        threading.Thread(
            target=self.transcribe_batch_file,
            args=(file_path, file_info),
            daemon=True
        ).start()
    
    def transcribe_batch_file(self, file_path, file_info):
        """
        Transcribe a single file in batch mode.
        
        Args:
            file_path: Path to the audio file
            file_info: Dictionary with file information
        """
        try:
            # Use VAD setting from preferences
            use_vad = self.settings_manager.get_setting("use_vad", True)
            
            # Perform transcription
            result = self.transcription_engine.transcribe(file_path, use_vad=use_vad)
            
            if result and 'text' in result:
                transcription_text = result['text'].strip()
                
                if transcription_text:
                    # Success - save result
                    batch_result = {
                        'filename': file_info['filename'],
                        'filepath': file_path,
                        'success': True,
                        'text': transcription_text,
                        'word_count': len(transcription_text.split())
                    }
                    
                    # Save to history if auto-save enabled
                    if self.settings_manager.get_setting("autosave", True):
                        self.history_manager.add_entry(
                            text=transcription_text,
                            duration=0,
                            language=self.settings_manager.get_setting("language", "English")
                        )
                else:
                    # No speech detected
                    batch_result = {
                        'filename': file_info['filename'],
                        'filepath': file_path,
                        'success': False,
                        'error': 'No speech detected'
                    }
            else:
                # Transcription failed
                batch_result = {
                    'filename': file_info['filename'],
                    'filepath': file_path,
                    'success': False,
                    'error': 'Transcription failed'
                }
        
        except Exception as e:
            print(f"Error transcribing batch file: {e}")
            batch_result = {
                'filename': file_info['filename'],
                'filepath': file_path,
                'success': False,
                'error': str(e)
            }
        
        # Add result to batch results
        self.batch_results.append(batch_result)
        
        # Move to next file
        self.batch_current_index += 1
        
        # Schedule next file processing on main thread
        self.after(0, self.process_next_batch_file)
    
    def finish_batch_processing(self):
        """Complete batch processing and show summary."""
        self.is_batch_processing = False
        
        # Count successes and failures
        successful = sum(1 for r in self.batch_results if r['success'])
        failed = len(self.batch_results) - successful
        
        # Update status
        self.status_label.configure(text="● Batch Complete", text_color="#4ade80")
        
        # Show summary in transcription area
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        
        self.transcription_text.insert("1.0", "Batch Processing Complete\n\n")
        self.transcription_text.insert("end", f"Total Files: {len(self.batch_results)}\n")
        self.transcription_text.insert("end", f"Successful: {successful}\n")
        self.transcription_text.insert("end", f"Failed: {failed}\n\n")
        
        self.transcription_text.insert("end", "=" * 50 + "\n\n")
        
        # Show detailed results
        for i, result in enumerate(self.batch_results, 1):
            if result['success']:
                self.transcription_text.insert("end", f"✓ File {i}: {result['filename']}\n")
                self.transcription_text.insert("end", f"   Words: {result['word_count']}\n")
                self.transcription_text.insert("end", f"   Preview: {result['text'][:100]}...\n\n")
            else:
                self.transcription_text.insert("end", f"✗ File {i}: {result['filename']}\n")
                self.transcription_text.insert("end", f"   Error: {result.get('error', 'Unknown error')}\n\n")
        
        self.transcription_text.configure(state="disabled")
        
        # Show summary feedback
        if failed == 0:
            self.show_action_feedback(f"✓ Batch complete! All {successful} files transcribed successfully", "#4ade80")
        else:
            self.show_action_feedback(f"Batch complete: {successful} succeeded, {failed} failed", "#fbbf24")
        
        # Re-enable buttons
        self.copy_button.configure(state="disabled")  # No single transcription to copy
        self.export_button.configure(state="disabled")  # No single transcription to export
        self.clear_button.configure(state="normal")
        self.import_button.configure(state="normal")
        
        # Reset batch state
        self.batch_files = []
        self.batch_current_index = 0
        # Keep batch_results for potential export feature
    
    def create_history_panel(self):
        """Create the history panel"""
        self.history_panel = ctk.CTkFrame(self.main_content)
        
        # Header
        header_frame = ctk.CTkFrame(self.history_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Transcription History",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")
        
        # Results count label
        self.history_count_label = ctk.CTkLabel(
            header_frame,
            text="",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        self.history_count_label.pack(side="right")
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.history_panel,
            text="View and manage your previous recordings",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.pack(padx=20, pady=(0, 10))
        
        # Search and filter section
        search_filter_frame = ctk.CTkFrame(self.history_panel)
        search_filter_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # Search bar
        search_row = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        search_row.pack(fill="x", padx=10, pady=(10, 5))
        
        self.history_search_entry = ctk.CTkEntry(
            search_row,
            placeholder_text="🔍 Search transcriptions...",
            height=35
        )
        self.history_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.history_search_entry.bind("<KeyRelease>", lambda e: self.refresh_history())
        
        # Clear search button
        self.clear_search_btn = ctk.CTkButton(
            search_row,
            text="✕",
            width=35,
            height=35,
            command=self.clear_history_search,
            fg_color="gray",
            hover_color="darkgray"
        )
        self.clear_search_btn.pack(side="left")
        
        # Filter row 1 - Language and Date
        filter_row1 = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        filter_row1.pack(fill="x", padx=10, pady=(5, 5))
        
        # Language filter
        lang_label = ctk.CTkLabel(filter_row1, text="Language:", font=ctk.CTkFont(size=12))
        lang_label.pack(side="left", padx=(0, 5))
        
        # Get unique languages from history
        self.history_language_filter = ctk.CTkOptionMenu(
            filter_row1,
            values=["All Languages"],
            width=150,
            height=30,
            command=lambda v: self.refresh_history()
        )
        self.history_language_filter.pack(side="left", padx=(0, 15))
        
        # Date range filters
        date_label = ctk.CTkLabel(filter_row1, text="From:", font=ctk.CTkFont(size=12))
        date_label.pack(side="left", padx=(0, 5))
        
        self.history_date_from = ctk.CTkEntry(
            filter_row1,
            placeholder_text="YYYY-MM-DD",
            width=120,
            height=30
        )
        self.history_date_from.pack(side="left", padx=(0, 10))
        self.history_date_from.bind("<KeyRelease>", lambda e: self.refresh_history())
        
        to_label = ctk.CTkLabel(filter_row1, text="To:", font=ctk.CTkFont(size=12))
        to_label.pack(side="left", padx=(0, 5))
        
        self.history_date_to = ctk.CTkEntry(
            filter_row1,
            placeholder_text="YYYY-MM-DD",
            width=120,
            height=30
        )
        self.history_date_to.pack(side="left", padx=(0, 10))
        self.history_date_to.bind("<KeyRelease>", lambda e: self.refresh_history())
        
        # Filter row 2 - Duration and Sort
        filter_row2 = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        filter_row2.pack(fill="x", padx=10, pady=(5, 10))
        
        # Duration filter
        duration_label = ctk.CTkLabel(filter_row2, text="Duration:", font=ctk.CTkFont(size=12))
        duration_label.pack(side="left", padx=(0, 5))
        
        self.history_duration_filter = ctk.CTkOptionMenu(
            filter_row2,
            values=["All Durations", "< 30 seconds", "30s - 1 min", "1 - 5 min", "5 - 10 min", "> 10 min"],
            width=150,
            height=30,
            command=lambda v: self.refresh_history()
        )
        self.history_duration_filter.pack(side="left", padx=(0, 15))
        
        # Sort options
        sort_label = ctk.CTkLabel(filter_row2, text="Sort by:", font=ctk.CTkFont(size=12))
        sort_label.pack(side="left", padx=(0, 5))
        
        self.history_sort_option = ctk.CTkOptionMenu(
            filter_row2,
            values=["Newest First", "Oldest First", "Longest First", "Shortest First", "A-Z", "Z-A"],
            width=150,
            height=30,
            command=lambda v: self.refresh_history()
        )
        self.history_sort_option.pack(side="left", padx=(0, 15))
        
        # Clear filters button
        clear_filters_btn = ctk.CTkButton(
            filter_row2,
            text="Clear Filters",
            width=100,
            height=30,
            command=self.clear_history_filters,
            fg_color="gray",
            hover_color="darkgray"
        )
        clear_filters_btn.pack(side="left", padx=(10, 0))
        
        # History list (scrollable)
        self.history_scrollable = ctk.CTkScrollableFrame(self.history_panel)
        self.history_scrollable.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load history items
        self.refresh_history()
    
    def create_dictionary_panel(self):
        """Create the dictionary management panel"""
        self.dictionary_panel = ctk.CTkFrame(self.main_content)
        
        # Header
        header_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Custom Dictionary",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")
        
        # Statistics label
        self.dict_stats_label = ctk.CTkLabel(
            header_frame,
            text="0 entries",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        self.dict_stats_label.pack(side="right")
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.dictionary_panel,
            text="Add custom words and technical terms to improve transcription accuracy",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.pack(padx=20, pady=(0, 20))
        
        # Add entry section
        add_frame = ctk.CTkFrame(self.dictionary_panel)
        add_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        add_header = ctk.CTkLabel(
            add_frame,
            text="Add New Entry",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        add_header.pack(padx=15, pady=(15, 10), anchor="w")
        
        # Input fields frame
        input_frame = ctk.CTkFrame(add_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Word input
        word_label = ctk.CTkLabel(input_frame, text="Word:", font=ctk.CTkFont(size=12))
        word_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="w")
        
        self.dict_word_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Enter word or phrase",
            width=200
        )
        self.dict_word_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Replacement input
        replacement_label = ctk.CTkLabel(input_frame, text="Replacement:", font=ctk.CTkFont(size=12))
        replacement_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky="w")
        
        self.dict_replacement_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="How to display it (optional)",
            width=200
        )
        self.dict_replacement_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        # Phonetic input
        phonetic_label = ctk.CTkLabel(input_frame, text="Phonetic:", font=ctk.CTkFont(size=12))
        phonetic_label.grid(row=2, column=0, padx=(0, 10), pady=5, sticky="w")
        
        self.dict_phonetic_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Pronunciation hint (optional)",
            width=200
        )
        self.dict_phonetic_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        
        # Case sensitive checkbox
        self.dict_case_var = ctk.BooleanVar(value=False)
        self.dict_case_check = ctk.CTkCheckBox(
            input_frame,
            text="Case sensitive",
            variable=self.dict_case_var,
            font=ctk.CTkFont(size=12)
        )
        self.dict_case_check.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        input_frame.grid_columnconfigure(1, weight=1)
        
        # Add button
        add_button = ctk.CTkButton(
            add_frame,
            text="➕ Add Entry",
            command=self.add_dictionary_entry,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        add_button.pack(padx=15, pady=(0, 15))
        
        # Search and filter section
        search_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        self.dict_search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search dictionary...",
            height=35
        )
        self.dict_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.dict_search_entry.bind("<KeyRelease>", lambda e: self.refresh_dictionary())
        
        # Sort dropdown
        sort_label = ctk.CTkLabel(search_frame, text="Sort by:", font=ctk.CTkFont(size=12))
        sort_label.pack(side="left", padx=(0, 5))
        
        self.dict_sort_var = ctk.StringVar(value="Word")
        sort_menu = ctk.CTkOptionMenu(
            search_frame,
            values=["Word", "Created", "Usage"],
            variable=self.dict_sort_var,
            command=lambda x: self.refresh_dictionary(),
            width=120
        )
        sort_menu.pack(side="left")
        
        # Dictionary entries list
        list_frame = ctk.CTkFrame(self.dictionary_panel)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scrollable frame for entries
        self.dict_scroll_frame = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent"
        )
        self.dict_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Action buttons at bottom
        action_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        action_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        export_btn = ctk.CTkButton(
            action_frame,
            text="📤 Export Dictionary",
            command=self.export_dictionary,
            height=35,
            fg_color="transparent",
            border_width=2,
            border_color=("#8d64ec", "#7e44e1")
        )
        export_btn.pack(side="left", padx=(0, 10))
        
        import_btn = ctk.CTkButton(
            action_frame,
            text="📥 Import Dictionary",
            command=self.import_dictionary,
            height=35,
            fg_color="transparent",
            border_width=2,
            border_color=("#8d64ec", "#7e44e1")
        )
        import_btn.pack(side="left", padx=(0, 10))
        
        clear_btn = ctk.CTkButton(
            action_frame,
            text="🗑️ Clear All",
            command=self.clear_dictionary,
            height=35,
            fg_color=("#ef4444", "#dc2626"),
            hover_color=("#dc2626", "#b91c1c")
        )
        clear_btn.pack(side="right")
        
        # Load dictionary entries
        self.refresh_dictionary()

    def create_edit_panel(self):
        """Create the text editor panel for editing transcriptions"""
        self.edit_panel = ctk.CTkFrame(self.main_content)

        # Header
        header_frame = ctk.CTkFrame(self.edit_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))

        title_label = ctk.CTkLabel(
            header_frame,
            text="Text Editor",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")

        # Word count
        self.edit_word_count_label = ctk.CTkLabel(
            header_frame,
            text="0 words",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        self.edit_word_count_label.pack(side="right")

        # Subtitle
        subtitle = ctk.CTkLabel(
            self.edit_panel,
            text="Edit and refine your transcriptions with undo/redo and find/replace support",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.pack(padx=20, pady=(0, 20))

        # Toolbar
        toolbar_frame = ctk.CTkFrame(self.edit_panel)
        toolbar_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Left toolbar buttons
        left_toolbar = ctk.CTkFrame(toolbar_frame, fg_color="transparent")
        left_toolbar.pack(side="left", padx=10, pady=10)

        self.undo_button = ctk.CTkButton(
            left_toolbar,
            text="↶ Undo",
            command=self.editor_undo,
            width=80,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.undo_button.pack(side="left", padx=5)

        self.redo_button = ctk.CTkButton(
            left_toolbar,
            text="↷ Redo",
            command=self.editor_redo,
            width=80,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.redo_button.pack(side="left", padx=5)

        # Right toolbar buttons
        right_toolbar = ctk.CTkFrame(toolbar_frame, fg_color="transparent")
        right_toolbar.pack(side="right", padx=10, pady=10)

        self.load_from_history_button = ctk.CTkButton(
            right_toolbar,
            text="📜 Load",
            command=self.load_transcription_to_editor,
            width=100,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.load_from_history_button.pack(side="left", padx=5)

        # Text editor
        editor_frame = ctk.CTkFrame(self.edit_panel)
        editor_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.editor_textbox = ctk.CTkTextbox(
            editor_frame,
            font=ctk.CTkFont(size=13),
            wrap="word",
            undo=True
        )
        self.editor_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.editor_textbox.insert("1.0", "Start typing or load a transcription from history to edit...")

        # Bind text change event to update word count
        self.editor_textbox.bind("<<Modified>>", self.update_editor_word_count)

        # Bind keyboard shortcuts
        self.editor_textbox.bind("<Control-z>", lambda e: self.editor_undo())
        self.editor_textbox.bind("<Control-y>", lambda e: self.editor_redo())
        self.editor_textbox.bind("<Control-f>", lambda e: self.show_find_dialog())
        self.editor_textbox.bind("<Control-h>", lambda e: self.show_replace_dialog())

        # Find and Replace section
        find_replace_frame = ctk.CTkFrame(self.edit_panel)
        find_replace_frame.pack(fill="x", padx=20, pady=(0, 10))

        find_replace_header = ctk.CTkLabel(
            find_replace_frame,
            text="Find & Replace",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        find_replace_header.pack(padx=15, pady=(15, 10), anchor="w")

        # Find row
        find_row = ctk.CTkFrame(find_replace_frame, fg_color="transparent")
        find_row.pack(fill="x", padx=15, pady=(0, 5))

        ctk.CTkLabel(find_row, text="Find:", width=70).pack(side="left", padx=(0, 5))

        self.find_entry = ctk.CTkEntry(
            find_row,
            placeholder_text="Enter text to find",
            width=250
        )
        self.find_entry.pack(side="left", padx=5)

        self.find_next_button = ctk.CTkButton(
            find_row,
            text="Next",
            command=self.find_next,
            width=80,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.find_next_button.pack(side="left", padx=5)

        self.find_prev_button = ctk.CTkButton(
            find_row,
            text="Previous",
            command=self.find_previous,
            width=80,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.find_prev_button.pack(side="left", padx=5)

        # Replace row
        replace_row = ctk.CTkFrame(find_replace_frame, fg_color="transparent")
        replace_row.pack(fill="x", padx=15, pady=(0, 15))

        ctk.CTkLabel(replace_row, text="Replace:", width=70).pack(side="left", padx=(0, 5))

        self.replace_entry = ctk.CTkEntry(
            replace_row,
            placeholder_text="Enter replacement text",
            width=250
        )
        self.replace_entry.pack(side="left", padx=5)

        self.replace_button = ctk.CTkButton(
            replace_row,
            text="Replace",
            command=self.replace_current,
            width=80,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.replace_button.pack(side="left", padx=5)

        self.replace_all_button = ctk.CTkButton(
            replace_row,
            text="Replace All",
            command=self.replace_all,
            width=100,
            height=30,
            font=ctk.CTkFont(size=12)
        )
        self.replace_all_button.pack(side="left", padx=5)

        # Smart Suggestions section
        suggestions_frame = ctk.CTkFrame(self.edit_panel)
        suggestions_frame.pack(fill="x", padx=20, pady=(0, 10))

        suggestions_header = ctk.CTkLabel(
            suggestions_frame,
            text="Smart Suggestions 🎯",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        suggestions_header.pack(padx=15, pady=(15, 10), anchor="w")

        # Suggestions controls row
        suggestions_row = ctk.CTkFrame(suggestions_frame, fg_color="transparent")
        suggestions_row.pack(fill="x", padx=15, pady=(0, 15))

        # Enable/Disable toggle
        self.suggestions_toggle = ctk.CTkSwitch(
            suggestions_row,
            text="Enable AI Suggestions",
            command=self.toggle_smart_suggestions,
            font=ctk.CTkFont(size=12)
        )
        self.suggestions_toggle.pack(side="left", padx=5)

        # Confidence threshold slider
        threshold_frame = ctk.CTkFrame(suggestions_row, fg_color="transparent")
        threshold_frame.pack(side="left", padx=20)

        ctk.CTkLabel(
            threshold_frame,
            text="Confidence Threshold:",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=5)

        self.threshold_slider = ctk.CTkSlider(
            threshold_frame,
            from_=0.5,
            to=0.95,
            number_of_steps=9,
            command=self.update_confidence_threshold,
            width=150
        )
        self.threshold_slider.set(0.7)
        self.threshold_slider.pack(side="left", padx=5)

        self.threshold_label = ctk.CTkLabel(
            threshold_frame,
            text="70%",
            font=ctk.CTkFont(size=12),
            width=40
        )
        self.threshold_label.pack(side="left", padx=5)

        # Suggestions stats
        self.suggestions_stats_label = ctk.CTkLabel(
            suggestions_row,
            text="No confidence data loaded",
            font=ctk.CTkFont(size=12),
            text_color="#b0b0b0"
        )
        self.suggestions_stats_label.pack(side="right", padx=10)

        # Action buttons
        action_frame = ctk.CTkFrame(self.edit_panel, fg_color="transparent")
        action_frame.pack(fill="x", padx=20, pady=(0, 20))

        self.editor_copy_button = ctk.CTkButton(
            action_frame,
            text="📋 Copy",
            command=self.copy_editor_content,
            width=120,
            font=ctk.CTkFont(size=13)
        )
        self.editor_copy_button.pack(side="left", padx=5)

        self.editor_save_button = ctk.CTkButton(
            action_frame,
            text="💾 Save to History",
            command=self.save_editor_to_history,
            width=140,
            font=ctk.CTkFont(size=13),
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        self.editor_save_button.pack(side="left", padx=5)

        self.editor_export_button = ctk.CTkButton(
            action_frame,
            text="📤 Export",
            command=self.export_editor_content,
            width=120,
            font=ctk.CTkFont(size=13)
        )
        self.editor_export_button.pack(side="left", padx=5)

        self.editor_clear_button = ctk.CTkButton(
            action_frame,
            text="🗑️ Clear",
            command=self.clear_editor,
            width=100,
            font=ctk.CTkFont(size=13),
            fg_color="gray",
            hover_color="darkgray"
        )
        self.editor_clear_button.pack(side="left", padx=5)

        # Initialize find position tracking
        self.find_position = "1.0"
        self.find_matches = []
        self.current_match_index = -1

        # Smart suggestions state
        self.word_confidence_data = []  # List of {word, confidence, start, end, position}
        self.smart_suggestions_enabled = False
        self.confidence_threshold = 0.7  # Words below this confidence are highlighted
        self.suggestion_popup = None  # Reference to current suggestion popup

        # Bind click event for showing suggestions
        self.editor_textbox.bind("<Button-1>", self.on_editor_click)

    # Edit Panel Methods

    def editor_undo(self):
        """Undo the last edit in the text editor"""
        try:
            self.editor_textbox.edit_undo()
        except:
            pass  # No more undo operations available
        return "break"  # Prevent default behavior

    def editor_redo(self):
        """Redo the last undone edit in the text editor"""
        try:
            self.editor_textbox.edit_redo()
        except:
            pass  # No more redo operations available
        return "break"  # Prevent default behavior

    def update_editor_word_count(self, event=None):
        """Update the word count label for the editor"""
        try:
            # Get text content
            content = self.editor_textbox.get("1.0", "end-1c")

            # Count words (non-empty strings after splitting)
            words = [w for w in content.split() if w.strip()]
            word_count = len(words)

            # Update label
            self.edit_word_count_label.configure(
                text=f"{word_count} word{'s' if word_count != 1 else ''}"
            )

            # Reset the modified flag to allow future <<Modified>> events
            self.editor_textbox.edit_modified(False)
        except:
            pass

    def find_next(self):
        """Find the next occurrence of the search term"""
        search_term = self.find_entry.get()

        if not search_term:
            return

        # Remove previous highlights
        self.editor_textbox.tag_remove("highlight", "1.0", "end")

        # Start search from current position
        start_pos = self.find_position

        # Search for the term
        pos = self.editor_textbox.search(search_term, start_pos, stopindex="end", nocase=True)

        if pos:
            # Calculate end position
            end_pos = f"{pos}+{len(search_term)}c"

            # Highlight the found text
            self.editor_textbox.tag_add("highlight", pos, end_pos)
            self.editor_textbox.tag_config("highlight", background="#8d64ec", foreground="white")

            # Scroll to the found text
            self.editor_textbox.see(pos)

            # Update position for next search
            self.find_position = end_pos
        else:
            # If not found, wrap around to the beginning
            self.find_position = "1.0"
            pos = self.editor_textbox.search(search_term, "1.0", stopindex="end", nocase=True)

            if pos:
                end_pos = f"{pos}+{len(search_term)}c"
                self.editor_textbox.tag_add("highlight", pos, end_pos)
                self.editor_textbox.tag_config("highlight", background="#8d64ec", foreground="white")
                self.editor_textbox.see(pos)
                self.find_position = end_pos

    def find_previous(self):
        """Find the previous occurrence of the search term"""
        search_term = self.find_entry.get()

        if not search_term:
            return

        # Remove previous highlights
        self.editor_textbox.tag_remove("highlight", "1.0", "end")

        # Start search backwards from current position
        start_pos = self.find_position

        # Search backwards for the term
        pos = self.editor_textbox.search(search_term, start_pos, stopindex="1.0", backwards=True, nocase=True)

        if pos:
            # Calculate end position
            end_pos = f"{pos}+{len(search_term)}c"

            # Highlight the found text
            self.editor_textbox.tag_add("highlight", pos, end_pos)
            self.editor_textbox.tag_config("highlight", background="#8d64ec", foreground="white")

            # Scroll to the found text
            self.editor_textbox.see(pos)

            # Update position for next search
            self.find_position = pos
        else:
            # If not found, wrap around to the end
            self.find_position = "end"
            pos = self.editor_textbox.search(search_term, "end", stopindex="1.0", backwards=True, nocase=True)

            if pos:
                end_pos = f"{pos}+{len(search_term)}c"
                self.editor_textbox.tag_add("highlight", pos, end_pos)
                self.editor_textbox.tag_config("highlight", background="#8d64ec", foreground="white")
                self.editor_textbox.see(pos)
                self.find_position = pos

    def replace_current(self):
        """Replace the currently highlighted occurrence"""
        search_term = self.find_entry.get()
        replace_term = self.replace_entry.get()

        if not search_term:
            return

        # Check if there's a highlighted selection
        try:
            ranges = self.editor_textbox.tag_ranges("highlight")
            if ranges:
                start_pos = str(ranges[0])
                end_pos = str(ranges[1])

                # Replace the text
                self.editor_textbox.delete(start_pos, end_pos)
                self.editor_textbox.insert(start_pos, replace_term)

                # Find next occurrence
                self.find_position = start_pos
                self.find_next()
        except:
            # If no highlight, just find next
            self.find_next()

    def replace_all(self):
        """Replace all occurrences of the search term"""
        search_term = self.find_entry.get()
        replace_term = self.replace_entry.get()

        if not search_term:
            return

        # Get all text
        content = self.editor_textbox.get("1.0", "end-1c")

        # Count replacements
        count = content.lower().count(search_term.lower())

        if count == 0:
            return

        # Perform case-insensitive replacement
        import re
        new_content = re.sub(re.escape(search_term), replace_term, content, flags=re.IGNORECASE)

        # Replace all content
        self.editor_textbox.delete("1.0", "end")
        self.editor_textbox.insert("1.0", new_content)

        # Show feedback
        self.edit_word_count_label.configure(
            text=f"Replaced {count} occurrence{'s' if count != 1 else ''}"
        )

        # Reset after 2 seconds
        self.after(2000, self.update_editor_word_count)

    def show_find_dialog(self):
        """Focus on the find entry field"""
        self.find_entry.focus()
        return "break"

    def show_replace_dialog(self):
        """Focus on the replace entry field"""
        self.replace_entry.focus()
        return "break"

    def copy_editor_content(self):
        """Copy editor content to clipboard"""
        content = self.editor_textbox.get("1.0", "end-1c")

        if content.strip():
            self.clipboard_clear()
            self.clipboard_append(content)

            # Show feedback
            self.edit_word_count_label.configure(text="Copied to clipboard!")
            self.after(2000, self.update_editor_word_count)

    def save_editor_to_history(self):
        """Save editor content to history"""
        content = self.editor_textbox.get("1.0", "end-1c")

        if not content.strip() or content == "Start typing or load a transcription from history to edit...":
            self.edit_word_count_label.configure(text="Nothing to save")
            self.after(2000, self.update_editor_word_count)
            return

        # Save to history
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        language = self.settings_manager.get_setting("language", "English")

        self.history_manager.add_entry(
            transcription=content,
            timestamp=timestamp,
            duration=0.0,  # No duration for manually edited text
            language=language
        )

        # Show feedback
        self.edit_word_count_label.configure(text="Saved to history!")
        self.after(2000, self.update_editor_word_count)

    def export_editor_content(self):
        """Export editor content to file"""
        content = self.editor_textbox.get("1.0", "end-1c")

        if not content.strip() or content == "Start typing or load a transcription from history to edit...":
            self.edit_word_count_label.configure(text="Nothing to export")
            self.after(2000, self.update_editor_word_count)
            return

        # Use existing export functionality
        # Temporarily store current transcription
        temp_transcription = self.current_transcription
        self.current_transcription = content

        # Call export function
        self.export_transcription()

        # Restore original transcription
        self.current_transcription = temp_transcription

    def clear_editor(self):
        """Clear the editor content"""
        self.editor_textbox.delete("1.0", "end")
        self.editor_textbox.insert("1.0", "Start typing or load a transcription from history to edit...")
        self.update_editor_word_count()

    def load_transcription_to_editor(self):
        """Load a transcription from history into the editor"""
        # Get all history entries
        entries = self.history_manager.get_entries()

        if not entries:
            self.edit_word_count_label.configure(text="No history entries found")
            self.after(2000, self.update_editor_word_count)
            return

        # Create a simple selection dialog using CTkToplevel
        dialog = ctk.CTkToplevel(self)
        dialog.title("Load Transcription")
        dialog.geometry("600x400")
        dialog.transient(self)
        dialog.grab_set()

        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"+{x}+{y}")

        # Title
        title_label = ctk.CTkLabel(
            dialog,
            text="Select a transcription to load",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(padx=20, pady=(20, 10))

        # Scrollable frame for entries
        scroll_frame = ctk.CTkScrollableFrame(dialog, width=560, height=280)
        scroll_frame.pack(padx=20, pady=(0, 10), fill="both", expand=True)

        def load_entry(transcription):
            """Load the selected entry into the editor"""
            self.editor_textbox.delete("1.0", "end")
            self.editor_textbox.insert("1.0", transcription)
            self.update_editor_word_count()
            dialog.destroy()

        # Display entries
        for entry in reversed(entries):  # Most recent first
            entry_frame = ctk.CTkFrame(scroll_frame)
            entry_frame.pack(fill="x", padx=5, pady=5)

            # Timestamp and language
            info_label = ctk.CTkLabel(
                entry_frame,
                text=f"{entry['timestamp']} - {entry['language']}",
                font=ctk.CTkFont(size=11),
                text_color="#b0b0b0"
            )
            info_label.pack(anchor="w", padx=10, pady=(10, 5))

            # Preview
            text_content = entry.get('text', entry.get('transcription', ''))
            preview = text_content[:100] + "..." if len(text_content) > 100 else text_content
            preview_label = ctk.CTkLabel(
                entry_frame,
                text=preview,
                font=ctk.CTkFont(size=12),
                wraplength=500,
                justify="left"
            )
            preview_label.pack(anchor="w", padx=10, pady=(0, 5))

            # Load button
            load_btn = ctk.CTkButton(
                entry_frame,
                text="Load",
                command=lambda t=text_content: load_entry(t),
                width=80,
                height=28,
                fg_color=("#8d64ec", "#7e44e1"),
                hover_color=("#7e44e1", "#6f32ce")
            )
            load_btn.pack(anchor="e", padx=10, pady=(0, 10))

        # Close button
        close_btn = ctk.CTkButton(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            width=100,
            fg_color="gray",
            hover_color="darkgray"
        )
        close_btn.pack(pady=(0, 20))

    # Smart Suggestions Methods

    def toggle_smart_suggestions(self):
        """Toggle smart suggestions on/off"""
        self.smart_suggestions_enabled = self.suggestions_toggle.get()

        if self.smart_suggestions_enabled:
            # Highlight low-confidence words
            self.highlight_low_confidence_words()
            print("Smart suggestions enabled")
        else:
            # Remove all highlights
            self.editor_textbox.tag_remove("low_confidence", "1.0", "end")
            # Close suggestion popup if open
            if self.suggestion_popup:
                self.suggestion_popup.destroy()
                self.suggestion_popup = None
            print("Smart suggestions disabled")

    def update_confidence_threshold(self, value):
        """Update the confidence threshold from slider"""
        self.confidence_threshold = float(value)
        # Update label
        self.threshold_label.configure(text=f"{int(value * 100)}%")

        # Re-highlight if enabled
        if self.smart_suggestions_enabled:
            self.highlight_low_confidence_words()

    def highlight_low_confidence_words(self):
        """Highlight words with confidence below threshold"""
        # Remove existing highlights
        self.editor_textbox.tag_remove("low_confidence", "1.0", "end")

        if not self.word_confidence_data:
            return

        # Count low-confidence words
        low_conf_count = 0

        # Highlight low-confidence words
        for word_data in self.word_confidence_data:
            if word_data['confidence'] < self.confidence_threshold:
                low_conf_count += 1
                # Get the position in the text
                pos = word_data.get('position', None)
                if pos:
                    start_pos, end_pos = pos
                    self.editor_textbox.tag_add("low_confidence", start_pos, end_pos)

        # Configure the tag appearance
        self.editor_textbox.tag_config(
            "low_confidence",
            background="#ff6b6b",
            foreground="white",
            underline=True
        )

        # Update stats
        total_words = len(self.word_confidence_data)
        if total_words > 0:
            self.suggestions_stats_label.configure(
                text=f"{low_conf_count}/{total_words} words need review ({int(low_conf_count/total_words*100)}%)"
            )
        else:
            self.suggestions_stats_label.configure(text="No confidence data loaded")

    def on_editor_click(self, event):
        """Handle click on editor to show suggestions for low-confidence words"""
        if not self.smart_suggestions_enabled:
            return

        # Get the clicked position
        index = self.editor_textbox.index(f"@{event.x},{event.y}")

        # Check if clicked on a low-confidence word
        tags = self.editor_textbox.tag_names(index)

        if "low_confidence" in tags:
            # Find the word at this position
            for word_data in self.word_confidence_data:
                pos = word_data.get('position', None)
                if pos:
                    start_pos, end_pos = pos
                    # Check if click is within this word's range
                    if self.editor_textbox.compare(index, ">=", start_pos) and \
                       self.editor_textbox.compare(index, "<=", end_pos):
                        # Show suggestions for this word
                        self.show_suggestion_popup(word_data, event)
                        break

    def show_suggestion_popup(self, word_data, event):
        """Show a popup with suggestions for a word"""
        # Close existing popup if any
        if self.suggestion_popup:
            self.suggestion_popup.destroy()

        # Get suggestions from correction manager
        word = word_data['word']
        confidence = word_data['confidence']
        suggestions = self.correction_manager.get_suggestions(word, max_suggestions=5)

        # Create popup window
        self.suggestion_popup = ctk.CTkToplevel(self)
        self.suggestion_popup.title("Suggestions")
        self.suggestion_popup.geometry("350x400")
        self.suggestion_popup.transient(self)

        # Position near click
        x = self.winfo_x() + event.x + 50
        y = self.winfo_y() + event.y + 50
        self.suggestion_popup.geometry(f"+{x}+{y}")

        # Make it close when focus is lost
        self.suggestion_popup.bind("<FocusOut>", lambda e: self.suggestion_popup.destroy() if self.suggestion_popup else None)

        # Header
        header_frame = ctk.CTkFrame(self.suggestion_popup, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=15)

        title_label = ctk.CTkLabel(
            header_frame,
            text=f'Suggestions for "{word}"',
            font=ctk.CTkFont(size=14, weight="bold")
        )
        title_label.pack(anchor="w")

        confidence_label = ctk.CTkLabel(
            header_frame,
            text=f"Confidence: {int(confidence * 100)}%",
            font=ctk.CTkFont(size=12),
            text_color="#b0b0b0"
        )
        confidence_label.pack(anchor="w", pady=(5, 0))

        # Suggestions list
        if suggestions:
            scroll_frame = ctk.CTkScrollableFrame(self.suggestion_popup, width=320, height=250)
            scroll_frame.pack(padx=15, pady=(0, 10), fill="both", expand=True)

            for suggestion in suggestions:
                sug_frame = ctk.CTkFrame(scroll_frame)
                sug_frame.pack(fill="x", padx=5, pady=5)

                # Suggestion word
                word_label = ctk.CTkLabel(
                    sug_frame,
                    text=suggestion['word'],
                    font=ctk.CTkFont(size=13, weight="bold")
                )
                word_label.pack(anchor="w", padx=10, pady=(10, 0))

                # Reason and stats
                reason_text = suggestion['reason'].capitalize()
                if suggestion['count'] > 0:
                    reason_text += f" (used {suggestion['count']}x)"

                reason_label = ctk.CTkLabel(
                    sug_frame,
                    text=reason_text,
                    font=ctk.CTkFont(size=11),
                    text_color="#b0b0b0"
                )
                reason_label.pack(anchor="w", padx=10, pady=(0, 5))

                # Apply button
                apply_btn = ctk.CTkButton(
                    sug_frame,
                    text="Apply",
                    command=lambda w=word_data, s=suggestion['word']: self.apply_correction(w, s),
                    width=70,
                    height=25,
                    fg_color=("#8d64ec", "#7e44e1"),
                    hover_color=("#7e44e1", "#6f32ce")
                )
                apply_btn.pack(anchor="e", padx=10, pady=(0, 10))
        else:
            no_sug_label = ctk.CTkLabel(
                self.suggestion_popup,
                text="No suggestions available",
                font=ctk.CTkFont(size=12),
                text_color="#b0b0b0"
            )
            no_sug_label.pack(pady=20)

        # Keep original button
        keep_btn = ctk.CTkButton(
            self.suggestion_popup,
            text="Keep Original",
            command=lambda: self.suggestion_popup.destroy() if self.suggestion_popup else None,
            width=150,
            fg_color="gray",
            hover_color="darkgray"
        )
        keep_btn.pack(pady=(0, 15))

    def apply_correction(self, word_data, corrected_word):
        """Apply a correction and learn from it"""
        original_word = word_data['word']
        confidence = word_data['confidence']
        pos = word_data.get('position', None)

        if not pos:
            return

        start_pos, end_pos = pos

        # Replace the word in the editor
        self.editor_textbox.delete(start_pos, end_pos)
        self.editor_textbox.insert(start_pos, corrected_word)

        # Learn the correction
        self.correction_manager.learn_correction(original_word, corrected_word, confidence)

        # Update word confidence data
        # Calculate new end position
        new_end = f"{start_pos}+{len(corrected_word)}c"
        word_data['word'] = corrected_word
        word_data['position'] = (start_pos, new_end)
        word_data['confidence'] = 1.0  # Set high confidence after manual correction

        # Close popup
        if self.suggestion_popup:
            self.suggestion_popup.destroy()
            self.suggestion_popup = None

        # Re-highlight
        self.highlight_low_confidence_words()

        print(f"Applied correction: '{original_word}' → '{corrected_word}'")

    def load_transcription_with_confidence(self, transcription, word_data):
        """
        Load a transcription with word-level confidence data into the editor

        Args:
            transcription: The full transcription text
            word_data: List of {word, confidence, start, end} from Whisper
        """
        # Load text into editor
        self.editor_textbox.delete("1.0", "end")
        self.editor_textbox.insert("1.0", transcription)

        # Map word positions in the editor
        self.word_confidence_data = []
        current_pos = "1.0"

        for word_info in word_data:
            word = word_info['word']

            # Find the word in the text starting from current position
            pos = self.editor_textbox.search(word, current_pos, stopindex="end", nocase=False)

            if pos:
                # Calculate end position
                end_pos = f"{pos}+{len(word)}c"

                # Store word data with editor position
                self.word_confidence_data.append({
                    'word': word,
                    'confidence': word_info['confidence'],
                    'start': word_info.get('start', 0),
                    'end': word_info.get('end', 0),
                    'position': (pos, end_pos)
                })

                # Update current position for next search
                current_pos = end_pos

        # Update word count
        self.update_editor_word_count()

        # Update stats
        if self.word_confidence_data:
            low_conf_count = sum(1 for w in self.word_confidence_data if w['confidence'] < self.confidence_threshold)
            total_words = len(self.word_confidence_data)
            self.suggestions_stats_label.configure(
                text=f"{low_conf_count}/{total_words} words need review ({int(low_conf_count/total_words*100)}%)"
            )

            # Auto-enable suggestions if there are low-confidence words
            if low_conf_count > 0 and not self.smart_suggestions_enabled:
                self.suggestions_toggle.select()
                self.toggle_smart_suggestions()
        else:
            self.suggestions_stats_label.configure(text="No confidence data available")

        print(f"Loaded transcription with {len(self.word_confidence_data)} words")

    def create_settings_panel(self):
        """Create the settings panel"""
        self.settings_panel = ctk.CTkFrame(self.main_content)
        
        # Header
        header_frame = ctk.CTkFrame(self.settings_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.settings_panel,
            text="Configure your transcription preferences",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.pack(padx=20, pady=(0, 20))
        
        # Scrollable settings area
        settings_scroll = ctk.CTkScrollableFrame(self.settings_panel)
        settings_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Transcription Settings
        trans_section = ctk.CTkFrame(settings_scroll)
        trans_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            trans_section,
            text="Transcription Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Language selection
        lang_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        lang_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(lang_frame, text="Language:", width=150).pack(side="left")
        self.language_combo = ctk.CTkComboBox(
            lang_frame,
            values=["English", "Spanish", "French", "German", "Italian", 
                   "Portuguese", "Chinese", "Japanese", "Auto-detect"],
            width=200,
            command=self.on_language_change
        )
        self.language_combo.set(self.settings_manager.get_setting("language", "English"))
        self.language_combo.pack(side="left", padx=10)
        
        # Model selection
        model_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        model_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(model_frame, text="Model:", width=150).pack(side="left")
        self.model_combo = ctk.CTkComboBox(
            model_frame,
            values=["base", "small", "medium", "large"],
            width=200,
            command=self.on_model_change
        )
        self.model_combo.set(self.settings_manager.get_setting("model", "base"))
        self.model_combo.pack(side="left", padx=10)
        
        # Auto-save toggle
        autosave_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        autosave_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(autosave_frame, text="Auto-save transcriptions:", width=150).pack(side="left")
        self.autosave_switch = ctk.CTkSwitch(
            autosave_frame,
            text="",
            command=self.on_autosave_change
        )
        if self.settings_manager.get_setting("autosave", True):
            self.autosave_switch.select()
        self.autosave_switch.pack(side="left", padx=10)
        
        # Streaming transcription toggle
        streaming_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        streaming_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(streaming_frame, text="Real-time transcription:", width=150).pack(side="left")
        self.streaming_switch = ctk.CTkSwitch(
            streaming_frame,
            text="Show text as you speak",
            command=self.on_streaming_change
        )
        if self.streaming_enabled:
            self.streaming_switch.select()
        self.streaming_switch.pack(side="left", padx=10)
        
        # VAD toggle
        vad_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        vad_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(vad_frame, text="Voice Activity Detection:", width=150).pack(side="left")
        self.vad_switch = ctk.CTkSwitch(
            vad_frame,
            text="Auto-segment by pauses",
            command=self.on_vad_change
        )
        if self.settings_manager.get_setting("use_vad", True):
            self.vad_switch.select()
        self.vad_switch.pack(side="left", padx=10)
        
        # VAD sensitivity
        vad_sens_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        vad_sens_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(vad_sens_frame, text="VAD Sensitivity:", width=150).pack(side="left")
        self.vad_sensitivity_combo = ctk.CTkComboBox(
            vad_sens_frame,
            values=["Low", "Medium", "High"],
            width=200,
            command=self.on_vad_sensitivity_change
        )
        self.vad_sensitivity_combo.set(self.settings_manager.get_setting("vad_sensitivity", "Medium"))
        self.vad_sensitivity_combo.pack(side="left", padx=10)
        
        # Speaker Diarization Settings
        speaker_section = ctk.CTkFrame(settings_scroll)
        speaker_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            speaker_section,
            text="Speaker Diarization",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Enable speaker diarization
        diarization_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        diarization_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(diarization_frame, text="Enable Speaker Detection:", width=150).pack(side="left")
        self.diarization_switch = ctk.CTkSwitch(
            diarization_frame,
            text="Identify multiple speakers",
            command=self.on_diarization_change
        )
        if self.settings_manager.get_setting("enable_diarization", False):
            self.diarization_switch.select()
        self.diarization_switch.pack(side="left", padx=10)
        
        # Number of speakers
        num_speakers_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        num_speakers_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(num_speakers_frame, text="Number of Speakers:", width=150).pack(side="left")
        self.num_speakers_combo = ctk.CTkComboBox(
            num_speakers_frame,
            values=["Auto-detect", "2", "3", "4", "5", "6"],
            width=200,
            command=self.on_num_speakers_change
        )
        num_speakers_setting = self.settings_manager.get_setting("num_speakers", None)
        self.num_speakers_combo.set("Auto-detect" if num_speakers_setting is None else str(num_speakers_setting))
        self.num_speakers_combo.pack(side="left", padx=10)
        
        # Speaker names button
        speaker_names_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        speaker_names_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(speaker_names_frame, text="Speaker Names:", width=150).pack(side="left")
        self.speaker_names_button = ctk.CTkButton(
            speaker_names_frame,
            text="Customize Speaker Names",
            command=self.open_speaker_names_dialog,
            width=200
        )
        self.speaker_names_button.pack(side="left", padx=10)
        
        # Color-coded display toggle
        color_coded_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        color_coded_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(color_coded_frame, text="Color-coded Display:", width=150).pack(side="left")
        self.color_coded_switch = ctk.CTkSwitch(
            color_coded_frame,
            text="Show speakers in different colors",
            command=self.on_color_coded_change
        )
        if self.settings_manager.get_setting("color_coded_speakers", True):
            self.color_coded_switch.select()
        self.color_coded_switch.pack(side="left", padx=10)
        
        # Audio Settings
        audio_section = ctk.CTkFrame(settings_scroll)
        audio_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            audio_section,
            text="Audio Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Audio device selection
        device_frame = ctk.CTkFrame(audio_section, fg_color="transparent")
        device_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(device_frame, text="Input Device:", width=150).pack(side="left")
        
        # Get available audio devices
        devices = self.audio_recorder.get_input_devices()
        device_names = [d['name'] for d in devices]
        
        self.device_combo = ctk.CTkComboBox(
            device_frame,
            values=device_names if device_names else ["Default"],
            width=300,
            command=self.on_device_change
        )
        current_device = self.settings_manager.get_setting("audio_device", "Default")
        if current_device in device_names:
            self.device_combo.set(current_device)
        else:
            self.device_combo.set(device_names[0] if device_names else "Default")
        self.device_combo.pack(side="left", padx=10)
        
        # Sample rate
        samplerate_frame = ctk.CTkFrame(audio_section, fg_color="transparent")
        samplerate_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(samplerate_frame, text="Sample Rate:", width=150).pack(side="left")
        self.samplerate_combo = ctk.CTkComboBox(
            samplerate_frame,
            values=["16000 Hz", "22050 Hz", "44100 Hz", "48000 Hz"],
            width=200,
            command=self.on_samplerate_change
        )
        current_rate = str(self.settings_manager.get_setting("sample_rate", 16000))
        self.samplerate_combo.set(f"{current_rate} Hz")
        self.samplerate_combo.pack(side="left", padx=10)
        
        # Export Settings
        export_section = ctk.CTkFrame(settings_scroll)
        export_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            export_section,
            text="Export Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Default export format
        format_frame = ctk.CTkFrame(export_section, fg_color="transparent")
        format_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(format_frame, text="Default Format:", width=150).pack(side="left")
        self.format_combo = ctk.CTkComboBox(
            format_frame,
            values=["Text (.txt)", "Markdown (.md)", "JSON (.json)", "Word (.docx)", "PDF (.pdf)", "SRT Subtitle (.srt)", "VTT Subtitle (.vtt)"],
            width=200,
            command=self.on_format_change
        )
        self.format_combo.set(self.settings_manager.get_setting("export_format", "Text (.txt)"))
        self.format_combo.pack(side="left", padx=10)
        
        # Include timestamps
        timestamp_frame = ctk.CTkFrame(export_section, fg_color="transparent")
        timestamp_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(timestamp_frame, text="Include timestamps:", width=150).pack(side="left")
        self.timestamp_switch = ctk.CTkSwitch(
            timestamp_frame,
            text="",
            command=self.on_timestamp_change
        )
        if self.settings_manager.get_setting("include_timestamps", True):
            self.timestamp_switch.select()
        self.timestamp_switch.pack(side="left", padx=10)

        # Hotkey & Recording Settings
        hotkey_section = ctk.CTkFrame(settings_scroll)
        hotkey_section.pack(fill="x", pady=10)

        ctk.CTkLabel(
            hotkey_section,
            text="Hotkeys & Recording",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))

        # Recording mode selection
        recording_mode_frame = ctk.CTkFrame(hotkey_section, fg_color="transparent")
        recording_mode_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(recording_mode_frame, text="Recording Mode:", width=150).pack(side="left")
        self.recording_mode_combo = ctk.CTkComboBox(
            recording_mode_frame,
            values=["Toggle (Press once to start/stop)", "Hold (Hold key to record)"],
            width=300,
            command=self.on_recording_mode_change
        )
        current_mode = self.settings_manager.get_setting("recording_mode", "toggle")
        mode_display = "Toggle (Press once to start/stop)" if current_mode == "toggle" else "Hold (Hold key to record)"
        self.recording_mode_combo.set(mode_display)
        self.recording_mode_combo.pack(side="left", padx=10)

        # Global hotkey enable/disable
        global_hotkey_toggle_frame = ctk.CTkFrame(hotkey_section, fg_color="transparent")
        global_hotkey_toggle_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(global_hotkey_toggle_frame, text="Global Hotkey:", width=150).pack(side="left")
        self.global_hotkey_switch = ctk.CTkSwitch(
            global_hotkey_toggle_frame,
            text="Enable background recording (Ctrl+Shift+R)",
            command=self.on_global_hotkey_toggle
        )
        if self.settings_manager.get_setting("enable_global_hotkey", True):
            self.global_hotkey_switch.select()
        self.global_hotkey_switch.pack(side="left", padx=10)

        # Hotkey mode info
        hotkey_info = ctk.CTkLabel(
            hotkey_section,
            text="💡 Recording mode applies to both global (Ctrl+Shift+R) and local (Ctrl+Space) hotkeys",
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        hotkey_info.pack(anchor="w", padx=15, pady=(5, 15))

        # Appearance Settings
        appearance_section = ctk.CTkFrame(settings_scroll)
        appearance_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            appearance_section,
            text="Appearance",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Theme mode selection
        theme_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        theme_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(theme_frame, text="Theme Mode:", width=150).pack(side="left")
        self.theme_combo = ctk.CTkComboBox(
            theme_frame,
            values=["Dark", "Light", "System"],
            width=200,
            command=self.on_theme_change
        )
        current_theme = self.settings_manager.get_setting("appearance_mode", "dark")
        self.theme_combo.set(current_theme.capitalize())
        self.theme_combo.pack(side="left", padx=10)
        
        # Color scheme selection
        color_scheme_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        color_scheme_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(color_scheme_frame, text="Color Scheme:", width=150).pack(side="left")
        self.color_scheme_combo = ctk.CTkComboBox(
            color_scheme_frame,
            values=["Purple (Default)", "Ocean Blue", "Forest Green", "Dark Blue"],
            width=200,
            command=self.on_color_scheme_change
        )
        current_scheme = self.settings_manager.get_setting("color_scheme", "purple")
        scheme_names = {
            "purple": "Purple (Default)",
            "blue": "Ocean Blue",
            "green": "Forest Green",
            "dark-blue": "Dark Blue"
        }
        self.color_scheme_combo.set(scheme_names.get(current_scheme, "Purple (Default)"))
        self.color_scheme_combo.pack(side="left", padx=10)
        
        # Theme info label
        theme_info = ctk.CTkLabel(
            appearance_section,
            text="💡 Restart required for color scheme changes to fully apply",
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        theme_info.pack(anchor="w", padx=15, pady=(5, 15))
        
        # System Settings
        system_section = ctk.CTkFrame(settings_scroll)
        system_section.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            system_section,
            text="System",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        # Log viewer button
        log_viewer_frame = ctk.CTkFrame(system_section, fg_color="transparent")
        log_viewer_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(log_viewer_frame, text="Application Logs:", width=150).pack(side="left")
        self.log_viewer_button = ctk.CTkButton(
            log_viewer_frame,
            text="📋 View Logs",
            command=self.open_log_viewer,
            width=200
        )
        self.log_viewer_button.pack(side="left", padx=10)
        
        # Log level selection
        log_level_frame = ctk.CTkFrame(system_section, fg_color="transparent")
        log_level_frame.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(log_level_frame, text="Log Level:", width=150).pack(side="left")
        self.log_level_combo = ctk.CTkComboBox(
            log_level_frame,
            values=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            width=200,
            command=self.on_log_level_change
        )
        self.log_level_combo.set(self.settings_manager.get_setting("log_level", "INFO"))
        self.log_level_combo.pack(side="left", padx=10)
        
        # Log info label
        log_info = ctk.CTkLabel(
            system_section,
            text="💡 Logs help troubleshoot issues. Use DEBUG for detailed information.",
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        log_info.pack(anchor="w", padx=15, pady=(5, 15))
    
    def create_help_panel(self):
        """Create the help panel with documentation viewer"""
        self.help_panel = ctk.CTkFrame(self.main_content)
        
        # Configure grid
        self.help_panel.grid_columnconfigure(1, weight=1)
        self.help_panel.grid_rowconfigure(1, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self.help_panel, fg_color="transparent")
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="📚 Help & Documentation",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(side="left")
        
        # Open full help button
        full_help_btn = ctk.CTkButton(
            header_frame,
            text="Open Full Help Window",
            command=lambda: self.open_help(None),
            width=180,
            height=35
        )
        full_help_btn.pack(side="right")
        add_tooltip(full_help_btn, "Open help in a separate window (F1)")
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.help_panel,
            text="Quick reference guide and keyboard shortcuts",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0"
        )
        subtitle.grid(row=1, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 20))
        
        # Topics sidebar
        topics_frame = ctk.CTkFrame(self.help_panel, width=250)
        topics_frame.grid(row=2, column=0, sticky="nsew", padx=(20, 10), pady=(0, 20))
        topics_frame.grid_propagate(False)
        
        topics_label = ctk.CTkLabel(
            topics_frame,
            text="Help Topics",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        topics_label.pack(padx=15, pady=(15, 10), anchor="w")
        
        # Topics list
        topics_scroll = ctk.CTkScrollableFrame(topics_frame)
        topics_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        self.help_topic_buttons = {}
        topics = self.help_manager.get_help_topics()
        
        for key, title, icon in topics:
            btn = ctk.CTkButton(
                topics_scroll,
                text=f"{icon} {title}",
                command=lambda k=key: self.show_help_topic(k),
                height=35,
                font=ctk.CTkFont(size=12),
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w"
            )
            btn.pack(fill="x", pady=2)
            self.help_topic_buttons[key] = btn
        
        # Content area
        content_frame = ctk.CTkFrame(self.help_panel)
        content_frame.grid(row=2, column=1, sticky="nsew", padx=(10, 20), pady=(0, 20))
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(1, weight=1)
        
        # Content title
        self.help_content_title = ctk.CTkLabel(
            content_frame,
            text="",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w"
        )
        self.help_content_title.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))
        
        # Content text
        self.help_content_text = ctk.CTkTextbox(
            content_frame,
            font=ctk.CTkFont(size=13),
            wrap="word"
        )
        self.help_content_text.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Show getting started by default
        self.show_help_topic("getting_started")
    
    def show_help_topic(self, topic_key):
        """Show a specific help topic in the help panel"""
        content = self.help_manager.get_help_content(topic_key)
        
        if content:
            # Update title
            self.help_content_title.configure(text=f"{content['icon']} {content['title']}")
            
            # Update content
            self.help_content_text.configure(state="normal")
            self.help_content_text.delete("1.0", "end")
            self.help_content_text.insert("1.0", content['content'])
            self.help_content_text.configure(state="disabled")
            
            # Highlight active button
            for key, btn in self.help_topic_buttons.items():
                if key == topic_key:
                    btn.configure(fg_color=("gray75", "gray25"))
                else:
                    btn.configure(fg_color="transparent")
    
    def open_help(self, event=None):
        """Open the help dialog window"""
        HelpDialog(self, self.help_manager)
        
    def show_panel(self, panel_name):
        """Show the selected panel and hide others"""
        # Hide all panels
        self.record_panel.pack_forget()
        self.history_panel.pack_forget()
        self.dictionary_panel.pack_forget()
        self.edit_panel.pack_forget()
        self.settings_panel.pack_forget()
        self.help_panel.pack_forget()

        # Reset button colors
        for btn in self.nav_buttons.values():
            btn.configure(fg_color="transparent")

        # Show selected panel and highlight button
        if panel_name == "record":
            self.record_panel.pack(fill="both", expand=True)
            self.nav_buttons["record"].configure(fg_color=("#8d64ec", "#7e44e1"))
        elif panel_name == "history":
            self.history_panel.pack(fill="both", expand=True)
            self.nav_buttons["history"].configure(fg_color=("#8d64ec", "#7e44e1"))
            self.refresh_history()
        elif panel_name == "dictionary":
            self.dictionary_panel.pack(fill="both", expand=True)
            self.nav_buttons["dictionary"].configure(fg_color=("#8d64ec", "#7e44e1"))
            self.refresh_dictionary()
        elif panel_name == "edit":
            self.edit_panel.pack(fill="both", expand=True)
            self.nav_buttons["edit"].configure(fg_color=("#8d64ec", "#7e44e1"))
        elif panel_name == "settings":
            self.settings_panel.pack(fill="both", expand=True)
            self.nav_buttons["settings"].configure(fg_color=("#8d64ec", "#7e44e1"))
        elif panel_name == "help":
            self.help_panel.pack(fill="both", expand=True)
            self.nav_buttons["help"].configure(fg_color=("#8d64ec", "#7e44e1"))
    
    def on_keyboard_press(self, event):
        """Handle Ctrl+Spacebar press - start recording"""
        # Only start if not already holding the key and not already recording
        if not self.is_key_held and not self.is_recording:
            self.is_key_held = True
            self.start_recording()
        return "break"  # Prevent default behavior

    def on_keyboard_release(self, event):
        """Handle Spacebar release - stop recording"""
        # Only stop if we started via keyboard shortcut
        if self.is_key_held and self.is_recording:
            self.is_key_held = False
            self.stop_recording()
        return "break"  # Prevent default behavior

    def on_keyboard_toggle(self, event):
        """Handle Ctrl+Spacebar press - toggle recording on/off"""
        # Toggle recording state
        self.toggle_recording()
        return "break"  # Prevent default behavior

    def toggle_recording(self):
        """Toggle recording on/off (for button clicks)"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def pulse_recording_button(self, intensity=0):
        """Create a pulsing glow effect on the recording button"""
        if not self.is_recording:
            return  # Stop pulsing when not recording

        # Calculate color intensity for pulsing effect (smoother wave)
        from math import sin
        pulse = sin(intensity * 0.15) * 0.5 + 0.5  # 0 to 1 smooth wave

        # Interpolate between darker and brighter red
        dark_red = 0xef  # Base red from #ef4444
        bright_red = 0xff  # Brighter red
        current_red = int(dark_red + (bright_red - dark_red) * pulse)

        # Create hex color
        color = f"#{current_red:02x}4444"

        # Apply color
        self.record_button.configure(fg_color=color)

        # Continue animation
        self.after(50, lambda: self.pulse_recording_button(intensity + 1))

    def start_recording(self):
        """Start audio recording"""
        self.logger.info("Starting audio recording")
        self.is_recording = True
        self.recording_start_time = datetime.now()
        self.partial_transcription = ""

        # Update UI
        self.record_button.configure(text="⏹️", fg_color="#ef4444", hover_color="#dc2626")
        self.record_status_label.configure(text="Recording... Speak now")
        self.status_label.configure(text="● Recording", text_color="#ef4444")

        # Start pulsing animation
        self.pulse_recording_button()
        
        # Clear previous transcription
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", "🎙️ Recording in progress...\n\nSpeak now. Your words will appear here as you speak.\n\n")
        self.transcription_text.configure(state="disabled")
        
        # Disable buttons
        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        
        # Start recording in separate thread
        self.audio_recorder.start_recording()

        # Update tray icon to recording state
        self.tray_manager.update_icon_state('recording')

        # Start streaming transcription if enabled
        if self.streaming_enabled:
            self.transcription_engine.start_streaming_transcription(
                self.audio_recorder,
                self.on_streaming_update
            )

        # Start timer update
        self.update_timer()
    
    def stop_recording(self):
        """Stop audio recording and transcribe"""
        self.logger.info("Stopping audio recording")
        self.is_recording = False
        self.is_key_held = False  # Reset key held state

        # Stop streaming transcription if active
        if self.streaming_enabled:
            self.transcription_engine.stop_streaming_transcription()

        # Stop recording
        audio_file = self.audio_recorder.stop_recording()

        if audio_file and os.path.exists(audio_file):
            self.logger.info(f"Recording saved to: {audio_file}")
            # Update UI
            self.record_button.configure(text="🎤", fg_color=("#8d64ec", "#7e44e1"), hover_color=("#7e44e1", "#6f32ce"))
            self.record_status_label.configure(text="Finalizing transcription...")
            self.status_label.configure(text="● Processing", text_color="#fbbf24")

            # Update tray icon to processing state
            self.tray_manager.update_icon_state('processing')

            # Transcribe in separate thread (final pass for accuracy)
            threading.Thread(target=self.transcribe_audio, args=(audio_file,), daemon=True).start()
        else:
            self.logger.error("Recording failed - no audio file created")
            self.reset_recording_ui()
            error_msg = "Recording failed. Please check:\n• Microphone is connected and enabled\n• Correct device selected in Settings\n• Microphone permissions granted"
            self.show_action_feedback("✗ Recording failed - check microphone", "#ef4444")
            self.show_error(error_msg)
    
    def transcribe_audio(self, audio_file):
        """Transcribe audio file using Whisper (final pass for accuracy)"""
        try:
            # If streaming was enabled and we have partial transcription, show it
            if self.streaming_enabled and self.partial_transcription:
                self.transcription_text.configure(state="normal")
                self.transcription_text.delete("1.0", "end")
                self.transcription_text.insert("1.0", "✨ Finalizing transcription for accuracy...\n\n" + self.partial_transcription)
                self.transcription_text.configure(state="disabled")
            else:
                # Show processing message
                self.transcription_text.configure(state="normal")
                self.transcription_text.delete("1.0", "end")
                self.transcription_text.insert("1.0", "Transcribing... This may take a moment.\n\n")
                self.transcription_text.configure(state="disabled")
            
            # Transcribe (final pass for best accuracy)
            use_vad = self.settings_manager.get_setting("use_vad", True)
            use_diarization = self.settings_manager.get_setting("enable_diarization", False)
            num_speakers = self.settings_manager.get_setting("num_speakers", None)
            
            result = self.transcription_engine.transcribe(
                audio_file, 
                use_vad=use_vad,
                use_diarization=use_diarization,
                num_speakers=num_speakers
            )
            
            if result and 'text' in result:
                self.current_transcription = result['text'].strip()
                # Store segments for subtitle export and speaker data
                self.current_segments = result.get('segments', [])
                self.speaker_segments = result.get('speaker_segments', [])

                # Display transcription with speaker formatting if available
                if use_diarization and self.speaker_segments:
                    self.display_speaker_transcript()
                else:
                    # Regular display
                    self.transcription_text.configure(state="normal")
                    self.transcription_text.delete("1.0", "end")
                    self.transcription_text.insert("1.0", self.current_transcription)
                    self.transcription_text.configure(state="disabled")

                # Update word count
                self.update_word_count()

                # Enable buttons
                self.copy_button.configure(state="normal")
                self.export_button.configure(state="normal")
                self.clear_button.configure(state="normal")
                
                # Save to history if auto-save enabled
                if self.settings_manager.get_setting("autosave", True):
                    duration = (datetime.now() - self.recording_start_time).total_seconds()
                    self.history_manager.add_entry(
                        text=self.current_transcription,
                        duration=duration,
                        language=self.settings_manager.get_setting("language", "English")
                    )
                
                # Reset UI
                self.reset_recording_ui()
                
                # Show success feedback with speaker info if available
                if use_diarization and self.speaker_segments:
                    unique_speakers = self.transcription_engine.speaker_diarization.get_unique_speakers(self.speaker_segments)
                    self.show_action_feedback(f"✓ Transcription complete! ({len(unique_speakers)} speakers detected)", "#4ade80")
                else:
                    self.show_action_feedback("✓ Transcription complete!", "#4ade80")
            else:
                self.reset_recording_ui()
                self.show_action_feedback("✗ Transcription failed - try again", "#ef4444")
                self.show_error("Transcription failed. Please try recording again.")

        except Exception as e:
            self.reset_recording_ui()
            self.show_action_feedback(f"✗ Error: {str(e)[:50]}", "#ef4444")
            self.show_error(f"Transcription error: {str(e)}")
    
    def reset_recording_ui(self):
        """Reset recording UI to ready state"""
        self.record_status_label.configure(text="Click to start recording")
        self.status_label.configure(text="● Ready to Record", text_color="#4ade80")
        self.timer_label.configure(text="00:00")

        # Update tray icon to idle state
        self.tray_manager.update_icon_state('idle')
    
    def update_timer(self):
        """Update recording timer"""
        if self.is_recording and self.recording_start_time:
            elapsed = (datetime.now() - self.recording_start_time).total_seconds()
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            self.timer_label.configure(text=f"{minutes:02d}:{seconds:02d}")
            self.after(1000, self.update_timer)
    
    def copy_to_clipboard(self):
        """Copy transcription to clipboard"""
        if self.current_transcription:
            try:
                import pyperclip
                pyperclip.copy(self.current_transcription)
                self.show_action_feedback("✓ Copied to clipboard!", "#4ade80")
            except Exception as e:
                self.show_action_feedback(f"✗ Failed to copy: {str(e)}", "#ef4444")
    
    def export_transcription(self):
        """Export transcription to file"""
        if not self.current_transcription:
            self.show_action_feedback("✗ No transcription to export", "#ef4444")
            return

        # Get export format
        format_setting = self.settings_manager.get_setting("export_format", "Text (.txt)")

        if "txt" in format_setting.lower():
            extension = ".txt"
        elif "md" in format_setting.lower():
            extension = ".md"
        elif "docx" in format_setting.lower():
            extension = ".docx"
        elif "pdf" in format_setting.lower():
            extension = ".pdf"
        elif "srt" in format_setting.lower():
            extension = ".srt"
        elif "vtt" in format_setting.lower():
            extension = ".vtt"
        else:
            extension = ".json"

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"transcription_{timestamp}{extension}"
        filepath = os.path.join(os.path.dirname(__file__), "..", "exports", filename)

        try:
            # Ensure exports directory exists
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            # Write file based on format
            if extension == ".json":
                import json
                data = {
                    "text": self.current_transcription,
                    "timestamp": datetime.now().isoformat(),
                    "language": self.settings_manager.get_setting("language", "English")
                }
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            elif extension == ".md":
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# Transcription\n\n")
                    f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    f.write(f"**Language:** {self.settings_manager.get_setting('language', 'English')}\n\n")
                    f.write(f"---\n\n")
                    f.write(self.current_transcription)
            elif extension == ".docx":
                from docx import Document
                from docx.shared import Pt, RGBColor
                from docx.enum.text import WD_ALIGN_PARAGRAPH

                # Create document
                doc = Document()

                # Add title
                title = doc.add_heading('Transcription', 0)
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER

                # Add metadata section if timestamps are enabled
                if self.settings_manager.get_setting("include_timestamps", True):
                    # Add date
                    date_para = doc.add_paragraph()
                    date_run = date_para.add_run(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    date_run.bold = True
                    date_run.font.size = Pt(11)

                    # Add language
                    lang_para = doc.add_paragraph()
                    lang_run = lang_para.add_run(f"Language: {self.settings_manager.get_setting('language', 'English')}")
                    lang_run.bold = True
                    lang_run.font.size = Pt(11)

                    # Add separator
                    doc.add_paragraph('_' * 50)

                # Add transcription content
                content_para = doc.add_paragraph(self.current_transcription)
                content_para.style = 'Normal'
                for run in content_para.runs:
                    run.font.size = Pt(12)

                # Save document
                doc.save(filepath)
            elif extension == ".pdf":
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
                from reportlab.lib.enums import TA_CENTER, TA_LEFT
                from reportlab.pdfgen import canvas

                # Create PDF document
                doc = SimpleDocTemplate(
                    filepath,
                    pagesize=letter,
                    rightMargin=72,
                    leftMargin=72,
                    topMargin=72,
                    bottomMargin=72
                )

                # Container for PDF elements
                story = []

                # Get styles
                styles = getSampleStyleSheet()

                # Create custom title style
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=24,
                    textColor='#000000',
                    spaceAfter=30,
                    alignment=TA_CENTER,
                    fontName='Helvetica-Bold'
                )

                # Create custom metadata style
                metadata_style = ParagraphStyle(
                    'Metadata',
                    parent=styles['Normal'],
                    fontSize=11,
                    textColor='#333333',
                    spaceAfter=6,
                    fontName='Helvetica-Bold'
                )

                # Create custom body style
                body_style = ParagraphStyle(
                    'CustomBody',
                    parent=styles['Normal'],
                    fontSize=12,
                    textColor='#000000',
                    spaceAfter=12,
                    alignment=TA_LEFT,
                    fontName='Helvetica',
                    leading=16
                )

                # Add title
                title = Paragraph("Transcription", title_style)
                story.append(title)
                story.append(Spacer(1, 0.2 * inch))

                # Add metadata if timestamps are enabled
                if self.settings_manager.get_setting("include_timestamps", True):
                    date_text = f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    date_para = Paragraph(date_text, metadata_style)
                    story.append(date_para)

                    lang_text = f"<b>Language:</b> {self.settings_manager.get_setting('language', 'English')}"
                    lang_para = Paragraph(lang_text, metadata_style)
                    story.append(lang_para)

                    story.append(Spacer(1, 0.3 * inch))

                # Add transcription content
                # Split into paragraphs and handle line breaks
                paragraphs = self.current_transcription.split('\n')
                for para_text in paragraphs:
                    if para_text.strip():
                        # Escape special characters for reportlab
                        para_text = para_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                        para = Paragraph(para_text, body_style)
                        story.append(para)
                    else:
                        # Add spacing for empty lines
                        story.append(Spacer(1, 0.1 * inch))

                # Build PDF
                doc.build(story)
            elif extension == ".srt":
                # Export as SRT subtitle format
                srt_content = self.generate_srt_subtitle()
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(srt_content)
            elif extension == ".vtt":
                # Export as VTT subtitle format
                vtt_content = self.generate_vtt_subtitle()
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(vtt_content)
            else:
                with open(filepath, 'w', encoding='utf-8') as f:
                    if self.settings_manager.get_setting("include_timestamps", True):
                        f.write(f"Transcription - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"Language: {self.settings_manager.get_setting('language', 'English')}\n")
                        f.write("-" * 50 + "\n\n")
                    f.write(self.current_transcription)

            # Get absolute path for display
            abs_path = os.path.abspath(filepath)
            self.show_action_feedback(f"✓ Exported to: {abs_path}", "#4ade80")
            print(f"INFO: Exported to: {abs_path}")

        except Exception as e:
            self.show_action_feedback(f"✗ Export failed: {str(e)}", "#ef4444")
    
    def generate_srt_subtitle(self):
        """
        Generate SRT (SubRip) subtitle format from transcription segments.
        
        SRT Format:
        1
        00:00:00,000 --> 00:00:05,000
        First subtitle text
        
        2
        00:00:05,000 --> 00:00:10,000
        Second subtitle text
        
        Returns:
            String containing SRT formatted subtitles
        """
        if not self.current_segments:
            # If no segments available, create a single subtitle with the full text
            return f"1\n00:00:00,000 --> 00:00:10,000\n{self.current_transcription}\n\n"
        
        srt_lines = []
        
        for i, segment in enumerate(self.current_segments, start=1):
            # Get segment timing
            start_time = segment.get('start', 0)
            end_time = segment.get('end', start_time + 5)
            text = segment.get('text', '').strip()
            
            if not text:
                continue
            
            # Format timestamps as HH:MM:SS,mmm
            start_formatted = self.format_srt_timestamp(start_time)
            end_formatted = self.format_srt_timestamp(end_time)
            
            # Add subtitle entry
            srt_lines.append(f"{i}")
            srt_lines.append(f"{start_formatted} --> {end_formatted}")
            srt_lines.append(text)
            srt_lines.append("")  # Empty line between entries
        
        return "\n".join(srt_lines)
    
    def format_srt_timestamp(self, seconds):
        """
        Format seconds as SRT timestamp: HH:MM:SS,mmm
        
        Args:
            seconds: Time in seconds (float)
            
        Returns:
            Formatted timestamp string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    def generate_vtt_subtitle(self):
        """
        Generate VTT (WebVTT) subtitle format from transcription segments.
        
        VTT Format:
        WEBVTT
        
        00:00:00.000 --> 00:00:05.000
        First subtitle text
        
        00:00:05.000 --> 00:00:10.000
        Second subtitle text
        
        Returns:
            String containing VTT formatted subtitles
        """
        vtt_lines = ["WEBVTT", ""]
        
        if not self.current_segments:
            # If no segments available, create a single subtitle with the full text
            vtt_lines.append("00:00:00.000 --> 00:00:10.000")
            vtt_lines.append(self.current_transcription)
            vtt_lines.append("")
            return "\n".join(vtt_lines)
        
        for segment in self.current_segments:
            # Get segment timing
            start_time = segment.get('start', 0)
            end_time = segment.get('end', start_time + 5)
            text = segment.get('text', '').strip()
            
            if not text:
                continue
            
            # Format timestamps as HH:MM:SS.mmm
            start_formatted = self.format_vtt_timestamp(start_time)
            end_formatted = self.format_vtt_timestamp(end_time)
            
            # Add subtitle entry
            vtt_lines.append(f"{start_formatted} --> {end_formatted}")
            vtt_lines.append(text)
            vtt_lines.append("")  # Empty line between entries
        
        return "\n".join(vtt_lines)
    
    def format_vtt_timestamp(self, seconds):
        """
        Format seconds as VTT timestamp: HH:MM:SS.mmm
        
        Args:
            seconds: Time in seconds (float)
            
        Returns:
            Formatted timestamp string
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"
    
    def clear_transcription(self):
        """Clear current transcription"""
        self.current_transcription = ""
        self.current_segments = []
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", "Your transcription will appear here...")
        self.transcription_text.configure(state="disabled")

        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")

        self.update_word_count()
        self.show_action_feedback("✓ Transcription cleared", "#fbbf24")
    
    def refresh_history(self):
        """Refresh history list with search and filter support"""
        # Clear existing items
        for widget in self.history_scrollable.winfo_children():
            widget.destroy()
        
        # Update language filter options
        self.update_history_language_filter()
        
        # Get search query and filters
        search_query = self.history_search_entry.get() if hasattr(self, 'history_search_entry') else ""
        language_filter = self.history_language_filter.get() if hasattr(self, 'history_language_filter') else "All Languages"
        date_from_str = self.history_date_from.get() if hasattr(self, 'history_date_from') else ""
        date_to_str = self.history_date_to.get() if hasattr(self, 'history_date_to') else ""
        duration_filter = self.history_duration_filter.get() if hasattr(self, 'history_duration_filter') else "All Durations"
        sort_option = self.history_sort_option.get() if hasattr(self, 'history_sort_option') else "Newest First"
        
        # Parse dates
        date_from = None
        date_to = None
        
        if date_from_str:
            try:
                date_from = datetime.strptime(date_from_str, "%Y-%m-%d")
            except ValueError:
                pass  # Invalid date format, ignore
        
        if date_to_str:
            try:
                date_to = datetime.strptime(date_to_str, "%Y-%m-%d")
            except ValueError:
                pass  # Invalid date format, ignore
        
        # Get filtered entries
        if search_query or language_filter != "All Languages" or date_from or date_to:
            entries = self.history_manager.search_entries(
                query=search_query,
                language=language_filter if language_filter != "All Languages" else None,
                date_from=date_from,
                date_to=date_to
            )
        else:
            entries = self.history_manager.get_entries()
        
        # Apply duration filter
        if duration_filter != "All Durations":
            entries = self.filter_by_duration(entries, duration_filter)
        
        # Apply sorting
        entries = self.sort_history_entries(entries, sort_option)
        
        # Update count label
        total_entries = len(self.history_manager.get_entries())
        filtered_count = len(entries)
        
        if filtered_count == total_entries:
            self.history_count_label.configure(text=f"{total_entries} entries")
        else:
            self.history_count_label.configure(text=f"{filtered_count} of {total_entries} entries")
        
        # Display entries or empty message
        if not entries:
            if total_entries == 0:
                no_history = ctk.CTkLabel(
                    self.history_scrollable,
                    text="No transcription history yet.\nStart recording to create your first transcription!",
                    font=ctk.CTkFont(size=14),
                    text_color="#b0b0b0"
                )
                no_history.pack(pady=50)
            else:
                no_results = ctk.CTkLabel(
                    self.history_scrollable,
                    text="No results found.\nTry adjusting your search or filters.",
                    font=ctk.CTkFont(size=14),
                    text_color="#b0b0b0"
                )
                no_results.pack(pady=50)
        else:
            for entry in entries:
                self.create_history_item(entry)
    
    def create_history_item(self, entry):
        """Create a history item widget"""
        item_frame = ctk.CTkFrame(self.history_scrollable)
        item_frame.pack(fill="x", pady=5, padx=5)
        
        # Date and time
        date_label = ctk.CTkLabel(
            item_frame,
            text=entry['timestamp'],
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        date_label.pack(anchor="w", padx=10, pady=(10, 2))
        
        # Preview text
        preview = entry['text'][:100] + "..." if len(entry['text']) > 100 else entry['text']
        text_label = ctk.CTkLabel(
            item_frame,
            text=preview,
            font=ctk.CTkFont(size=13),
            anchor="w",
            justify="left"
        )
        text_label.pack(anchor="w", padx=10, pady=(0, 5))
        
        # Duration and language
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        duration_text = f"⏱️ {entry['duration']}"
        duration_label = ctk.CTkLabel(
            info_frame,
            text=duration_text,
            font=ctk.CTkFont(size=11),
            text_color="#8d64ec"
        )
        duration_label.pack(side="left")
        
        lang_label = ctk.CTkLabel(
            info_frame,
            text=f"🌐 {entry.get('language', 'Unknown')}",
            font=ctk.CTkFont(size=11),
            text_color="#b0b0b0"
        )
        lang_label.pack(side="left", padx=(10, 0))
        
        # View button
        view_btn = ctk.CTkButton(
            info_frame,
            text="View",
            width=60,
            height=25,
            command=lambda e=entry: self.view_history_item(e)
        )
        view_btn.pack(side="right")
        
        # Delete button
        delete_btn = ctk.CTkButton(
            info_frame,
            text="🗑️",
            width=30,
            height=25,
            fg_color="gray",
            hover_color="darkgray",
            command=lambda e=entry: self.delete_history_item(e)
        )
        delete_btn.pack(side="right", padx=(0, 5))
    
    def view_history_item(self, entry):
        """View a history item"""
        self.current_transcription = entry['text']

        # Switch to record panel
        self.show_panel("record")

        # Display transcription
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", self.current_transcription)
        self.transcription_text.configure(state="disabled")

        # Update word count
        self.update_word_count()

        # Enable buttons
        self.copy_button.configure(state="normal")
        self.export_button.configure(state="normal")
        self.clear_button.configure(state="normal")
    
    def delete_history_item(self, entry):
        """Delete a history item"""
        self.history_manager.delete_entry(entry['id'])
        self.refresh_history()
    
    def clear_history_search(self):
        """Clear the search query"""
        self.history_search_entry.delete(0, "end")
        self.refresh_history()
    
    def filter_by_duration(self, entries, duration_filter):
        """
        Filter history entries by duration.
        
        Args:
            entries: List of history entries
            duration_filter: Duration filter option string
            
        Returns:
            Filtered list of entries
        """
        if duration_filter == "All Durations":
            return entries
        
        filtered = []
        for entry in entries:
            duration_seconds = self.parse_duration_to_seconds(entry.get('duration', '0s'))
            
            if duration_filter == "< 30 seconds" and duration_seconds < 30:
                filtered.append(entry)
            elif duration_filter == "30s - 1 min" and 30 <= duration_seconds < 60:
                filtered.append(entry)
            elif duration_filter == "1 - 5 min" and 60 <= duration_seconds < 300:
                filtered.append(entry)
            elif duration_filter == "5 - 10 min" and 300 <= duration_seconds < 600:
                filtered.append(entry)
            elif duration_filter == "> 10 min" and duration_seconds >= 600:
                filtered.append(entry)
        
        return filtered
    
    def parse_duration_to_seconds(self, duration_str):
        """
        Parse duration string to seconds.
        
        Args:
            duration_str: Duration string (e.g., "1m 30s", "45s", "2h 15m")
            
        Returns:
            Duration in seconds
        """
        try:
            total_seconds = 0
            
            # Parse hours
            if 'h' in duration_str:
                hours_part = duration_str.split('h')[0].strip()
                total_seconds += int(hours_part) * 3600
                duration_str = duration_str.split('h')[1].strip()
            
            # Parse minutes
            if 'm' in duration_str:
                minutes_part = duration_str.split('m')[0].strip()
                total_seconds += int(minutes_part) * 60
                duration_str = duration_str.split('m')[1].strip()
            
            # Parse seconds
            if 's' in duration_str:
                seconds_part = duration_str.split('s')[0].strip()
                total_seconds += int(seconds_part)
            
            return total_seconds
        except:
            return 0
    
    def sort_history_entries(self, entries, sort_option):
        """
        Sort history entries based on the selected option.
        
        Args:
            entries: List of history entries
            sort_option: Sort option string
            
        Returns:
            Sorted list of entries
        """
        if sort_option == "Newest First":
            # Already sorted by default (newest first)
            return entries
        elif sort_option == "Oldest First":
            return list(reversed(entries))
        elif sort_option == "Longest First":
            return sorted(entries, key=lambda e: self.parse_duration_to_seconds(e.get('duration', '0s')), reverse=True)
        elif sort_option == "Shortest First":
            return sorted(entries, key=lambda e: self.parse_duration_to_seconds(e.get('duration', '0s')))
        elif sort_option == "A-Z":
            return sorted(entries, key=lambda e: e.get('text', '').lower())
        elif sort_option == "Z-A":
            return sorted(entries, key=lambda e: e.get('text', '').lower(), reverse=True)
        else:
            return entries
    
    def clear_history_filters(self):
        """Clear all history filters"""
        self.history_search_entry.delete(0, "end")
        self.history_language_filter.set("All Languages")
        self.history_date_from.delete(0, "end")
        self.history_date_to.delete(0, "end")
        self.history_duration_filter.set("All Durations")
        self.history_sort_option.set("Newest First")
        self.refresh_history()
    
    def update_history_language_filter(self):
        """Update the language filter dropdown with available languages"""
        # Get unique languages from history
        entries = self.history_manager.get_entries()
        languages = set()
        for entry in entries:
            lang = entry.get('language', 'Unknown')
            if lang:
                languages.add(lang)
        
        # Sort languages and add "All Languages" option
        language_options = ["All Languages"] + sorted(list(languages))
        
        # Update dropdown values
        current_value = self.history_language_filter.get()
        self.history_language_filter.configure(values=language_options)
        
        # Restore previous selection if still valid
        if current_value not in language_options:
            self.history_language_filter.set("All Languages")
    
    # Settings callbacks
    def on_language_change(self, value):
        self.settings_manager.set_setting("language", value)
    
    def on_model_change(self, value):
        self.settings_manager.set_setting("model", value)
        # Reload transcription engine with new model
        self.transcription_engine = TranscriptionEngine(self.settings_manager, self.dictionary_manager)
    
    def on_autosave_change(self):
        value = self.autosave_switch.get() == 1
        self.settings_manager.set_setting("autosave", value)
    
    def on_streaming_change(self):
        """Handle streaming transcription toggle"""
        self.streaming_enabled = self.streaming_switch.get() == 1
        status = "enabled" if self.streaming_enabled else "disabled"
        print(f"Real-time transcription {status}")
    
    def on_device_change(self, value):
        self.settings_manager.set_setting("audio_device", value)
        self.update_device_indicator()

    def update_device_indicator(self):
        """Update the device indicator in the sidebar"""
        device_name = self.settings_manager.get_setting("audio_device", "Default")
        # Truncate if too long
        if len(device_name) > 30:
            device_name = device_name[:27] + "..."
        self.device_label.configure(text=f"🎤 {device_name}")

    def update_word_count(self):
        """Update word count label"""
        if self.current_transcription:
            word_count = len(self.current_transcription.split())
            char_count = len(self.current_transcription)
            self.word_count_label.configure(text=f"{word_count} words • {char_count} chars")
        else:
            self.word_count_label.configure(text="")
    
    def on_samplerate_change(self, value):
        rate = int(value.split()[0])
        self.settings_manager.set_setting("sample_rate", rate)
    
    def on_format_change(self, value):
        self.settings_manager.set_setting("export_format", value)
    
    def on_timestamp_change(self):
        value = self.timestamp_switch.get() == 1
        self.settings_manager.set_setting("include_timestamps", value)
    
    def on_vad_change(self):
        """Handle VAD toggle"""
        value = self.vad_switch.get() == 1
        self.settings_manager.set_setting("use_vad", value)
        status = "enabled" if value else "disabled"
        print(f"Voice Activity Detection {status}")
    
    def on_vad_sensitivity_change(self, value):
        """Handle VAD sensitivity change"""
        self.settings_manager.set_setting("vad_sensitivity", value)
        print(f"VAD sensitivity set to: {value}")
    
    def on_diarization_change(self):
        """Handle speaker diarization toggle"""
        value = self.diarization_switch.get() == 1
        self.settings_manager.set_setting("enable_diarization", value)
        status = "enabled" if value else "disabled"
        print(f"Speaker diarization {status}")
    
    def on_theme_change(self, value):
        """Handle theme mode change (Dark/Light/System)"""
        theme_name = value.lower()
        self.theme_manager.apply_theme(theme_name)
        print(f"Theme changed to: {value}")
    
    def on_color_scheme_change(self, value):
        """Handle color scheme change"""
        # Map display names to scheme keys
        scheme_map = {
            "Purple (Default)": "purple",
            "Ocean Blue": "blue",
            "Forest Green": "green",
            "Dark Blue": "dark-blue"
        }
        scheme_key = scheme_map.get(value, "purple")
        self.theme_manager.apply_color_scheme(scheme_key)
        print(f"Color scheme changed to: {value}")
        print("Note: Restart the application for color scheme changes to fully apply")

    def on_recording_mode_change(self, value):
        """Handle recording mode change (Toggle/Hold)"""
        # Map display value to setting value
        mode = "toggle" if "Toggle" in value else "hold"
        self.settings_manager.set_setting("recording_mode", mode)

        # Reload hotkey manager to apply new mode
        self.hotkey_manager.reload_hotkeys()

        # Update local hotkey bindings
        self.update_local_hotkey_bindings()

        # Update UI hints
        hint_text = "⌨️ Press Ctrl+Space to toggle" if mode == "toggle" else "⌨️ Hold Ctrl+Space to record"
        self.shortcut_hint_label.configure(text=hint_text)

        self.logger.info(f"Recording mode changed to: {mode}")
        print(f"Recording mode changed to: {mode.capitalize()}")
        print(f"Mode applies to both Ctrl+Shift+R (global) and Ctrl+Space (local) hotkeys")

    def on_global_hotkey_toggle(self):
        """Handle global hotkey enable/disable toggle"""
        enabled = self.global_hotkey_switch.get() == 1
        self.settings_manager.set_setting("enable_global_hotkey", enabled)

        # Reload hotkey manager
        if enabled:
            self.hotkey_manager.start_listening()
        else:
            self.hotkey_manager.stop_listening()

        status = "enabled" if enabled else "disabled"
        self.logger.info(f"Global hotkey {status}")
        print(f"Global hotkey (Ctrl+Shift+R) {status}")

    def update_local_hotkey_bindings(self):
        """Update local hotkey bindings based on recording mode"""
        recording_mode = self.settings_manager.get_setting("recording_mode", "toggle")

        # Unbind existing handlers
        self.unbind("<Control-space>")
        self.unbind("<KeyRelease-space>")

        if recording_mode == "hold":
            # Hold mode: bind press and release
            self.bind("<Control-space>", self.on_keyboard_press)
            self.bind("<KeyRelease-space>", self.on_keyboard_release)
            self.logger.info("Local hotkey set to hold mode")
        else:
            # Toggle mode: bind only press for toggle
            self.bind("<Control-space>", self.on_keyboard_toggle)
            self.logger.info("Local hotkey set to toggle mode")

    def open_log_viewer(self):
        """Open the log viewer dialog"""
        self.logger.info("Opening log viewer")
        try:
            LogViewerDialog(self, self.logging_manager)
        except Exception as e:
            self.logger.error(f"Failed to open log viewer: {e}", exc_info=True)
            messagebox.showerror("Error", f"Failed to open log viewer: {str(e)}")
    
    def on_log_level_change(self, value):
        """Handle log level change"""
        self.logging_manager.set_level(value)
        self.settings_manager.set_setting("log_level", value)
        self.logger.info(f"Log level changed to: {value}")
        print(f"Log level changed to: {value}")
        
        if value:
            # Show info about HuggingFace token requirement
            self.show_action_feedback("Speaker diarization enabled. Requires HuggingFace token.", "#4ade80")
    
    def on_num_speakers_change(self, value):
        """Handle number of speakers change"""
        if value == "Auto-detect":
            self.settings_manager.set_setting("num_speakers", None)
        else:
            self.settings_manager.set_setting("num_speakers", int(value))
        print(f"Number of speakers set to: {value}")
    
    def on_color_coded_change(self):
        """Handle color-coded display toggle"""
        value = self.color_coded_switch.get() == 1
        self.settings_manager.set_setting("color_coded_speakers", value)
        status = "enabled" if value else "disabled"
        print(f"Color-coded speaker display {status}")
        
        # Refresh current transcription display if we have speaker data
        if self.speaker_segments:
            self.display_speaker_transcript()
    
    def open_speaker_names_dialog(self):
        """Open dialog to customize speaker names"""
        # Create dialog window
        dialog = ctk.CTkToplevel(self)
        dialog.title("Customize Speaker Names")
        dialog.geometry("600x500")
        dialog.resizable(False, False)
        
        # Center on main window
        dialog.transient(self)
        dialog.grab_set()
        
        # Header
        header_label = ctk.CTkLabel(
            dialog,
            text="Customize Speaker Names",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header_label.pack(pady=(20, 10))
        
        # Info text
        info_label = ctk.CTkLabel(
            dialog,
            text="Assign custom names to speakers detected in your transcriptions.\nChanges apply to future transcriptions.",
            font=ctk.CTkFont(size=12),
            text_color="#b0b0b0"
        )
        info_label.pack(pady=(0, 20))
        
        # Get current speaker names from transcription engine
        current_names = self.transcription_engine.get_speaker_names()
        
        # Create scrollable frame for speaker entries
        scroll_frame = ctk.CTkScrollableFrame(dialog, width=550, height=300)
        scroll_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Speaker name entries
        speaker_entries = {}
        default_speakers = ["SPEAKER_00", "SPEAKER_01", "SPEAKER_02", "SPEAKER_03", "SPEAKER_04", "SPEAKER_05"]
        
        for i, speaker_id in enumerate(default_speakers):
            frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            frame.pack(fill="x", pady=5, padx=10)
            
            # Speaker ID label
            id_label = ctk.CTkLabel(
                frame,
                text=f"{speaker_id}:",
                width=120,
                anchor="w",
                font=ctk.CTkFont(size=13)
            )
            id_label.pack(side="left", padx=5)
            
            # Name entry
            entry = ctk.CTkEntry(
                frame,
                width=300,
                placeholder_text=f"e.g., Speaker {i+1}, John, Host, etc."
            )
            entry.pack(side="left", padx=5)
            
            # Set current value if exists
            if speaker_id in current_names:
                entry.insert(0, current_names[speaker_id])
            
            speaker_entries[speaker_id] = entry
        
        # Button frame
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(pady=20)
        
        def save_names():
            """Save speaker names"""
            for speaker_id, entry in speaker_entries.items():
                name = entry.get().strip()
                if name:
                    self.transcription_engine.set_speaker_name(speaker_id, name)
            
            self.show_action_feedback("Speaker names saved", "#4ade80")
            dialog.destroy()
        
        def clear_names():
            """Clear all speaker names"""
            self.transcription_engine.clear_speaker_names()
            for entry in speaker_entries.values():
                entry.delete(0, "end")
            self.show_action_feedback("Speaker names cleared", "#4ade80")
        
        # Save button
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Names",
            command=save_names,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        save_btn.pack(side="left", padx=10)
        
        # Clear button
        clear_btn = ctk.CTkButton(
            button_frame,
            text="Clear All",
            command=clear_names,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="gray",
            hover_color="darkgray"
        )
        clear_btn.pack(side="left", padx=10)
        
        # Close button
        close_btn = ctk.CTkButton(
            button_frame,
            text="Close",
            command=dialog.destroy,
            width=140,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        close_btn.pack(side="left", padx=10)
    
    def display_speaker_transcript(self):
        """Display transcription with speaker labels and color coding"""
        try:
            if not self.current_segments or not self.speaker_segments:
                return
            
            # Check if color coding is enabled
            color_coded = self.settings_manager.get_setting("color_coded_speakers", True)
            include_timestamps = self.settings_manager.get_setting("include_timestamps", True)
            
            # Define speaker colors
            speaker_color_palette = [
                "#8d64ec",  # Purple
                "#3b82f6",  # Blue
                "#10b981",  # Green
                "#f59e0b",  # Amber
                "#ef4444",  # Red
                "#ec4899",  # Pink
            ]
            
            # Get unique speakers and assign colors
            unique_speakers = self.transcription_engine.speaker_diarization.get_unique_speakers(self.speaker_segments)
            self.speaker_colors = {}
            for i, speaker in enumerate(unique_speakers):
                self.speaker_colors[speaker] = speaker_color_palette[i % len(speaker_color_palette)]
            
            # Get speaker names
            speaker_names = self.transcription_engine.get_speaker_names()
            
            # Clear and prepare text widget
            self.transcription_text.configure(state="normal")
            self.transcription_text.delete("1.0", "end")
            
            # Configure tags for each speaker color
            if color_coded:
                for speaker, color in self.speaker_colors.items():
                    self.transcription_text.tag_config(speaker, foreground=color, font=ctk.CTkFont(size=13, weight="bold"))
            
            # Group segments by speaker
            current_speaker = None
            current_text = []
            
            for seg in self.current_segments:
                speaker_id = seg.get('speaker', 'UNKNOWN')
                speaker_name = speaker_names.get(speaker_id, speaker_id)
                text = seg.get('text', '').strip()
                
                if not text:
                    continue
                
                # If speaker changed, output previous speaker's text
                if current_speaker and speaker_name != current_speaker:
                    # Insert speaker label
                    if color_coded:
                        # Find the original speaker ID for this name
                        speaker_id_for_color = speaker_id
                        for sid, sname in speaker_names.items():
                            if sname == current_speaker:
                                speaker_id_for_color = sid
                                break
                        
                        self.transcription_text.insert("end", f"{current_speaker}: ", speaker_id_for_color)
                    else:
                        self.transcription_text.insert("end", f"{current_speaker}: ")
                    
                    # Insert text
                    self.transcription_text.insert("end", ' '.join(current_text) + "\n\n")
                    current_text = []
                
                current_speaker = speaker_name
                
                # Add timestamp if requested
                if include_timestamps:
                    start = seg.get('start', 0)
                    timestamp = self._format_timestamp(start)
                    current_text.append(f"[{timestamp}] {text}")
                else:
                    current_text.append(text)
            
            # Add final speaker's text
            if current_speaker and current_text:
                # Find speaker ID for color
                speaker_id_for_color = current_speaker
                for sid, sname in speaker_names.items():
                    if sname == current_speaker:
                        speaker_id_for_color = sid
                        break
                
                if color_coded and speaker_id_for_color in self.speaker_colors:
                    self.transcription_text.insert("end", f"{current_speaker}: ", speaker_id_for_color)
                else:
                    self.transcription_text.insert("end", f"{current_speaker}: ")
                
                self.transcription_text.insert("end", ' '.join(current_text))
            
            self.transcription_text.configure(state="disabled")
            
        except Exception as e:
            print(f"Error displaying speaker transcript: {e}")
            import traceback
            traceback.print_exc()
            
            # Fallback to regular display
            self.transcription_text.configure(state="normal")
            self.transcription_text.delete("1.0", "end")
            self.transcription_text.insert("1.0", self.current_transcription)
            self.transcription_text.configure(state="disabled")
    
    def _format_timestamp(self, seconds):
        """Format seconds as HH:MM:SS"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def show_action_feedback(self, message, color="#4ade80"):
        """Show temporary feedback message for actions"""
        self.action_status_label.configure(text=message, text_color=color)
        # Clear message after 5 seconds
        self.after(5000, lambda: self.action_status_label.configure(text=""))

    def show_info(self, message):
        """Show info message"""
        dialog = ctk.CTkInputDialog(text=message, title="Info")
        dialog.destroy()  # Auto close
        print(f"INFO: {message}")

    def show_error(self, message):
        """Show error message"""
        print(f"ERROR: {message}")
        # In a real app, use CTkMessagebox or similar
    
    def on_streaming_update(self, partial_text, is_final):
        """
        Callback for streaming transcription updates
        
        Args:
            partial_text: The partial transcription text
            is_final: Whether this is the final update
        """
        try:
            # Update UI on main thread
            self.after(0, self._update_streaming_ui, partial_text, is_final)
        except Exception as e:
            print(f"Error in streaming update: {e}")
    
    def _update_streaming_ui(self, partial_text, is_final):
        """Update UI with streaming transcription (runs on main thread)"""
        try:
            if not partial_text:
                return
            
            self.partial_transcription = partial_text
            
            # Update transcription display
            self.transcription_text.configure(state="normal")
            self.transcription_text.delete("1.0", "end")
            
            if is_final:
                # Final update - show complete text
                self.transcription_text.insert("1.0", partial_text)
            else:
                # Partial update - show with indicator
                header = "🎙️ Live Transcription (updating as you speak)...\n\n"
                self.transcription_text.insert("1.0", header + partial_text)
            
            self.transcription_text.configure(state="disabled")
            
            # Auto-scroll to end
            self.transcription_text.see("end")
            
        except Exception as e:
            print(f"Error updating streaming UI: {e}")
    
    def update_word_count(self):
        """Update word count display"""
        if self.current_transcription:
            word_count = len(self.current_transcription.split())
            self.word_count_label.configure(text=f"{word_count} words")
        else:
            self.word_count_label.configure(text="")
    
    # Dictionary Management Methods
    
    def refresh_dictionary(self):
        """Refresh the dictionary entries display"""
        # Clear existing entries
        for widget in self.dict_scroll_frame.winfo_children():
            widget.destroy()
        
        # Get search query
        search_query = self.dict_search_entry.get().strip()
        
        # Get sort order
        sort_map = {
            "Word": "word",
            "Created": "created",
            "Usage": "usage_count"
        }
        sort_by = sort_map.get(self.dict_sort_var.get(), "word")
        
        # Get entries
        if search_query:
            entries = self.dictionary_manager.search_entries(search_query)
            entries = sorted(entries, key=lambda x: x.get(sort_by, ""))
        else:
            entries = self.dictionary_manager.get_entries(sort_by=sort_by)
        
        # Update statistics
        stats = self.dictionary_manager.get_statistics()
        self.dict_stats_label.configure(text=f"{stats['total_entries']} entries")
        
        # Display entries
        if not entries:
            empty_label = ctk.CTkLabel(
                self.dict_scroll_frame,
                text="No dictionary entries yet.\nAdd custom words to improve transcription accuracy.",
                font=ctk.CTkFont(size=14),
                text_color="#b0b0b0"
            )
            empty_label.pack(pady=50)
        else:
            for entry in entries:
                self.create_dictionary_item(entry)
    
    def create_dictionary_item(self, entry):
        """Create a dictionary entry item widget"""
        item_frame = ctk.CTkFrame(self.dict_scroll_frame)
        item_frame.pack(fill="x", pady=5, padx=5)
        
        # Left side - entry info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=10)
        
        # Word and replacement
        word_text = entry["word"]
        if entry.get("replacement") and entry["replacement"] != entry["word"]:
            word_text += f" → {entry['replacement']}"
        
        word_label = ctk.CTkLabel(
            info_frame,
            text=word_text,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        word_label.pack(anchor="w")
        
        # Details line
        details = []
        if entry.get("phonetic"):
            details.append(f"🔊 {entry['phonetic']}")
        if entry.get("case_sensitive"):
            details.append("Case sensitive")
        if entry.get("usage_count", 0) > 0:
            details.append(f"Used {entry['usage_count']}x")
        
        if details:
            details_label = ctk.CTkLabel(
                info_frame,
                text=" • ".join(details),
                font=ctk.CTkFont(size=11),
                text_color="#b0b0b0",
                anchor="w"
            )
            details_label.pack(anchor="w", pady=(2, 0))
        
        # Created date
        if entry.get("created"):
            date_label = ctk.CTkLabel(
                info_frame,
                text=f"Added: {entry['created']}",
                font=ctk.CTkFont(size=10),
                text_color="#b0b0b0",
                anchor="w"
            )
            date_label.pack(anchor="w", pady=(2, 0))
        
        # Right side - action buttons
        button_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        button_frame.pack(side="right", padx=10)
        
        edit_btn = ctk.CTkButton(
            button_frame,
            text="✏️ Edit",
            command=lambda e=entry: self.edit_dictionary_entry(e),
            width=80,
            height=30,
            fg_color="transparent",
            border_width=1,
            border_color=("#8d64ec", "#7e44e1")
        )
        edit_btn.pack(side="left", padx=5)
        
        delete_btn = ctk.CTkButton(
            button_frame,
            text="🗑️",
            command=lambda e=entry: self.delete_dictionary_entry(e),
            width=40,
            height=30,
            fg_color=("#ef4444", "#dc2626"),
            hover_color=("#dc2626", "#b91c1c")
        )
        delete_btn.pack(side="left", padx=5)
    
    def add_dictionary_entry(self):
        """Add a new dictionary entry"""
        word = self.dict_word_entry.get().strip()
        replacement = self.dict_replacement_entry.get().strip()
        phonetic = self.dict_phonetic_entry.get().strip()
        case_sensitive = self.dict_case_var.get()
        
        if not word:
            self.show_action_feedback("Please enter a word", "#ef4444")
            return
        
        # Add entry
        entry = self.dictionary_manager.add_entry(
            word=word,
            replacement=replacement if replacement else None,
            phonetic=phonetic if phonetic else None,
            case_sensitive=case_sensitive
        )
        
        if entry:
            # Clear input fields
            self.dict_word_entry.delete(0, "end")
            self.dict_replacement_entry.delete(0, "end")
            self.dict_phonetic_entry.delete(0, "end")
            self.dict_case_var.set(False)
            
            # Reload dictionary in transcription engine
            self.transcription_engine.reload_dictionary()
            
            # Refresh display
            self.refresh_dictionary()
            self.show_action_feedback(f"Added '{word}' to dictionary", "#4ade80")
        else:
            self.show_action_feedback("Entry already exists or invalid", "#ef4444")
    
    def edit_dictionary_entry(self, entry):
        """Edit an existing dictionary entry"""
        # Create edit dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Dictionary Entry")
        dialog.geometry("500x400")
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Content frame
        content = ctk.CTkFrame(dialog)
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title = ctk.CTkLabel(
            content,
            text="Edit Dictionary Entry",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=(0, 20))
        
        # Input fields
        input_frame = ctk.CTkFrame(content, fg_color="transparent")
        input_frame.pack(fill="x", pady=10)
        
        # Word
        word_label = ctk.CTkLabel(input_frame, text="Word:", font=ctk.CTkFont(size=12))
        word_label.grid(row=0, column=0, padx=(0, 10), pady=10, sticky="w")
        
        word_entry = ctk.CTkEntry(input_frame, width=300)
        word_entry.insert(0, entry["word"])
        word_entry.grid(row=0, column=1, pady=10, sticky="ew")
        
        # Replacement
        repl_label = ctk.CTkLabel(input_frame, text="Replacement:", font=ctk.CTkFont(size=12))
        repl_label.grid(row=1, column=0, padx=(0, 10), pady=10, sticky="w")
        
        repl_entry = ctk.CTkEntry(input_frame, width=300)
        repl_entry.insert(0, entry.get("replacement", ""))
        repl_entry.grid(row=1, column=1, pady=10, sticky="ew")
        
        # Phonetic
        phon_label = ctk.CTkLabel(input_frame, text="Phonetic:", font=ctk.CTkFont(size=12))
        phon_label.grid(row=2, column=0, padx=(0, 10), pady=10, sticky="w")
        
        phon_entry = ctk.CTkEntry(input_frame, width=300)
        phon_entry.insert(0, entry.get("phonetic", ""))
        phon_entry.grid(row=2, column=1, pady=10, sticky="ew")
        
        # Case sensitive
        case_var = ctk.BooleanVar(value=entry.get("case_sensitive", False))
        case_check = ctk.CTkCheckBox(
            input_frame,
            text="Case sensitive",
            variable=case_var,
            font=ctk.CTkFont(size=12)
        )
        case_check.grid(row=3, column=1, pady=10, sticky="w")
        
        input_frame.grid_columnconfigure(1, weight=1)
        
        # Buttons
        button_frame = ctk.CTkFrame(content, fg_color="transparent")
        button_frame.pack(pady=20)
        
        def save_changes():
            new_word = word_entry.get().strip()
            new_repl = repl_entry.get().strip()
            new_phon = phon_entry.get().strip()
            new_case = case_var.get()
            
            if not new_word:
                return
            
            success = self.dictionary_manager.update_entry(
                entry["id"],
                word=new_word,
                replacement=new_repl if new_repl else None,
                phonetic=new_phon if new_phon else None,
                case_sensitive=new_case
            )
            
            if success:
                # Reload dictionary in transcription engine
                self.transcription_engine.reload_dictionary()
                self.refresh_dictionary()
                self.show_action_feedback(f"Updated '{new_word}'", "#4ade80")
                dialog.destroy()
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="💾 Save Changes",
            command=save_changes,
            width=150,
            height=35,
            fg_color=("#8d64ec", "#7e44e1"),
            hover_color=("#7e44e1", "#6f32ce")
        )
        save_btn.pack(side="left", padx=5)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            width=100,
            height=35,
            fg_color="transparent",
            border_width=2,
            border_color=("#8d64ec", "#7e44e1")
        )
        cancel_btn.pack(side="left", padx=5)
    
    def delete_dictionary_entry(self, entry):
        """Delete a dictionary entry"""
        # Confirm deletion
        from tkinter import messagebox
        if messagebox.askyesno("Confirm Delete", f"Delete '{entry['word']}' from dictionary?"):
            success = self.dictionary_manager.delete_entry(entry["id"])
            if success:
                # Reload dictionary in transcription engine
                self.transcription_engine.reload_dictionary()
                self.refresh_dictionary()
                self.show_action_feedback(f"Deleted '{entry['word']}'", "#4ade80")
    
    def export_dictionary(self):
        """Export dictionary to a file"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"dictionary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if filepath:
            success = self.dictionary_manager.export_dictionary(filepath)
            if success:
                self.show_action_feedback(f"Exported to {os.path.basename(filepath)}", "#4ade80")
            else:
                self.show_action_feedback("Export failed", "#ef4444")
    
    def import_dictionary(self):
        """Import dictionary from a file"""
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filepath:
            from tkinter import messagebox
            merge = messagebox.askyesno(
                "Import Mode",
                "Merge with existing entries?\n\nYes = Merge (keep existing)\nNo = Replace (clear existing)"
            )
            
            success = self.dictionary_manager.import_dictionary(filepath, merge=merge)
            if success:
                # Reload dictionary in transcription engine
                self.transcription_engine.reload_dictionary()
                self.refresh_dictionary()
                self.show_action_feedback("Dictionary imported successfully", "#4ade80")
            else:
                self.show_action_feedback("Import failed", "#ef4444")
    
    def clear_dictionary(self):
        """Clear all dictionary entries"""
        from tkinter import messagebox
        if messagebox.askyesno("Confirm Clear", "Delete all dictionary entries?\n\nThis cannot be undone."):
            success = self.dictionary_manager.clear_dictionary()
            if success:
                # Reload dictionary in transcription engine
                self.transcription_engine.reload_dictionary()
                self.refresh_dictionary()
                self.show_action_feedback("Dictionary cleared", "#4ade80")
    
    def on_closing(self):
        """Handle window closing"""
        self.logger.info("Application closing initiated")
        
        if self.is_recording:
            self.stop_recording()
        
        # Stop streaming if active
        if self.streaming_enabled:
            self.transcription_engine.stop_streaming_transcription()
        
        # Cleanup
        self.audio_recorder.cleanup()

        # Stop system tray icon
        self.tray_manager.stop_tray()

        # Stop global hotkey listener
        self.hotkey_manager.stop_listening()

        # Shutdown logging
        self.logging_manager.shutdown()

        self.destroy()


def main():
    """Main entry point"""
    app = WisperFlowApp()
    app.mainloop()


if __name__ == "__main__":
    main()
