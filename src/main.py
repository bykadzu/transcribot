"""
WisperFlow Local - Main Application
A privacy-focused desktop transcription application using OpenAI Whisper
"""

import customtkinter as ctk
import threading
import os
import sys
from datetime import datetime

# Add src directory to path
sys.path.append(os.path.dirname(__file__))

from audio_recorder import AudioRecorder
from transcription_engine import TranscriptionEngine
from history_manager import HistoryManager
from settings_manager import SettingsManager

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class WisperFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("WisperFlow Local")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Initialize managers
        self.settings_manager = SettingsManager()
        self.history_manager = HistoryManager()
        self.audio_recorder = AudioRecorder(self.settings_manager)
        self.transcription_engine = TranscriptionEngine(self.settings_manager)
        
        # State variables
        self.is_recording = False
        self.current_transcription = ""
        self.recording_start_time = None
        self.is_key_held = False  # Track if shortcut key is being held
        
        # Create UI
        self.create_ui()

        # Bind keyboard shortcuts for hold-to-record
        self.bind("<Control-space>", self.on_keyboard_press)
        self.bind("<KeyRelease-space>", self.on_keyboard_release)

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
        self.sidebar.grid_rowconfigure(7, weight=1)
        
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
            ("settings", "⚙️ Settings", 3)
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
            text_color="gray",
            wraplength=210,
            justify="left"
        )
        self.device_label.grid(row=7, column=0, padx=20, pady=(10, 5), sticky="w")
        self.update_device_indicator()

        # Version info at bottom
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text="Version 1.0.0\nPrivacy-First Transcription",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.version_label.grid(row=8, column=0, padx=20, pady=20)
        
    def create_main_content(self):
        """Create the main content area"""
        self.main_content = ctk.CTkFrame(self, corner_radius=0)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(0, weight=1)
        
        # Create all panels
        self.create_record_panel()
        self.create_history_panel()
        self.create_settings_panel()
        
    def create_record_panel(self):
        """Create the recording panel"""
        self.record_panel = ctk.CTkFrame(self.main_content)
        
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
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.record_panel,
            text="Click the microphone button to start recording",
            font=ctk.CTkFont(size=13),
            text_color="gray"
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
            fg_color=("#8b5cf6", "#7c3aed"),
            hover_color=("#7c3aed", "#6d28d9")
        )
        self.record_button.pack()
        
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
            text_color="gray"
        )
        self.timer_label.pack()

        # Keyboard shortcut hint
        shortcut_hint = ctk.CTkLabel(
            recording_container,
            text="⌨️ Hold Ctrl+Spacebar to record",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        shortcut_hint.pack(pady=(10, 0))
        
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
            text_color="gray"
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

        self.export_button = ctk.CTkButton(
            button_frame,
            text="💾 Export",
            command=self.export_transcription,
            width=120,
            state="disabled"
        )
        self.export_button.pack(side="left", padx=5)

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

        # Status feedback label
        self.action_status_label = ctk.CTkLabel(
            self.record_panel,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#4ade80"
        )
        self.action_status_label.pack(padx=20, pady=(0, 20))
        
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
        
        # Subtitle
        subtitle = ctk.CTkLabel(
            self.history_panel,
            text="View and manage your previous recordings",
            font=ctk.CTkFont(size=13),
            text_color="gray"
        )
        subtitle.pack(padx=20, pady=(0, 20))
        
        # History list (scrollable)
        self.history_scrollable = ctk.CTkScrollableFrame(self.history_panel)
        self.history_scrollable.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load history items
        self.refresh_history()
        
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
            font=ctk.CTkFont(size=13),
            text_color="gray"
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
            values=["Text (.txt)", "Markdown (.md)", "JSON (.json)"],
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
        
    def show_panel(self, panel_name):
        """Show the selected panel and hide others"""
        # Hide all panels
        self.record_panel.pack_forget()
        self.history_panel.pack_forget()
        self.settings_panel.pack_forget()
        
        # Reset button colors
        for btn in self.nav_buttons.values():
            btn.configure(fg_color="transparent")
        
        # Show selected panel and highlight button
        if panel_name == "record":
            self.record_panel.pack(fill="both", expand=True)
            self.nav_buttons["record"].configure(fg_color=("#8b5cf6", "#7c3aed"))
        elif panel_name == "history":
            self.history_panel.pack(fill="both", expand=True)
            self.nav_buttons["history"].configure(fg_color=("#8b5cf6", "#7c3aed"))
            self.refresh_history()
        elif panel_name == "settings":
            self.settings_panel.pack(fill="both", expand=True)
            self.nav_buttons["settings"].configure(fg_color=("#8b5cf6", "#7c3aed"))
    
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

    def toggle_recording(self):
        """Toggle recording on/off (for button clicks)"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        """Start audio recording"""
        self.is_recording = True
        self.recording_start_time = datetime.now()
        
        # Update UI
        self.record_button.configure(text="⏹️", fg_color="#ef4444", hover_color="#dc2626")
        self.record_status_label.configure(text="Recording... Speak now")
        self.status_label.configure(text="● Recording", text_color="#ef4444")
        
        # Clear previous transcription
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", "Recording in progress...\n\n")
        self.transcription_text.configure(state="disabled")
        
        # Disable buttons
        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        
        # Start recording in separate thread
        self.audio_recorder.start_recording()
        
        # Start timer update
        self.update_timer()
    
    def stop_recording(self):
        """Stop audio recording and transcribe"""
        self.is_recording = False
        self.is_key_held = False  # Reset key held state

        # Stop recording
        audio_file = self.audio_recorder.stop_recording()

        if audio_file and os.path.exists(audio_file):
            # Update UI
            self.record_button.configure(text="🎤", fg_color=("#8b5cf6", "#7c3aed"), hover_color=("#7c3aed", "#6d28d9"))
            self.record_status_label.configure(text="Transcribing...")
            self.status_label.configure(text="● Processing", text_color="#fbbf24")

            # Transcribe in separate thread
            threading.Thread(target=self.transcribe_audio, args=(audio_file,), daemon=True).start()
        else:
            self.reset_recording_ui()
            error_msg = "Recording failed. Please check:\n• Microphone is connected and enabled\n• Correct device selected in Settings\n• Microphone permissions granted"
            self.show_action_feedback("✗ Recording failed - check microphone", "#ef4444")
            self.show_error(error_msg)
    
    def transcribe_audio(self, audio_file):
        """Transcribe audio file using Whisper"""
        try:
            # Show processing message
            self.transcription_text.configure(state="normal")
            self.transcription_text.delete("1.0", "end")
            self.transcription_text.insert("1.0", "Transcribing... This may take a moment.\n\n")
            self.transcription_text.configure(state="disabled")
            
            # Transcribe
            result = self.transcription_engine.transcribe(audio_file)
            
            if result and 'text' in result:
                self.current_transcription = result['text'].strip()

                # Update UI with transcription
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
    
    def clear_transcription(self):
        """Clear current transcription"""
        self.current_transcription = ""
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
        """Refresh history list"""
        # Clear existing items
        for widget in self.history_scrollable.winfo_children():
            widget.destroy()
        
        # Get history entries
        entries = self.history_manager.get_entries()
        
        if not entries:
            no_history = ctk.CTkLabel(
                self.history_scrollable,
                text="No transcription history yet.\nStart recording to create your first transcription!",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            )
            no_history.pack(pady=50)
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
            text_color="gray"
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
            text_color="#8b5cf6"
        )
        duration_label.pack(side="left")
        
        lang_label = ctk.CTkLabel(
            info_frame,
            text=f"🌐 {entry.get('language', 'Unknown')}",
            font=ctk.CTkFont(size=11),
            text_color="gray"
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
    
    # Settings callbacks
    def on_language_change(self, value):
        self.settings_manager.set_setting("language", value)
    
    def on_model_change(self, value):
        self.settings_manager.set_setting("model", value)
        # Reload transcription engine with new model
        self.transcription_engine = TranscriptionEngine(self.settings_manager)
    
    def on_autosave_change(self):
        value = self.autosave_switch.get() == 1
        self.settings_manager.set_setting("autosave", value)
    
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
    
    def on_closing(self):
        """Handle window closing"""
        if self.is_recording:
            self.stop_recording()
        
        # Cleanup
        self.audio_recorder.cleanup()
        
        self.destroy()


def main():
    """Main entry point"""
    app = WisperFlowApp()
    app.mainloop()


if __name__ == "__main__":
    main()
