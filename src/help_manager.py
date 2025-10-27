"""
WisperFlow Local - Help Manager
Provides in-app help system with documentation viewer, tooltips, and keyboard shortcuts
"""

import customtkinter as ctk
from tkinter import ttk
import webbrowser


class HelpManager:
    """
    Manages the in-app help system including:
    - Help documentation viewer
    - Keyboard shortcuts reference
    - Tooltips for UI elements
    - Quick start guide
    """
    
    def __init__(self):
        """Initialize the help manager"""
        self.help_content = self._load_help_content()
        self.keyboard_shortcuts = self._load_keyboard_shortcuts()
        
    def _load_help_content(self):
        """Load help documentation content"""
        return {
            "getting_started": {
                "title": "Getting Started",
                "icon": "🚀",
                "content": """Welcome to WisperFlow Local!

WisperFlow Local is a privacy-focused desktop transcription application that runs entirely on your computer. No internet connection required, no data sent to the cloud.

Quick Start:
1. Click the microphone button to start recording
2. Speak clearly into your microphone
3. Click again to stop and transcribe
4. Your transcription appears in the text area below

You can also:
• Drag and drop audio files for transcription
• Import files using the "Import Audio" button
• Process multiple files at once (batch processing)
• Edit transcriptions in the Edit panel
• Save your work to History for later access"""
            },
            "recording": {
                "title": "Recording Audio",
                "icon": "🎤",
                "content": """Recording Audio

WisperFlow Local supports multiple ways to capture audio:

Live Recording:
• Click the microphone button to start/stop
• Hold Ctrl+Spacebar for quick recording
• Recording timer shows elapsed time
• Audio is automatically saved when you stop

Streaming Transcription:
• Enable in Settings for real-time transcription
• See partial results as you speak
• Uses Voice Activity Detection (VAD) for better accuracy

Tips for Best Results:
• Use a good quality microphone
• Speak clearly and at a moderate pace
• Minimize background noise
• Keep microphone 6-12 inches from your mouth
• Avoid covering the microphone"""
            },
            "importing": {
                "title": "Importing Audio Files",
                "icon": "📁",
                "content": """Importing Audio Files

WisperFlow Local supports multiple audio formats:

Supported Formats:
• WAV - Uncompressed audio (best quality)
• MP3 - Compressed audio
• M4A - Apple audio format
• FLAC - Lossless compression
• OGG - Open source format
• WMA - Windows Media Audio
• AAC - Advanced Audio Coding

Import Methods:
1. Drag and Drop
   • Drag audio files directly onto the Record panel
   • Drop multiple files for batch processing
   • Visual feedback shows drop zone

2. File Browser
   • Click "Import Audio" button
   • Select one or more files
   • Supports multi-file selection

3. Batch Processing
   • Import multiple files at once
   • Progress indicator shows current file
   • Results saved to History automatically"""
            },
            "transcription": {
                "title": "Transcription Features",
                "icon": "✍️",
                "content": """Transcription Features

WisperFlow Local uses OpenAI's Whisper model for accurate transcription:

Language Support:
• 99+ languages supported
• Automatic language detection
• Or manually select your language in Settings

Transcription Options:
• Model Size: Choose from tiny, base, small, medium, large
  - Tiny: Fastest, less accurate
  - Large: Slowest, most accurate
  - Medium: Good balance (recommended)

• Voice Activity Detection (VAD)
  - Automatically removes silence
  - Improves accuracy
  - Reduces processing time

• Speaker Diarization
  - Identifies different speakers
  - Labels speakers in transcription
  - Specify number of speakers or auto-detect

Custom Dictionary:
• Add custom words and phrases
• Improve accuracy for technical terms
• Support for names, acronyms, jargon"""
            },
            "editing": {
                "title": "Editing Transcriptions",
                "icon": "✏️",
                "content": """Editing Transcriptions

The Edit panel provides tools for refining your transcriptions:

Correction Features:
• Load transcriptions from History
• Edit text directly in the editor
• Track changes and corrections
• Save edited versions

Find and Replace:
• Search for specific words or phrases
• Replace all occurrences at once
• Case-sensitive option available

Word Count:
• Real-time word count display
• Character count included
• Useful for meeting length requirements

Tips:
• Use the Edit panel for post-processing
• Save corrections to improve future accuracy
• Export edited versions in any format"""
            },
            "history": {
                "title": "History Management",
                "icon": "📜",
                "content": """History Management

All your transcriptions are automatically saved to History:

Search Features:
• Search by text content
• Filter by date range
• Filter by language
• Sort by date or relevance

History Actions:
• View full transcription
• Load into Edit panel
• Export in any format
• Delete old entries

Date Filters:
• Today
• Last 7 days
• Last 30 days
• Custom date range

Organization:
• Automatic timestamps
• Language tags
• Word count display
• Quick preview"""
            },
            "dictionary": {
                "title": "Custom Dictionary",
                "icon": "📖",
                "content": """Custom Dictionary

Improve transcription accuracy with custom vocabulary:

Adding Words:
• Enter word or phrase
• Click "Add to Dictionary"
• Words are saved automatically

Use Cases:
• Technical terminology
• Product names
• Person names
• Acronyms and abbreviations
• Industry-specific jargon
• Foreign words

Management:
• View all dictionary entries
• Delete unwanted entries
• Import/export dictionary
• Share with team members

Tips:
• Add words before transcribing
• Include common misspellings
• Use proper capitalization
• Add variations of words"""
            },
            "export": {
                "title": "Export Options",
                "icon": "💾",
                "content": """Export Options

WisperFlow Local supports multiple export formats:

Text Formats:
• TXT - Plain text
• MD - Markdown format
• JSON - Structured data with metadata

Document Formats:
• DOCX - Microsoft Word
• PDF - Portable Document Format

Subtitle Formats:
• SRT - SubRip subtitles
• VTT - WebVTT subtitles

Export Features:
• Timestamps included (for subtitles)
• Speaker labels (if diarization enabled)
• Metadata (date, language, settings)
• Formatted output

Batch Export:
• Export multiple transcriptions
• Choose format for each
• Automatic file naming"""
            },
            "settings": {
                "title": "Settings & Preferences",
                "icon": "⚙️",
                "content": """Settings & Preferences

Customize WisperFlow Local to your needs:

Audio Settings:
• Select input device
• Adjust sample rate
• Configure audio quality

Transcription Settings:
• Choose Whisper model size
• Select language (or auto-detect)
• Enable/disable VAD
• Configure speaker diarization

Theme Settings:
• Theme mode: Light, Dark, System
• Color scheme: Purple, Blue, Green, Orange
• Customize appearance

Advanced Settings:
• Streaming transcription
• Auto-save options
• Export preferences
• Keyboard shortcuts

All settings are saved automatically and persist between sessions."""
            },
            "shortcuts": {
                "title": "Keyboard Shortcuts",
                "icon": "⌨️",
                "content": """Keyboard Shortcuts

Speed up your workflow with these keyboard shortcuts. Use them to navigate quickly and perform actions without using the mouse.

Recording:
• Ctrl+Space (hold) - Quick record
• Click microphone - Toggle recording

Navigation:
• Ctrl+1 - Record panel
• Ctrl+2 - History panel
• Ctrl+3 - Dictionary panel
• Ctrl+4 - Edit panel
• Ctrl+5 - Settings panel

Actions:
• Ctrl+C - Copy transcription
• Ctrl+S - Save/Export
• Ctrl+E - Clear transcription
• Ctrl+F - Find in text
• Ctrl+H - Replace text

General:
• F1 - Open Help
• Ctrl+Q - Quit application
• Esc - Close dialogs

Tips:
• Hover over buttons for tooltips
• Shortcuts work in all panels
• Customize shortcuts in Settings (coming soon)"""
            },
            "troubleshooting": {
                "title": "Troubleshooting",
                "icon": "🔧",
                "content": """Troubleshooting

Common issues and solutions:

No Audio Detected:
• Check microphone is connected
• Verify correct input device in Settings
• Test microphone in system settings
• Check microphone permissions

Transcription Errors:
• Try a larger Whisper model
• Enable Voice Activity Detection
• Add custom words to Dictionary
• Speak more clearly and slowly

Slow Performance:
• Use a smaller Whisper model (base or small)
• Enable VAD to reduce processing
• Close other applications
• Consider GPU acceleration (if available)

Import Issues:
• Verify file format is supported
• Check file is not corrupted
• Try converting to WAV format
• Ensure file size is reasonable

Application Crashes:
• Check system requirements
• Update to latest version
• Check available disk space
• Review error logs

Still Having Issues?
• Check the README.md file
• Review documentation files
• Check system requirements
• Restart the application"""
            },
            "privacy": {
                "title": "Privacy & Security",
                "icon": "🔒",
                "content": """Privacy & Security

WisperFlow Local is designed with privacy as a core principle:

Local Processing:
• All transcription happens on your computer
• No internet connection required
• No data sent to cloud services
• No external API calls

Data Storage:
• All files stored locally
• You control your data
• No telemetry or tracking
• No user accounts required

Security Features:
• No data collection
• No analytics
• No third-party services
• Open source code (auditable)

Your Data:
• Transcriptions saved in local database
• Audio files stored in data folder
• Settings saved locally
• Export data anytime

Privacy Best Practices:
• Keep software updated
• Use strong system passwords
• Encrypt sensitive transcriptions
• Regular backups recommended

WisperFlow Local respects your privacy and gives you complete control over your data."""
            }
        }
    
    def _load_keyboard_shortcuts(self):
        """Load keyboard shortcuts reference"""
        return {
            "Recording": [
                ("Ctrl+Space (hold)", "Quick record"),
                ("Click microphone", "Toggle recording")
            ],
            "Navigation": [
                ("Ctrl+1", "Record panel"),
                ("Ctrl+2", "History panel"),
                ("Ctrl+3", "Dictionary panel"),
                ("Ctrl+4", "Edit panel"),
                ("Ctrl+5", "Settings panel")
            ],
            "Actions": [
                ("Ctrl+C", "Copy transcription"),
                ("Ctrl+S", "Save/Export"),
                ("Ctrl+E", "Clear transcription"),
                ("Ctrl+F", "Find in text"),
                ("Ctrl+H", "Replace text")
            ],
            "General": [
                ("F1", "Open Help"),
                ("Ctrl+Q", "Quit application"),
                ("Esc", "Close dialogs")
            ]
        }
    
    def get_help_topics(self):
        """Get list of available help topics"""
        return [(key, data["title"], data["icon"]) 
                for key, data in self.help_content.items()]
    
    def get_help_content(self, topic):
        """Get help content for a specific topic"""
        return self.help_content.get(topic, None)
    
    def get_keyboard_shortcuts(self):
        """Get keyboard shortcuts reference"""
        return self.keyboard_shortcuts


class HelpDialog(ctk.CTkToplevel):
    """
    Help dialog window with documentation viewer and keyboard shortcuts
    """
    
    def __init__(self, parent, help_manager):
        super().__init__(parent)
        
        self.help_manager = help_manager
        self.current_topic = "getting_started"
        
        # Configure window
        self.title("WisperFlow Local - Help")
        self.geometry("900x700")
        self.minsize(800, 600)
        
        # Center on parent
        self.transient(parent)
        
        # Create UI
        self.create_ui()
        
        # Load initial content
        self.show_topic("getting_started")
        
    def create_ui(self):
        """Create the help dialog UI"""
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar with topics
        self.create_sidebar()
        
        # Create content area
        self.create_content_area()
        
    def create_sidebar(self):
        """Create sidebar with help topics"""
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(20, weight=1)
        
        # Header
        header = ctk.CTkLabel(
            self.sidebar,
            text="📚 Help Topics",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Topic buttons
        topics = self.help_manager.get_help_topics()
        self.topic_buttons = {}
        
        for i, (key, title, icon) in enumerate(topics, start=1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon} {title}",
                command=lambda k=key: self.show_topic(k),
                height=40,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                text_color=("#0a0e1a", "#ffffff"),
                hover_color=("gray70", "#2a2f3a"),
                anchor="w"
            )
            btn.grid(row=i, column=0, padx=15, pady=3, sticky="ew")
            self.topic_buttons[key] = btn
        
        # Separator
        separator = ttk.Separator(self.sidebar, orient="horizontal")
        separator.grid(row=len(topics)+1, column=0, padx=20, pady=15, sticky="ew")
        
        # Keyboard shortcuts button
        shortcuts_btn = ctk.CTkButton(
            self.sidebar,
            text="⌨️ Keyboard Shortcuts",
            command=self.show_shortcuts,
            height=40,
            font=ctk.CTkFont(size=13),
            fg_color="transparent",
            text_color=("#0a0e1a", "#ffffff"),
            hover_color=("gray70", "#2a2f3a"),
            anchor="w"
        )
        shortcuts_btn.grid(row=len(topics)+2, column=0, padx=15, pady=3, sticky="ew")
        
        # Close button at bottom
        close_btn = ctk.CTkButton(
            self.sidebar,
            text="Close Help",
            command=self.destroy,
            height=40,
            fg_color=("gray70", "#0a0e1a"),
            hover_color=("gray60", "#12161f")
        )
        close_btn.grid(row=21, column=0, padx=20, pady=20, sticky="ew")
        
    def create_content_area(self):
        """Create content display area"""
        self.content_frame = ctk.CTkFrame(self, corner_radius=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self.content_frame,
            text="",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w"
        )
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Content text area
        self.content_text = ctk.CTkTextbox(
            self.content_frame,
            font=ctk.CTkFont(size=13),
            wrap="word"
        )
        self.content_text.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
    def show_topic(self, topic_key):
        """Show help content for a topic"""
        content = self.help_manager.get_help_content(topic_key)
        
        if content:
            self.current_topic = topic_key
            
            # Update title
            self.title_label.configure(text=f"{content['icon']} {content['title']}")
            
            # Update content
            self.content_text.configure(state="normal")
            self.content_text.delete("1.0", "end")
            self.content_text.insert("1.0", content['content'])
            self.content_text.configure(state="disabled")
            
            # Highlight active button
            for key, btn in self.topic_buttons.items():
                if key == topic_key:
                    btn.configure(fg_color=("gray75", "#12161f"))
                else:
                    btn.configure(fg_color="transparent")
    
    def show_shortcuts(self):
        """Show keyboard shortcuts reference"""
        shortcuts = self.help_manager.get_keyboard_shortcuts()
        
        # Update title
        self.title_label.configure(text="⌨️ Keyboard Shortcuts")
        
        # Build shortcuts content
        content = "Keyboard Shortcuts Reference\n\n"
        content += "Speed up your workflow with these keyboard shortcuts:\n\n"
        
        for category, shortcuts_list in shortcuts.items():
            content += f"{category}:\n"
            for shortcut, description in shortcuts_list:
                content += f"  • {shortcut:<20} - {description}\n"
            content += "\n"
        
        content += "\nTips:\n"
        content += "• Hover over buttons for tooltips\n"
        content += "• Shortcuts work in all panels\n"
        content += "• Press F1 anytime to open this help window"
        
        # Update content
        self.content_text.configure(state="normal")
        self.content_text.delete("1.0", "end")
        self.content_text.insert("1.0", content)
        self.content_text.configure(state="disabled")
        
        # Clear button highlighting
        for btn in self.topic_buttons.values():
            btn.configure(fg_color="transparent")


class ToolTip:
    """
    Simple tooltip implementation for CustomTkinter widgets
    """
    
    def __init__(self, widget, text, delay=500):
        """
        Initialize tooltip
        
        Args:
            widget: The widget to attach tooltip to
            text: Tooltip text to display
            delay: Delay in milliseconds before showing tooltip
        """
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.schedule_id = None
        
        # Bind events
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)
        self.widget.bind("<Button>", self.on_leave)
        
    def on_enter(self, event=None):
        """Handle mouse enter event"""
        self.schedule_id = self.widget.after(self.delay, self.show_tooltip)
        
    def on_leave(self, event=None):
        """Handle mouse leave event"""
        if self.schedule_id:
            self.widget.after_cancel(self.schedule_id)
            self.schedule_id = None
        self.hide_tooltip()
        
    def show_tooltip(self):
        """Show the tooltip"""
        if self.tooltip_window:
            return
        
        # Get widget position
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        
        # Create tooltip window
        self.tooltip_window = ctk.CTkToplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Create tooltip label
        label = ctk.CTkLabel(
            self.tooltip_window,
            text=self.text,
            fg_color=("gray85", "#0a0e1a"),
            corner_radius=6,
            padx=10,
            pady=5,
            font=ctk.CTkFont(size=11)
        )
        label.pack()
        
    def hide_tooltip(self):
        """Hide the tooltip"""
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


def add_tooltip(widget, text, delay=500):
    """
    Convenience function to add a tooltip to a widget
    
    Args:
        widget: The widget to attach tooltip to
        text: Tooltip text to display
        delay: Delay in milliseconds before showing tooltip
        
    Returns:
        ToolTip instance
    """
    return ToolTip(widget, text, delay)
