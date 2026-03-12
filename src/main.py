"""
WisperFlow Local - Main Application
A privacy-focused desktop transcription application using OpenAI Whisper
"""

import customtkinter as ctk
import threading
import os
import sys
import subprocess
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
from mode_manager import ModeManager, TranscriptionMode, get_mode_manager
from correction_manager import CorrectionManager
from speaker_diarization import SpeakerDiarization
from theme_manager import ThemeManager
from design_system.enhanced_theme_manager import EnhancedThemeManager
from design_system.components import ModernSidebar
from design_system.responsive import ResponsiveManager, ResponsiveButtonGroup, configure_responsive_grid, make_label_text_responsive
from help_manager import HelpManager, HelpDialog, add_tooltip
from logging_manager import get_logging_manager, get_logger
from log_viewer import LogViewerDialog
from tray_manager import TrayManager
from hotkey_manager import HotkeyManager
from ai_provider_manager import AIProviderManager
from prime_chaos_adapter import PrimeChaosAdapter
from recording_overlay import QuickInsertOverlay
from quick_insert_manager import QuickInsertManager
from tts_manager import TTSManager
from tts_overlay import TTSOverlay
from orchestration.engine import OrchestrationEngine
from orchestration.mongo_memory import MongoMemory
from context_engine import ContextEngine
from search.search_manager import SearchManager
from vision.image_handler import ImageHandler
from voice_manager import VoiceManager, VoiceState
from voice_overlay import VoiceOverlay, VoiceModeWidget
from config_mongo import MONGODB_URI, DATABASE_NAME, MONGODB_ENABLED
from platform_utils import (
    is_macos, is_windows, is_linux,
    get_platform_specific_settings,
    setup_macos_permissions,
    print_platform_info
)

def check_optional_dependency(package_name):
    """Check if an optional dependency is available."""
    try:
        __import__(package_name)
        return True
    except Exception:
        return False

def check_advanced_ai_dependencies():
    """Check if advanced AI dependencies are available."""
    required = {
        'chromadb': 'Local RAG',
        'sentence_transformers': 'Local RAG embeddings',
        'pymongo': 'MongoDB persistent memory'
    }

    available = {}
    missing = []

    for package, feature in required.items():
        if check_optional_dependency(package):
            available[package] = True
        else:
            available[package] = False
            missing.append(f"{package} (needed for {feature})")

    return available, missing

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

        # Slim app configuration
        self.assistant_enabled = False
        self.history_panel_enabled = False
        self.edit_panel_enabled = False
        self.logger.info(
            "Slim app mode enabled: assistant=%s history_panel=%s edit_panel=%s",
            self.assistant_enabled,
            self.history_panel_enabled,
            self.edit_panel_enabled
        )
        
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
        self.theme_manager = EnhancedThemeManager(self.settings_manager)
        self.history_manager = HistoryManager()
        self.dictionary_manager = DictionaryManager()
        self.mode_manager = get_mode_manager()  # Context mode manager
        self.correction_manager = CorrectionManager()
        self.audio_recorder = AudioRecorder(self.settings_manager)
        self.transcription_engine = TranscriptionEngine(
            self.settings_manager,
            self.dictionary_manager,
            self.mode_manager  # Pass mode manager
        )
        self.help_manager = HelpManager()
        self.tray_manager = TrayManager(self, self.settings_manager)
        self.hotkey_manager = HotkeyManager(self, self.settings_manager, self.logger)
        self.ai_provider_manager = AIProviderManager(self.settings_manager)

        # Initialize Prime-Chaos stability adapter
        self.prime_chaos_adapter = PrimeChaosAdapter(
            self.ai_provider_manager,
            self.settings_manager
        )
        self.logger.info("Prime-Chaos adapter initialized")

        self.tts_manager = TTSManager(self.settings_manager, self.logger)
        self.mongo_memory = None
        self.context_engine = None
        self.smart_context = None
        self.council_mode = None
        self.search_manager = None
        self.deep_research = None
        self.local_rag = None
        self.image_handler = None
        self.orchestration_engine = None
        self.voice_manager = None
        self.voice_overlay = None

        if self.assistant_enabled:
            # Check which advanced AI dependencies are available
            self.logger.info("Checking optional AI dependencies...")
            deps_available, deps_missing = check_advanced_ai_dependencies()
            if deps_missing:
                self.logger.warning(f"Optional dependencies not available: {', '.join(deps_missing)}")
                self.logger.info("Advanced AI features will be disabled. App will run with core STT/TTS only.")
            else:
                self.logger.info("All advanced AI dependencies available")

            if MONGODB_ENABLED and deps_available.get('pymongo', False):
                try:
                    self.logger.info("Attempting MongoDB connection (async)...")

                    def init_mongo():
                        try:
                            self.mongo_memory = MongoMemory(
                                connection_string=MONGODB_URI,
                                database_name=DATABASE_NAME
                            )
                            if self.mongo_memory.available:
                                self.logger.info("MongoDB connected - persistent memory enabled")
                            else:
                                self.logger.warning("MongoDB connection failed - using in-memory storage")
                                self.mongo_memory = None
                        except Exception as e:
                            self.logger.warning(f"MongoDB initialization failed: {e} - using in-memory storage")
                            self.mongo_memory = None

                    mongo_thread = threading.Thread(target=init_mongo, daemon=True)
                    mongo_thread.start()
                    self.logger.info("MongoDB connection started in background")
                except Exception as e:
                    self.logger.warning(f"Failed to start MongoDB connection: {e} - continuing without MongoDB")
                    self.mongo_memory = None
            else:
                if not MONGODB_ENABLED:
                    self.logger.info("MongoDB disabled (no MONGODB_URI env variable) - using in-memory storage")
                else:
                    self.logger.warning("pymongo not available - MongoDB features disabled")

            try:
                self.context_engine = ContextEngine(mongo_memory=self.mongo_memory)
                self.logger.info("Context Engine initialized")
            except Exception as e:
                self.logger.warning(f"Context Engine initialization failed: {e} - context features disabled")
                self.context_engine = None

            if self.context_engine:
                try:
                    from src.smart_context import SmartContextAggregator
                    self.smart_context = SmartContextAggregator(
                        context_engine=self.context_engine,
                        ai_provider_manager=self.ai_provider_manager,
                        settings_manager=self.settings_manager
                    )
                    self.logger.info("Smart Context (Vision) initialized")
                except Exception as e:
                    self.logger.warning(f"Smart Context initialization failed: {e} - vision features disabled")
                    self.smart_context = None
            else:
                self.logger.info("Smart Context disabled (Context Engine not available)")

            try:
                from src.advanced_ai import CouncilMode
                self.council_mode = CouncilMode(
                    ai_provider_manager=self.ai_provider_manager,
                    logger=self.logger
                )
                self.logger.info("Council Mode initialized")
            except Exception as e:
                self.logger.warning(f"Council Mode initialization failed: {e} - council mode disabled")
                self.council_mode = None

            if self.context_engine and self.settings_manager.get_setting('agi_enable_context_monitoring', True):
                try:
                    self.context_engine.start_monitoring()
                    self.logger.info("Background context monitoring started")
                except Exception as e:
                    self.logger.warning(f"Failed to start context monitoring: {e}")

            try:
                self.search_manager = SearchManager(
                    settings_manager=self.settings_manager,
                    logger=self.logger
                )
                self.logger.info("SearchManager initialized")
            except Exception as e:
                self.logger.warning(f"SearchManager initialization failed: {e} - search features disabled")
                self.search_manager = None

            if self.search_manager:
                try:
                    from src.advanced_ai import DeepResearchMode
                    self.deep_research = DeepResearchMode(
                        search_manager=self.search_manager,
                        ai_provider_manager=self.ai_provider_manager,
                        logger=self.logger
                    )
                    self.logger.info("Deep Research Mode initialized")
                except Exception as e:
                    self.logger.warning(f"Deep Research Mode initialization failed: {e} - deep research disabled")
                    self.deep_research = None
            else:
                self.logger.info("Deep Research disabled (SearchManager not available)")

            if deps_available.get('chromadb', False) and deps_available.get('sentence_transformers', False):
                try:
                    from src.advanced_ai import LocalRAG
                    self.local_rag = LocalRAG(logger=self.logger)
                    self.logger.info("Local RAG initialized")
                except Exception as e:
                    self.logger.warning(f"Local RAG initialization failed: {e} - RAG features disabled")
                    self.local_rag = None
            else:
                self.logger.info("Local RAG disabled (chromadb or sentence_transformers not available)")

            try:
                self.image_handler = ImageHandler(logger=self.logger)
                self.logger.info("ImageHandler initialized")
            except Exception as e:
                self.logger.warning(f"ImageHandler initialization failed: {e} - vision features disabled")
                self.image_handler = None

            try:
                self.orchestration_engine = OrchestrationEngine(
                    ai_provider_manager=self.ai_provider_manager,
                    settings_manager=self.settings_manager,
                    mode_manager=self.mode_manager,
                    tts_manager=self.tts_manager,
                    logger=self.logger,
                    mongo_memory=self.mongo_memory,
                    context_engine=self.context_engine,
                    search_manager=self.search_manager,
                    image_handler=self.image_handler
                )
                self.logger.info("Orchestration engine initialized with available Jarvis components")
            except Exception as e:
                self.logger.error(f"Orchestration engine initialization failed: {e}")
                self.orchestration_engine = None

            self.voice_manager = VoiceManager(
                audio_recorder=self.audio_recorder,
                transcription_engine=self.transcription_engine,
                orchestration_engine=self.orchestration_engine,
                tts_manager=self.tts_manager,
                settings_manager=self.settings_manager,
                logger=self.logger
            )
            self.logger.info("Voice Manager initialized")

            voice_overlay_position = self.settings_manager.get_setting("voice_overlay_position", "center")
            self.voice_overlay = VoiceOverlay(self, position=voice_overlay_position, theme="dark")
            self.logger.info("Voice Overlay initialized")

            self.voice_manager.set_state_callback(self._handle_voice_state_change)
            self.voice_manager.set_transcription_callback(self._handle_voice_transcription)
            self.voice_overlay.set_interrupt_callback(self.voice_manager.interrupt)
            self.voice_overlay.set_close_callback(self._close_voice_mode)
        else:
            self.logger.info("Assistant workspace disabled - skipping orchestration, history panel, and voice mode startup")

        # Load saved context mode from settings
        saved_mode = self.settings_manager.get_setting("context_mode", "general")
        mode_enum = self.mode_manager.get_mode_by_value(saved_mode)
        if mode_enum:
            self.mode_manager.set_mode(mode_enum)

        # Initialize quick insert overlay and manager
        self.quick_insert_overlay = QuickInsertOverlay(self, self.settings_manager)
        self.quick_insert_manager = QuickInsertManager(
            self,
            self.settings_manager,
            self.audio_recorder,
            self.transcription_engine,
            self.quick_insert_overlay
        )

        # Initialize TTS overlay
        overlay_position = self.settings_manager.get_setting("overlay_position", "bottom")
        overlay_theme = self.settings_manager.get_setting("overlay_theme", "glass_dark").replace("glass_", "")
        self.tts_overlay = TTSOverlay(self, position=overlay_position, theme=overlay_theme)

        self.logger.info("All managers initialized successfully")
        
        # Design system managers (from EnhancedThemeManager)
        self.typography_manager = self.theme_manager.get_typography_manager()
        self.icon_manager = self.theme_manager.get_icon_manager()
        self.animation_manager = self.theme_manager.get_animation_manager()
        
        # Responsive design manager
        self.responsive_manager = ResponsiveManager(self)
        
        # State variables
        self.is_recording = False
        self.current_transcription = ""
        self.pending_images = []  # List of base64-encoded images for vision AI
        self.current_segments = []  # Store timestamped segments for subtitle export
        self.recording_start_time = None
        self.is_key_held = False  # Track if shortcut key is being held
        self.streaming_enabled = False  # Streaming transcription disabled by default for better performance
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

        # Debounce timers for search fields (performance optimization)
        self._history_search_debounce_id = None
        self._dict_search_debounce_id = None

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
        # Configure responsive grid layout
        # Column 0: Sidebar (fixed width)
        # Column 1: Main content (expandable)
        self.grid_columnconfigure(0, weight=0, minsize=250)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.create_main_content()
        
        # Show record panel by default
        self.show_panel("record")
        
    def create_sidebar(self):
        """Create the sidebar with modern navigation"""
        # Create ModernSidebar with glassmorphic styling
        self.sidebar = ModernSidebar(
            self,
            icon_manager=self.icon_manager,
            width=250
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Logo/Title with modern typography
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="WisperFlow Local",
            font=self.typography_manager.get_font('heading'),
            text_color=self.theme_manager.get_color('text_primary')
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 30))
        
        # Navigation items with vector icons
        nav_items = [
            ("record", "Record", "microphone", 1),
            ("dictionary", "Dictionary", "dictionary", 2),
            ("settings", "Settings", "settings", 3),
            ("help", "Help", "help", 4)
        ]
        
        # Add navigation items to ModernSidebar
        self.nav_buttons = {}
        for key, label, icon, row in nav_items:
            self.sidebar.add_nav_item(
                key=key,
                label=label,
                icon=icon,
                command=lambda k=key: self.show_panel(k),
                row=row
            )
            # Store reference for compatibility
            self.nav_buttons[key] = self.sidebar._nav_buttons[key]
        
        # Current device indicator as modern badge
        device_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=8
        )
        device_frame.grid(row=len(nav_items) + 2, column=0, padx=20, pady=(10, 5), sticky="ew")
        
        self.device_label = ctk.CTkLabel(
            device_frame,
            text="",
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_secondary'),
            wraplength=210,
            justify="left"
        )
        self.device_label.pack(padx=10, pady=8)
        self.update_device_indicator()

        # Version info with modern typography and spacing
        self.version_label = ctk.CTkLabel(
            self.sidebar,
            text="Version 1.0.0\nPrivacy-First Transcription",
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_tertiary')
        )
        self.version_label.grid(row=len(nav_items) + 3, column=0, padx=20, pady=20)
        
    def create_main_content(self):
        """Create the main content area with responsive grid"""
        self.main_content = ctk.CTkFrame(self, corner_radius=0)
        self.main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        # Configure responsive grid for main content
        configure_responsive_grid(
            self.main_content,
            columns=[(0, 1)],  # Single column that expands
            rows=[(0, 1)]      # Single row that expands
        )
        
        self._panel_builders = {
            "record": self.create_record_panel,
            "dictionary": self.create_dictionary_panel,
            "settings": self.create_settings_panel,
            "help": self.create_help_panel,
        }

        if self.history_panel_enabled:
            self._panel_builders["history"] = self.create_history_panel
        if self.edit_panel_enabled:
            self._panel_builders["edit"] = self.create_edit_panel
        if self.assistant_enabled:
            self._panel_builders["orchestration"] = self.create_orchestration_panel

        for panel_name in (
            "record",
            "dictionary",
            "settings",
            "help",
            "history",
            "edit",
            "orchestration",
        ):
            setattr(self, f"{panel_name}_panel", None)

        # Build only the default panel at startup to keep launch light.
        self._ensure_panel_created("record")

    def _ensure_panel_created(self, panel_name):
        """Create a panel on first access to reduce startup cost."""
        panel_attr = f"{panel_name}_panel"
        if panel_name not in self._panel_builders:
            return None
        if getattr(self, panel_attr) is None:
            self._panel_builders[panel_name]()
        return getattr(self, panel_attr)
        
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
        
        # Title with modern typography (display font)
        title_label = ctk.CTkLabel(
            header_frame,
            text="Audio Transcription",
            font=self.typography_manager.get_font('display'),
            text_color=self.theme_manager.get_color('text_primary')
        )
        title_label.pack(side="left")
        
        # Context Mode indicator badge
        mode_info = self.mode_manager.get_mode_info(self.mode_manager.get_current_mode())
        mode_badge_frame = ctk.CTkFrame(
            header_frame,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=12,
            height=32
        )
        mode_badge_frame.pack(side="right", padx=5)

        self.mode_indicator_label = ctk.CTkLabel(
            mode_badge_frame,
            text=f"{mode_info['icon']} {mode_info['name']}",
            font=self.typography_manager.get_font('body-medium'),
            text_color=mode_info['color']
        )
        self.mode_indicator_label.pack(padx=12, pady=6)
        add_tooltip(self.mode_indicator_label, f"Context Mode: {mode_info['description']}")

        # Status label with modern badge styling
        status_badge_frame = ctk.CTkFrame(
            header_frame,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=12,
            height=32
        )
        status_badge_frame.pack(side="right", padx=5)

        self.status_label = ctk.CTkLabel(
            status_badge_frame,
            text="● Ready to Record",
            font=self.typography_manager.get_font('body-medium'),
            text_color="#4ade80"
        )
        self.status_label.pack(padx=12, pady=6)
        
        # Subtitle with high-contrast white text (responsive wrapping)
        subtitle = ctk.CTkLabel(
            self.record_panel,
            text="Click the microphone button to start recording, drag audio files here, or import from file browser",
            font=self.typography_manager.get_font('body'),
            text_color=self.theme_manager.get_color('text_secondary'),
            wraplength=700
        )
        subtitle.pack(padx=20, pady=(0, 20))
        
        # Make subtitle text responsive
        make_label_text_responsive(subtitle, self.responsive_manager, base_wraplength=700, min_wraplength=400)
        
        # Recording button container
        recording_container = ctk.CTkFrame(self.record_panel, fg_color="transparent")
        recording_container.pack(pady=30)
        
        # Main record button with vector icon and modern styling
        # Create button with larger size and prominence
        self.record_button = ctk.CTkButton(
            recording_container,
            text="",  # Text will be set with icon
            width=140,
            height=140,
            corner_radius=70,
            font=ctk.CTkFont(size=48),
            command=self.toggle_recording,
            fg_color=("#fbbf24", "#f59e0b"),  # Modern yellow-orange gradient
            hover_color=("#f59e0b", "#ea580c"),
            border_width=0
        )
        
        # Use simple, clear microphone emoji (better than complex icon)
        self.record_button.configure(text="🎤", font=ctk.CTkFont(size=64))
        
        self.record_button.pack()
        
        # Hover effects disabled for better performance
        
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
        
        # Transcription area with ModernCard styling
        from design_system.components import ModernCard
        transcription_frame = ModernCard(
            self.record_panel,
            elevation='medium'
        )
        transcription_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Transcription header with word count and modern typography
        trans_header_frame = ctk.CTkFrame(transcription_frame, fg_color="transparent")
        trans_header_frame.pack(fill="x", padx=10, pady=(10, 5))

        transcription_label = ctk.CTkLabel(
            trans_header_frame,
            text="Transcription",
            font=self.typography_manager.get_font('subheading'),
            text_color=self.theme_manager.get_color('text_primary')
        )
        transcription_label.pack(side="left")

        self.word_count_label = ctk.CTkLabel(
            trans_header_frame,
            text="",
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.word_count_label.pack(side="right")
        
        self.transcription_text = ctk.CTkTextbox(
            transcription_frame,
            font=self.typography_manager.get_font('body'),
            wrap="word",
            height=150  # Set minimum height to ensure buttons below stay visible
        )
        self.transcription_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.transcription_text.insert("1.0", "Your transcription will appear here...")
        # Transcription text is now editable - users can modify the text after transcription
        
        # Action buttons with modern styling and vector icons
        # Compact design with icons and small text labels
        button_frame = ctk.CTkFrame(self.record_panel, fg_color="transparent")
        button_frame.pack(side="bottom", padx=20, pady=(0, 10))

        # Copy button
        copy_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        copy_container.pack(side="left", padx=3)
        
        self.copy_button = ctk.CTkButton(
            copy_container,
            text="📋",
            command=self.copy_to_clipboard,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            state="disabled"
        )
        self.copy_button.pack()
        ctk.CTkLabel(copy_container, text="Copy", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Export button
        export_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        export_container.pack(side="left", padx=3)
        
        self.export_button = ctk.CTkButton(
            export_container,
            text="💾",
            command=self.export_transcription,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            state="disabled"
        )
        self.export_button.pack()
        ctk.CTkLabel(export_container, text="Export", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Clear button
        clear_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        clear_container.pack(side="left", padx=3)
        
        self.clear_button = ctk.CTkButton(
            clear_container,
            text="🗑️",
            command=self.clear_transcription,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#f8f9fa", "#0a0e1a"),
            hover_color=("#e9ecef", "#12161f"),
            state="disabled"
        )
        self.clear_button.pack()
        ctk.CTkLabel(clear_container, text="Clear", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Magic Wand button
        magic_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        magic_container.pack(side="left", padx=3)
        
        self.magic_wand_button = ctk.CTkButton(
            magic_container,
            text="✨",
            command=self.enhance_with_ai,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#f59e0b", "#ea580c"),
            hover_color=("#ea580c", "#c2410c"),
            state="disabled"
        )
        self.magic_wand_button.pack()
        ctk.CTkLabel(magic_container, text="Enhance", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Import button
        import_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        import_container.pack(side="left", padx=3)
        
        self.import_button = ctk.CTkButton(
            import_container,
            text="📁",
            command=self.open_file_browser,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
        )
        self.import_button.pack()
        ctk.CTkLabel(import_container, text="Import", font=ctk.CTkFont(size=9), text_color="#888").pack()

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
        Enhanced with glassmorphic styling and vector icons.
        """
        # Create overlay frame with glassmorphic styling (initially hidden)
        from design_system.components import GlassFrame
        self.drag_overlay = GlassFrame(
            self.record_panel,
            transparency=0.85,
            elevation='high',
            corner_radius=16,
            border_color=self.theme_manager.get_color('accent')
        )
        
        # Apply modern yellow-orange gradient background
        self.drag_overlay.configure(
            fg_color=("#fbbf24", "#f59e0b"),
            border_width=3,
            border_color=("#fcd34d", "#fbbf24")
        )

        # Overlay content
        overlay_content = ctk.CTkFrame(
            self.drag_overlay,
            fg_color="transparent"
        )
        overlay_content.place(relx=0.5, rely=0.5, anchor="center")

        # Icon with vector graphic
        try:
            import_icon = self.icon_manager.get_icon('import', size=80, color='#ffffff')
            icon_label = ctk.CTkLabel(
                overlay_content,
                image=import_icon,
                text=""
            )
            icon_label.image = import_icon  # Keep reference
        except Exception as e:
            # Fallback to emoji
            icon_label = ctk.CTkLabel(
                overlay_content,
                text="📁",
                font=ctk.CTkFont(size=64)
            )
            self.logger.warning(f"Failed to load import icon for drag overlay: {e}")
        
        icon_label.pack(pady=(0, 20))

        # Text with modern typography
        text_label = ctk.CTkLabel(
            overlay_content,
            text="Drop Audio Files Here",
            font=self.typography_manager.get_font('heading'),
            text_color="#ffffff"
        )
        text_label.pack(pady=5)

        # Supported formats with modern typography
        formats_label = ctk.CTkLabel(
            overlay_content,
            text="Supported: WAV, MP3, M4A, FLAC, OGG, WMA, AAC",
            font=self.typography_manager.get_font('body'),
            text_color=("#fef3c7", "#fde68a")  # Light yellow-orange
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
        """Show the drag-and-drop overlay with smooth fade-in animation."""
        self.drag_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        # Lift overlay to top
        self.drag_overlay.lift()
        
        # Apply fade-in animation
        self.animation_manager.fade_in(self.drag_overlay, duration=200)

    def hide_drag_overlay(self):
        """Hide the drag-and-drop overlay with smooth fade-out."""
        # For now, just hide immediately (fade-out would require opacity support)
        # In future, could implement with color transitions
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
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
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
            fg_color=("#f8f9fa", "#0a0e1a"),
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
        self.magic_wand_button.configure(state="disabled")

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
            hf_token = self.settings_manager.get_setting("huggingface_token", "")

            # Perform transcription
            result = self.transcription_engine.transcribe(
                file_path,
                use_vad=use_vad,
                use_diarization=use_diarization,
                num_speakers=num_speakers,
                hf_token=hf_token if hf_token else None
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
                        self.magic_wand_button.configure(state="normal")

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
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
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
            fg_color=("#f8f9fa", "#0a0e1a"),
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
        self.magic_wand_button.configure(state="disabled")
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
        self.magic_wand_button.configure(state="disabled")  # No single transcription to enhance
        self.import_button.configure(state="normal")
        
        # Reset batch state
        self.batch_files = []
        self.batch_current_index = 0
        # Keep batch_results for potential export feature

    def create_orchestration_panel(self):
        """Create the AGI orchestration panel (Jarvis mode)"""
        self.orchestration_panel = ctk.CTkFrame(self.main_content)

        # Header
        header_frame = ctk.CTkFrame(self.orchestration_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))

        # Title
        title_label = ctk.CTkLabel(
            header_frame,
            text="🤖 AI Assistant",
            font=self.typography_manager.get_font('display'),
            text_color=self.theme_manager.get_color('text_primary')
        )
        title_label.pack(side="left")

        # Jarvis status indicators
        status_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        status_frame.pack(side="right")

        # MongoDB status
        mongo_status = "🟢 Memory" if self.mongo_memory and self.mongo_memory.available else "🔴 Local"
        self.mongo_status_label = ctk.CTkLabel(
            status_frame,
            text=mongo_status,
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.mongo_status_label.pack(side="left", padx=5)

        # Context monitoring status
        context_status = "👁️ Context" if self.context_engine.is_monitoring else "⚫ No Context"
        self.context_status_label = ctk.CTkLabel(
            status_frame,
            text=context_status,
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.context_status_label.pack(side="left", padx=5)

        # Subtitle
        subtitle_frame = ctk.CTkFrame(self.orchestration_panel, fg_color="transparent")
        subtitle_frame.pack(fill="x", padx=20, pady=(0, 10))

        subtitle_label = ctk.CTkLabel(
            subtitle_frame,
            text="Jarvis-like AI with persistent memory and environmental awareness",
            font=self.typography_manager.get_font('body'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        subtitle_label.pack(side="left")

        # Conversation display area
        conversation_frame = ctk.CTkFrame(
            self.orchestration_panel,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=12
        )
        conversation_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # Scrollable textbox for conversation
        self.orch_response = ctk.CTkTextbox(
            conversation_frame,
            wrap="word",
            state="disabled",
            font=self.typography_manager.get_font('body'),
            fg_color=self.theme_manager.get_color('surface'),
            text_color=self.theme_manager.get_color('text_primary'),
            corner_radius=8
        )
        self.orch_response.pack(fill="both", expand=True, padx=15, pady=15)

        # Input area
        input_frame = ctk.CTkFrame(
            self.orchestration_panel,
            fg_color="transparent"
        )
        input_frame.pack(fill="x", padx=20, pady=(0, 20))

        # Text input
        input_container = ctk.CTkFrame(
            input_frame,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=12
        )
        input_container.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self.orch_input = ctk.CTkTextbox(
            input_container,
            height=80,
            wrap="word",
            font=self.typography_manager.get_font('body'),
            fg_color=self.theme_manager.get_color('surface'),
            text_color=self.theme_manager.get_color('text_primary')
        )
        self.orch_input.pack(fill="both", expand=True, padx=10, pady=10)
        self.orch_input.bind("<Return>", lambda e: self.send_orchestration_request() if not e.state & 0x1 else None)

        # Image preview area (hidden by default)
        self.image_preview_frame = ctk.CTkFrame(
            self.orchestration_panel,
            fg_color=self.theme_manager.get_color('surface'),
            corner_radius=12,
            height=100
        )
        # Pack conditionally when images are added

        # Scrollable frame for image thumbnails
        self.image_preview_container = ctk.CTkScrollableFrame(
            self.image_preview_frame,
            fg_color="transparent",
            orientation="horizontal",
            height=80
        )
        self.image_preview_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Buttons container
        btn_container = ctk.CTkFrame(input_frame, fg_color="transparent")
        btn_container.pack(side="right", fill="y")

        # Send button
        self.orch_send_btn = ctk.CTkButton(
            btn_container,
            text="Send",
            command=self.send_orchestration_request,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('primary'),
            hover_color=self.theme_manager.get_color('primary_hover')
        )
        self.orch_send_btn.pack(pady=(0, 5))

        # Clear button
        self.orch_clear_btn = ctk.CTkButton(
            btn_container,
            text="Clear",
            command=self.clear_orchestration_conversation,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_clear_btn.pack(pady=(0, 5))

        # Upload Image button
        self.orch_image_btn = ctk.CTkButton(
            btn_container,
            text="📷 Image",
            command=self.upload_image_for_ai,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_image_btn.pack(pady=(0, 5))

        # Voice Mode button
        self.orch_voice_btn = ctk.CTkButton(
            btn_container,
            text="🎤 Voice",
            command=self.toggle_voice_mode,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_voice_btn.pack()

        # Analytics Dashboard button
        self.orch_analytics_btn = ctk.CTkButton(
            btn_container,
            text="📊 Analytics",
            command=self.open_analytics_dashboard,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_analytics_btn.pack(pady=(5, 0))

        # Analyze Screen button (Smart Context vision)
        self.orch_vision_btn = ctk.CTkButton(
            btn_container,
            text="🔍 Analyze Screen",
            command=self.analyze_screen_context,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_vision_btn.pack(pady=(5, 0))

        # Council Mode button (multi-model voting)
        self.orch_council_btn = ctk.CTkButton(
            btn_container,
            text="🏛️ Council Mode",
            command=self.consult_council,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_council_btn.pack(pady=(5, 0))

        # Deep Research button (multi-round search)
        self.orch_research_btn = ctk.CTkButton(
            btn_container,
            text="🔬 Deep Research",
            command=self.start_deep_research,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_research_btn.pack(pady=(5, 0))

        # Local RAG button (personal knowledge base)
        self.orch_rag_btn = ctk.CTkButton(
            btn_container,
            text="🧠 Local RAG",
            command=self.manage_rag,
            width=100,
            height=36,
            font=self.typography_manager.get_font('body-medium'),
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        self.orch_rag_btn.pack(pady=(5, 0))

        # Initial welcome message with Jarvis capabilities
        welcome_msg = "✨ Welcome to AI Assistant (Jarvis Mode)!\n\n"

        # Show Jarvis status
        if self.mongo_memory and self.mongo_memory.available:
            welcome_msg += "🟢 Persistent Memory: Connected to MongoDB\n"
            welcome_msg += "   Your conversations are saved and can resume across sessions\n\n"
        else:
            welcome_msg += "🔴 Persistent Memory: Using local storage\n"
            welcome_msg += "   Install MongoDB for full Jarvis features\n\n"

        if self.context_engine.is_monitoring:
            welcome_msg += "👁️ Context Awareness: Active\n"
            welcome_msg += "   I can see what you're working on and adapt responses\n\n"

        welcome_msg += (
            "I can help you with:\n"
            "• Answering questions (with context awareness)\n"
            "• Writing and debugging code\n"
            "• Explaining complex topics (using advanced reasoning)\n"
            "• Creating content\n"
            "• Multi-turn conversations (I remember our chat!)\n"
            "• And much more!\n\n"
            "Type your message below and press Send or Enter.\n\n"
        )

        self._append_to_orch_response(welcome_msg, "system")

    def create_history_panel(self):
        """Create the history panel"""
        self.history_panel = ctk.CTkFrame(self.main_content)
        
        # Header with modern typography
        header_frame = ctk.CTkFrame(self.history_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(24, 12))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Transcription History",
            font=self.theme_manager.typography.get_font("display"),
            text_color=self.theme_manager.get_color("text_primary")
        )
        title_label.pack(side="left")
        
        # Results count label with modern styling
        self.history_count_label = ctk.CTkLabel(
            header_frame,
            text="",
            font=self.theme_manager.typography.get_font("body"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        self.history_count_label.pack(side="right")
        
        # Subtitle with modern typography (responsive wrapping)
        subtitle = ctk.CTkLabel(
            self.history_panel,
            text="View and manage your previous recordings",
            font=self.theme_manager.typography.get_font("body"),
            text_color=self.theme_manager.get_color("text_secondary"),
            wraplength=700
        )
        subtitle.pack(padx=20, pady=(0, 16))
        make_label_text_responsive(subtitle, self.responsive_manager, base_wraplength=700, min_wraplength=400)
        
        # Search and filter section with modern styling
        from design_system.components import ModernCard, ModernInput, ModernButton
        
        search_filter_card = ModernCard(
            self.history_panel,
            elevation="low",
            corner_radius=12
        )
        search_filter_card.pack(fill="x", padx=20, pady=(0, 16))
        
        search_filter_frame = ctk.CTkFrame(search_filter_card, fg_color="transparent")
        search_filter_frame.pack(fill="x", padx=16, pady=12)
        
        # Search bar with icon
        search_row = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        search_row.pack(fill="x", pady=(0, 8))
        
        # Search icon
        search_icon = self.icon_manager.get_icon(
            "search", 
            size=20, 
            color=self.theme_manager.get_color("text_secondary")
        )
        search_icon_label = ctk.CTkLabel(
            search_row,
            text="",
            image=search_icon
        )
        search_icon_label.image = search_icon
        search_icon_label.pack(side="left", padx=(0, 8))
        
        self.history_search_entry = ModernInput(
            search_row,
            placeholder_text="Search transcriptions...",
            height=40
        )
        self.history_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.history_search_entry.bind("<KeyRelease>", lambda e: self.debounced_refresh_history())
        
        # Clear search button with icon
        try:
            clear_icon = self.icon_manager.get_icon('x', size=20, color='#ffffff')
        except:
            clear_icon = None
        
        self.clear_search_btn = ModernButton(
            search_row,
            text="✕" if not clear_icon else "",
            icon=clear_icon,
            variant="ghost",
            width=40,
            height=40,
            command=self.clear_history_search
        )
        self.clear_search_btn.pack(side="left")
        
        # Filter row 1 - Language and Date
        filter_row1 = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        filter_row1.pack(fill="x", pady=(0, 8))
        
        # Language filter with modern styling
        lang_label = ctk.CTkLabel(
            filter_row1, 
            text="Language:", 
            font=self.theme_manager.typography.get_font("body-medium"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        lang_label.pack(side="left", padx=(0, 8))
        
        # Get unique languages from history
        self.history_language_filter = ctk.CTkOptionMenu(
            filter_row1,
            values=["All Languages"],
            width=150,
            height=36,
            fg_color=self.theme_manager.get_color("surface"),
            button_color=self.theme_manager.get_color("primary"),
            button_hover_color=self.theme_manager.get_color("primary_hover"),
            command=lambda v: self.refresh_history()
        )
        self.history_language_filter.pack(side="left", padx=(0, 16))
        
        # Filter row 2 - Duration and Sort
        filter_row2 = ctk.CTkFrame(search_filter_frame, fg_color="transparent")
        filter_row2.pack(fill="x")
        
        # Duration filter with modern styling
        duration_label = ctk.CTkLabel(
            filter_row2, 
            text="Duration:", 
            font=self.theme_manager.typography.get_font("body-medium"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        duration_label.pack(side="left", padx=(0, 8))
        
        self.history_duration_filter = ctk.CTkOptionMenu(
            filter_row2,
            values=["All Durations", "< 30 seconds", "30s - 1 min", "1 - 5 min", "5 - 10 min", "> 10 min"],
            width=150,
            height=36,
            fg_color=self.theme_manager.get_color("surface"),
            button_color=self.theme_manager.get_color("primary"),
            button_hover_color=self.theme_manager.get_color("primary_hover"),
            command=lambda v: self.refresh_history()
        )
        self.history_duration_filter.pack(side="left", padx=(0, 16))
        
        # Sort options with modern styling
        sort_label = ctk.CTkLabel(
            filter_row2, 
            text="Sort by:", 
            font=self.theme_manager.typography.get_font("body-medium"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        sort_label.pack(side="left", padx=(0, 8))
        
        self.history_sort_option = ctk.CTkOptionMenu(
            filter_row2,
            values=["Newest First", "Oldest First", "Longest First", "Shortest First", "A-Z", "Z-A"],
            width=150,
            height=36,
            fg_color=self.theme_manager.get_color("surface"),
            button_color=self.theme_manager.get_color("primary"),
            button_hover_color=self.theme_manager.get_color("primary_hover"),
            command=lambda v: self.refresh_history()
        )
        self.history_sort_option.pack(side="left", padx=(0, 16))
        
        # Clear filters button with modern styling
        clear_filters_btn = ModernButton(
            filter_row2,
            text="Clear Filters",
            variant="secondary",
            width=110,
            height=36,
            command=self.clear_history_filters
        )
        clear_filters_btn.pack(side="left", padx=(8, 0))
        
        # History list (scrollable)
        self.history_scrollable = ctk.CTkScrollableFrame(self.history_panel)
        self.history_scrollable.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load history items
        self.refresh_history()
    
    def create_dictionary_panel(self):
        """Create the dictionary management panel"""
        from design_system.components import ModernInput, ModernButton, ModernCard
        
        self.dictionary_panel = ctk.CTkFrame(self.main_content)
        
        # Header
        header_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Custom Dictionary",
            font=self.typography_manager.get_font("display")
        )
        title_label.pack(side="left")
        
        # Statistics label
        self.dict_stats_label = ctk.CTkLabel(
            header_frame,
            text="0 entries",
            font=self.typography_manager.get_font("body"),
            text_color=("#e0e0e0", "#a0a0a0")
        )
        self.dict_stats_label.pack(side="right")
        
        # Subtitle (responsive wrapping)
        subtitle = ctk.CTkLabel(
            self.dictionary_panel,
            text="Add custom words and technical terms to improve transcription accuracy",
            font=self.typography_manager.get_font("body"),
            text_color=("#e0e0e0", "#a0a0a0"),
            wraplength=700
        )
        subtitle.pack(padx=20, pady=(0, 20))
        make_label_text_responsive(subtitle, self.responsive_manager, base_wraplength=700, min_wraplength=400)
        
        # Add entry section with ModernCard
        add_frame = ModernCard(self.dictionary_panel, elevation="medium")
        add_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        add_header = ctk.CTkLabel(
            add_frame,
            text="Add New Entry",
            font=self.typography_manager.get_font("heading")
        )
        add_header.pack(padx=15, pady=(15, 10), anchor="w")
        
        # Input fields frame
        input_frame = ctk.CTkFrame(add_frame, fg_color="transparent")
        input_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        # Word input with ModernInput
        word_label = ctk.CTkLabel(
            input_frame, 
            text="Word:", 
            font=self.typography_manager.get_font("body-medium")
        )
        word_label.grid(row=0, column=0, padx=(0, 10), pady=8, sticky="w")
        
        self.dict_word_entry = ModernInput(
            input_frame,
            placeholder_text="Enter word or phrase",
            width=200
        )
        self.dict_word_entry.grid(row=0, column=1, padx=5, pady=8, sticky="ew")
        
        # Replacement input with ModernInput
        replacement_label = ctk.CTkLabel(
            input_frame, 
            text="Replacement:", 
            font=self.typography_manager.get_font("body-medium")
        )
        replacement_label.grid(row=1, column=0, padx=(0, 10), pady=8, sticky="w")
        
        self.dict_replacement_entry = ModernInput(
            input_frame,
            placeholder_text="How to display it (optional)",
            width=200
        )
        self.dict_replacement_entry.grid(row=1, column=1, padx=5, pady=8, sticky="ew")
        
        # Phonetic input with ModernInput
        phonetic_label = ctk.CTkLabel(
            input_frame, 
            text="Phonetic:", 
            font=self.typography_manager.get_font("body-medium")
        )
        phonetic_label.grid(row=2, column=0, padx=(0, 10), pady=8, sticky="w")
        
        self.dict_phonetic_entry = ModernInput(
            input_frame,
            placeholder_text="Pronunciation hint (optional)",
            width=200
        )
        self.dict_phonetic_entry.grid(row=2, column=1, padx=5, pady=8, sticky="ew")
        
        # Case sensitive checkbox
        self.dict_case_var = ctk.BooleanVar(value=False)
        self.dict_case_check = ctk.CTkCheckBox(
            input_frame,
            text="Case sensitive",
            variable=self.dict_case_var,
            font=self.typography_manager.get_font("body")
        )
        self.dict_case_check.grid(row=3, column=1, padx=5, pady=8, sticky="w")
        
        input_frame.grid_columnconfigure(1, weight=1)
        
        # Add button with icon
        add_icon = self.icon_manager.get_icon("plus", size=16, color="#ffffff")
        add_button = ModernButton(
            add_frame,
            text="Add Entry",
            command=self.add_dictionary_entry,
            variant="primary",
            icon=add_icon,
            height=38
        )
        add_button.pack(padx=15, pady=(0, 15))
        
        # Search and filter section
        search_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # Search input with icon
        search_icon = self.icon_manager.get_icon("search", size=16, color="#a0a0a0")
        self.dict_search_entry = ModernInput(
            search_frame,
            placeholder_text="Search dictionary...",
            icon=search_icon,
            height=38
        )
        self.dict_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.dict_search_entry.bind("<KeyRelease>", lambda e: self.debounced_refresh_dictionary())
        
        # Sort dropdown
        sort_label = ctk.CTkLabel(
            search_frame, 
            text="Sort by:", 
            font=self.typography_manager.get_font("body")
        )
        sort_label.pack(side="left", padx=(0, 8))
        
        self.dict_sort_var = ctk.StringVar(value="Word")
        sort_menu = ctk.CTkOptionMenu(
            search_frame,
            values=["Word", "Created", "Usage"],
            variable=self.dict_sort_var,
            command=lambda x: self.refresh_dictionary(),
            width=120,
            height=38,
            font=self.typography_manager.get_font("body"),
            fg_color=("#2a2a3e", "#1a1a2e"),
            button_color=("#f59e0b", "#ea580c"),
            button_hover_color=("#ea580c", "#c2410c")
        )
        sort_menu.pack(side="left")
        
        # Dictionary entries list
        list_frame = ModernCard(self.dictionary_panel, elevation="medium")
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scrollable frame for entries
        self.dict_scroll_frame = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent"
        )
        self.dict_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Action buttons at bottom (responsive)
        action_frame = ctk.CTkFrame(self.dictionary_panel, fg_color="transparent")
        action_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Export button with icon
        export_icon = self.icon_manager.get_icon("upload", size=16, color="#f59e0b")
        export_btn = ModernButton(
            action_frame,
            text="Export Dictionary",
            command=self.export_dictionary,
            variant="secondary",
            icon=export_icon,
            height=38
        )
        
        # Import button with icon
        import_icon = self.icon_manager.get_icon("download", size=16, color="#f59e0b")
        import_btn = ModernButton(
            action_frame,
            text="Import Dictionary",
            command=self.import_dictionary,
            variant="secondary",
            icon=import_icon,
            height=38
        )
        
        # Clear button with icon
        clear_icon = self.icon_manager.get_icon("trash-2", size=16, color="#ffffff")
        clear_btn = ModernButton(
            action_frame,
            text="Clear All",
            command=self.clear_dictionary,
            variant="danger",
            icon=clear_icon,
            height=38
        )
        
        # Create responsive button group for dictionary actions
        dict_button_group = ResponsiveButtonGroup(
            action_frame,
            self.responsive_manager,
            wrap_threshold=800
        )
        
        dict_button_group.add_button(export_btn, {'side': 'left', 'padx': (0, 10)})
        dict_button_group.add_button(import_btn, {'side': 'left', 'padx': (0, 10)})
        dict_button_group.add_button(clear_btn, {'side': 'right', 'padx': 0})
        
        dict_button_group.layout()
        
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

        # Subtitle (responsive wrapping)
        subtitle = ctk.CTkLabel(
            self.edit_panel,
            text="Edit and refine your transcriptions with undo/redo and find/replace support",
            font=ctk.CTkFont(size=14),
            text_color="#b0b0b0",
            wraplength=700
        )
        subtitle.pack(padx=20, pady=(0, 20))
        make_label_text_responsive(subtitle, self.responsive_manager, base_wraplength=700, min_wraplength=400)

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

        # AI Prompts section - Modern minimal design
        prompts_frame = ctk.CTkFrame(
            self.edit_panel,
            fg_color=("#f8f9fa", "#0a0e1a"),
            corner_radius=12
        )
        prompts_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Compact header with emoji
        prompts_header = ctk.CTkLabel(
            prompts_frame,
            text="✨ AI Prompts",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        prompts_header.pack(padx=20, pady=(15, 8), anchor="w")

        # Single row layout - more compact
        prompts_controls = ctk.CTkFrame(prompts_frame, fg_color="transparent")
        prompts_controls.pack(fill="x", padx=20, pady=(0, 12))

        # Define prompt templates
        self.prompt_templates = {
            "Fix Grammar & Punctuation": "Fix all grammar, punctuation, and spelling errors in the following text. Keep the meaning and tone exactly the same.",
            "Make More Formal": "Rewrite the following text in a more formal, professional tone suitable for business communication.",
            "Make More Casual": "Rewrite the following text in a more casual, conversational tone.",
            "Simplify Language": "Simplify the following text to make it easier to understand. Use simpler words and shorter sentences.",
            "Expand & Add Detail": "Expand the following text by adding more detail, examples, and explanations.",
            "Summarize (Brief)": "Create a brief summary of the following text in 2-3 sentences.",
            "Summarize (Detailed)": "Create a detailed summary of the following text, covering all main points.",
            "Extract Key Points": "Extract the key points from the following text as a bullet list.",
            "Translate to Spanish": "Translate the following text to Spanish.",
            "Translate to French": "Translate the following text to French.",
            "Translate to German": "Translate the following text to German.",
            "Custom": ""
        }

        # Dropdown (no label, cleaner)
        self.ai_prompt_combo = ctk.CTkComboBox(
            prompts_controls,
            values=list(self.prompt_templates.keys()),
            width=200,
            height=36,
            font=ctk.CTkFont(size=12),
            command=self.on_prompt_template_change,
            button_color=("#f59e0b", "#ea580c"),
            button_hover_color=("#ea580c", "#c2410c"),
            border_color=("#f59e0b", "#ea580c")
        )
        self.ai_prompt_combo.set("Fix Grammar & Punctuation")
        self.ai_prompt_combo.pack(side="left", padx=(0, 8))

        # Prompt text entry (flexible width)
        self.ai_prompt_text = ctk.CTkEntry(
            prompts_controls,
            placeholder_text="Or type a custom prompt...",
            font=ctk.CTkFont(size=12),
            height=36,
            border_color=("gray70", "#2a2f3a")
        )
        self.ai_prompt_text.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Set initial prompt text
        self.ai_prompt_text.insert(0, self.prompt_templates["Fix Grammar & Punctuation"])

        # Apply button with modern orange gradient
        self.apply_prompt_button = ctk.CTkButton(
            prompts_controls,
            text="✨ Apply",
            command=self.apply_ai_prompt,
            width=110,
            height=36,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c"),
            corner_radius=8
        )
        self.apply_prompt_button.pack(side="left")

        # Status label (inline, below)
        self.prompt_status_label = ctk.CTkLabel(
            prompts_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=("#666", "#999"),
            anchor="w"
        )
        self.prompt_status_label.pack(padx=20, pady=(0, 12), anchor="w")

        # Action buttons (responsive)
        action_frame = ctk.CTkFrame(self.edit_panel, fg_color="transparent")
        action_frame.pack(fill="x", padx=20, pady=(0, 20))

        # Copy button
        copy_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        copy_container.pack(side="left", padx=3)
        
        self.editor_copy_button = ctk.CTkButton(
            copy_container,
            text="📋",
            command=self.copy_editor_content,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18)
        )
        self.editor_copy_button.pack()
        ctk.CTkLabel(copy_container, text="Copy", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Save button
        save_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        save_container.pack(side="left", padx=3)
        
        self.editor_save_button = ctk.CTkButton(
            save_container,
            text="💾",
            command=self.save_editor_to_history,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
        )
        self.editor_save_button.pack()
        ctk.CTkLabel(save_container, text="Save", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Export button
        export_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        export_container.pack(side="left", padx=3)
        
        self.editor_export_button = ctk.CTkButton(
            export_container,
            text="📤",
            command=self.export_editor_content,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18)
        )
        self.editor_export_button.pack()
        ctk.CTkLabel(export_container, text="Export", font=ctk.CTkFont(size=9), text_color="#888").pack()

        # Clear button
        clear_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        clear_container.pack(side="left", padx=3)
        
        self.editor_clear_button = ctk.CTkButton(
            clear_container,
            text="🗑️",
            command=self.clear_editor,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#f8f9fa", "#0a0e1a"),
            hover_color="darkgray"
        )
        self.editor_clear_button.pack()
        ctk.CTkLabel(clear_container, text="Clear", font=ctk.CTkFont(size=9), text_color="#888").pack()
        
        # Magic Wand button
        magic_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        magic_container.pack(side="left", padx=3)
        
        self.editor_magic_wand_button = ctk.CTkButton(
            magic_container,
            text="✨",
            command=self.enhance_editor_with_ai,
            width=44,
            height=44,
            font=ctk.CTkFont(size=18),
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
        )
        self.editor_magic_wand_button.pack()
        ctk.CTkLabel(magic_container, text="Enhance", font=ctk.CTkFont(size=9), text_color="#888").pack()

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
    
    def on_editor_click(self, event):
        """Handle click events in the editor (for smart suggestions)"""
        # This is a placeholder for future smart suggestions feature
        # Currently does nothing but prevents the error
        pass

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
            self.editor_textbox.tag_config("highlight", background="#f59e0b", foreground="white")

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
                self.editor_textbox.tag_config("highlight", background="#f59e0b", foreground="white")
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
            self.editor_textbox.tag_config("highlight", background="#f59e0b", foreground="white")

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
                self.editor_textbox.tag_config("highlight", background="#f59e0b", foreground="white")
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
            text=content,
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
    
    def enhance_editor_with_ai(self):
        """Enhance editor text using AI (Magic Wand feature)"""
        # Get current editor text
        editor_text = self.editor_textbox.get("1.0", "end-1c").strip()
        
        # Check if there's text to enhance
        if not editor_text or editor_text == "Start typing or load a transcription from history to edit...":
            self.edit_word_count_label.configure(text="No text to enhance")
            self.after(2000, self.update_editor_word_count)
            return
        
        # Check if AI provider is configured
        provider = self.settings_manager.get_setting("ai_provider", "openrouter")
        api_key = self.ai_provider_manager.get_api_key(provider)
        
        if not api_key:
            provider_name = self.ai_provider_manager.PROVIDERS.get(provider, {}).get('name', provider)
            self.edit_word_count_label.configure(text=f"No API key for {provider_name}")
            self.show_error(
                f"AI Enhancement requires an API key.\n\n"
                f"Please configure your {provider_name} API key in Settings > AI Enhancement."
            )
            self.after(2000, self.update_editor_word_count)
            return
        
        # Store original text for potential undo
        self.editor_original_text = editor_text
        
        # Disable button during processing
        self.editor_magic_wand_button.configure(state="disabled")
        
        # Show processing message
        self.edit_word_count_label.configure(text="✨ Enhancing with AI...")
        
        # Run AI enhancement in background thread
        threading.Thread(
            target=self._enhance_editor_with_ai_thread,
            args=(editor_text, provider),
            daemon=True
        ).start()
    
    def _enhance_editor_with_ai_thread(self, text: str, provider: str):
        """Background thread for editor AI enhancement"""
        try:
            # Progress callback to update UI
            def progress_callback(message):
                self.after(0, lambda: self.edit_word_count_label.configure(text=f"✨ {message}"))

            # Call Prime-Chaos adapter for stability-aware enhancement
            result, stability = self.prime_chaos_adapter.enhance_text_with_stability(
                text,
                provider,
                progress_callback=progress_callback
            )

            # Add stability metadata to result
            result['stability_score'] = stability.value
            result['confidence_level'] = stability.confidence_level()
            result['drift'] = stability.drift

            # Update UI on main thread
            self.after(0, lambda: self._handle_editor_ai_enhancement_result(result))
            
        except Exception as e:
            self.logger.error(f"Editor AI enhancement error: {e}")
            self.after(0, lambda: self._handle_editor_ai_enhancement_result({
                'success': False,
                'error': str(e)
            }))
    
    def _handle_editor_ai_enhancement_result(self, result: dict):
        """Handle editor AI enhancement result on main thread"""
        # Re-enable button
        self.editor_magic_wand_button.configure(state="normal")
        
        if result['success']:
            # Update editor with enhanced text
            self.editor_textbox.delete("1.0", "end")
            self.editor_textbox.insert("1.0", result['text'])
            
            # Update word count
            self.update_editor_word_count()
            
            # Show success message
            tokens = result.get('tokens_used', 0)
            if tokens > 0:
                self.edit_word_count_label.configure(text=f"✓ Enhanced! ({tokens} tokens)")
            else:
                self.edit_word_count_label.configure(text="✓ Enhanced!")
            
            self.after(3000, self.update_editor_word_count)
            self.logger.info(f"Editor AI enhancement completed successfully")
        else:
            # Show error
            error_msg = result.get('error', 'Unknown error')
            self.edit_word_count_label.configure(text="✗ Enhancement failed")
            self.show_error(f"AI Enhancement Error:\n\n{error_msg}")
            self.after(2000, self.update_editor_word_count)
            self.logger.error(f"Editor AI enhancement failed: {error_msg}")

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
                fg_color=("#fbbf24", "#f59e0b"),
                hover_color=("#f59e0b", "#ea580c")
            )
            load_btn.pack(anchor="e", padx=10, pady=(0, 10))

        # Close button
        close_btn = ctk.CTkButton(
            dialog,
            text="Cancel",
            command=dialog.destroy,
            width=100,
            fg_color=("#f8f9fa", "#0a0e1a"),
            hover_color="darkgray"
        )
        close_btn.pack(pady=(0, 20))

    # AI Prompts Methods
    
    def on_prompt_template_change(self, value):
        """Handle prompt template selection change"""
        # Update the text field with the selected template
        prompt_text = self.prompt_templates.get(value, "")
        self.ai_prompt_text.delete(0, "end")
        if prompt_text:
            self.ai_prompt_text.insert(0, prompt_text)

    def apply_ai_prompt(self):
        """Apply custom AI prompt to editor text"""
        # Get current editor text
        editor_text = self.editor_textbox.get("1.0", "end-1c").strip()
        
        # Check if there's text to process
        if not editor_text or editor_text == "Start typing or load a transcription from history to edit...":
            self.prompt_status_label.configure(text="No text to process", text_color="#ef4444")
            self.after(3000, lambda: self.prompt_status_label.configure(text=""))
            return
        
        # Check if AI provider is configured
        provider = self.settings_manager.get_setting("ai_provider", "openrouter")
        api_key = self.ai_provider_manager.get_api_key(provider)
        
        if not api_key:
            provider_name = self.ai_provider_manager.PROVIDERS.get(provider, {}).get('name', provider)
            self.prompt_status_label.configure(text=f"No API key for {provider_name}", text_color="#ef4444")
            self.show_error(
                f"AI Prompts require an API key.\n\n"
                f"Please configure your {provider_name} API key in Settings > AI Enhancement."
            )
            self.after(3000, lambda: self.prompt_status_label.configure(text=""))
            return
        
        # Get custom instruction from text field
        instruction = self.ai_prompt_text.get().strip()
        
        if not instruction:
            self.prompt_status_label.configure(text="Please enter a prompt", text_color="#ef4444")
            self.after(3000, lambda: self.prompt_status_label.configure(text=""))
            return
        
        # Store original text for potential undo
        self.editor_original_text = editor_text
        
        # Disable button during processing
        self.apply_prompt_button.configure(state="disabled")
        
        # Show processing message
        self.prompt_status_label.configure(text="Processing...", text_color="#fbbf24")
        
        # Run AI prompt in background thread
        threading.Thread(
            target=self._apply_ai_prompt_thread,
            args=(editor_text, provider, instruction),
            daemon=True
        ).start()
    
    def _apply_ai_prompt_thread(self, text: str, provider: str, instruction: str):
        """Background thread for AI prompt processing"""
        try:
            # Create custom prompt
            custom_prompt = f"{instruction}\n\nText to process:\n{text}"

            # Use Prime-Chaos adapter for stability-aware enhancement
            result, stability = self.prime_chaos_adapter.enhance_text_with_stability(
                custom_prompt,
                provider,
                progress_callback=lambda msg: self.after(0, lambda: self.prompt_status_label.configure(text=msg, text_color="#fbbf24"))
            )

            # Add stability metadata to result
            result['stability_score'] = stability.value
            result['confidence_level'] = stability.confidence_level()
            result['drift'] = stability.drift

            # Update UI on main thread
            self.after(0, lambda: self._handle_ai_prompt_result(result))
            
        except Exception as e:
            self.logger.error(f"AI prompt error: {e}")
            self.after(0, lambda: self._handle_ai_prompt_result({
                'success': False,
                'error': str(e)
            }))
    
    def _handle_ai_prompt_result(self, result: dict):
        """Handle AI prompt result on main thread"""
        # Re-enable button
        self.apply_prompt_button.configure(state="normal")
        
        if result['success']:
            # Update editor with processed text
            self.editor_textbox.delete("1.0", "end")
            self.editor_textbox.insert("1.0", result['text'])
            
            # Update word count
            self.update_editor_word_count()
            
            # Show success message
            tokens = result.get('tokens_used', 0)
            if tokens > 0:
                self.prompt_status_label.configure(text=f"✓ Done! ({tokens} tokens)", text_color="#4ade80")
            else:
                self.prompt_status_label.configure(text="✓ Done!", text_color="#4ade80")
            
            self.after(3000, lambda: self.prompt_status_label.configure(text=""))
            self.logger.info(f"AI prompt completed successfully")
        else:
            # Show error
            error_msg = result.get('error', 'Unknown error')
            self.prompt_status_label.configure(text="✗ Failed", text_color="#ef4444")
            self.show_error(f"AI Prompt Error:\n\n{error_msg}")
            self.after(3000, lambda: self.prompt_status_label.configure(text=""))
            self.logger.error(f"AI prompt failed: {error_msg}")
    
    def show_custom_prompt_dialog(self, text: str, provider: str):
        """Show dialog for custom AI prompt"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Custom AI Prompt")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (300 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Header
        ctk.CTkLabel(
            dialog,
            text="Enter Custom Prompt",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(padx=20, pady=(20, 10))
        
        # Info
        ctk.CTkLabel(
            dialog,
            text="Describe how you want to transform the text:",
            font=ctk.CTkFont(size=12),
            text_color="#888"
        ).pack(padx=20, pady=(0, 10))
        
        # Prompt input
        prompt_textbox = ctk.CTkTextbox(
            dialog,
            height=100,
            font=ctk.CTkFont(size=12)
        )
        prompt_textbox.pack(padx=20, pady=10, fill="both", expand=True)
        prompt_textbox.insert("1.0", "Make this text more...")
        
        # Buttons
        button_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        button_frame.pack(padx=20, pady=20)
        
        def apply_custom():
            instruction = prompt_textbox.get("1.0", "end-1c").strip()
            if instruction:
                dialog.destroy()
                self.editor_original_text = text
                self.apply_prompt_button.configure(state="disabled")
                self.prompt_status_label.configure(text="Processing...", text_color="#fbbf24")
                threading.Thread(
                    target=self._apply_ai_prompt_thread,
                    args=(text, provider, instruction),
                    daemon=True
                ).start()
        
        ctk.CTkButton(
            button_frame,
            text="Apply",
            command=apply_custom,
            width=100,
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            width=100,
            fg_color=("#f8f9fa", "#0a0e1a")
        ).pack(side="left", padx=5)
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
            fg_color=("#f8f9fa", "#0a0e1a"),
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
        from design_system.components import ModernCard, ModernSwitch, ModernComboBox
        
        self.settings_panel = ctk.CTkFrame(self.main_content)
        
        # Header
        header_frame = ctk.CTkFrame(self.settings_panel, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Settings",
            font=self.typography_manager.get_font('display')
        )
        title_label.pack(side="left")
        
        # Subtitle (responsive wrapping)
        subtitle = ctk.CTkLabel(
            self.settings_panel,
            text="Configure your transcription preferences",
            font=self.typography_manager.get_font('body'),
            text_color="#e0e0e0",
            wraplength=700
        )
        subtitle.pack(padx=20, pady=(0, 20))
        make_label_text_responsive(subtitle, self.responsive_manager, base_wraplength=700, min_wraplength=400)
        
        # Scrollable settings area
        settings_scroll = ctk.CTkScrollableFrame(self.settings_panel)
        settings_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Transcription Settings
        trans_section = ModernCard(settings_scroll, elevation='medium')
        trans_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            trans_section,
            text="Transcription Settings",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Language selection
        lang_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        lang_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(lang_frame, text="Language:", width=150).pack(side="left")
        self.language_combo = ModernComboBox(
            lang_frame,
            values=["English", "Spanish", "French", "German", "Italian",
                   "Portuguese", "Chinese", "Japanese", "Auto-detect"],
            width=200,
            command=self.on_language_change
        )
        self.language_combo.set(self.settings_manager.get_setting("language", "English"))
        self.language_combo.pack(side="left", padx=10)

        # Context Mode selection
        mode_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        mode_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(mode_frame, text="Context Mode:", width=150).pack(side="left")
        mode_values = [mode['name'] for mode in self.mode_manager.get_all_modes()]
        self.mode_combo = ModernComboBox(
            mode_frame,
            values=mode_values,
            width=200,
            command=self.on_context_mode_change
        )
        # Set current mode
        current_mode_info = self.mode_manager.get_mode_info(self.mode_manager.get_current_mode())
        self.mode_combo.set(current_mode_info['name'])
        self.mode_combo.pack(side="left", padx=10)

        # Context mode info with icon
        current_mode = self.mode_manager.get_current_mode()
        mode_info_text = f"{self.mode_manager.get_mode_info(current_mode)['icon']} {self.mode_manager.get_mode_info(current_mode)['description']}"
        self.mode_info_label = ctk.CTkLabel(
            mode_frame,
            text=mode_info_text,
            font=("Inter", 11),
            text_color="#888888"
        )
        self.mode_info_label.pack(side="left", padx=10)

        # Model selection
        model_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        model_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(model_frame, text="Model:", width=150).pack(side="left")
        self.model_combo = ModernComboBox(
            model_frame,
            values=["base", "small", "medium", "large"],
            width=200,
            command=self.on_model_change
        )
        self.model_combo.set(self.settings_manager.get_setting("model", "base"))
        self.model_combo.pack(side="left", padx=10)

        # Model info label
        model_info = ctk.CTkLabel(
            model_frame,
            text="(Local only - Cloud uses large-v2)",
            font=("Inter", 11),
            text_color="#888888"
        )
        model_info.pack(side="left", padx=10)

        # Whisper Mode selection (Local vs Cloud)
        whisper_mode_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        whisper_mode_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(whisper_mode_frame, text="Transcription Mode:", width=150).pack(side="left")
        self.whisper_mode_combo = ModernComboBox(
            whisper_mode_frame,
            values=["local", "cloud"],
            width=200,
            command=self.on_whisper_mode_change
        )
        current_mode = self.settings_manager.get_setting("whisper_mode", "local")
        self.whisper_mode_combo.set(current_mode)
        self.whisper_mode_combo.pack(side="left", padx=10)

        # Disable model selection if cloud mode is active
        if current_mode == "cloud":
            self.model_combo.configure(state="disabled")

        # Info label for cloud mode
        mode_info = ctk.CTkLabel(
            whisper_mode_frame,
            text="(Cloud: Faster, requires OpenAI API key)",
            font=("Inter", 11),
            text_color="#888888"
        )
        mode_info.pack(side="left", padx=10)

        # Auto-save toggle
        autosave_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        autosave_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(autosave_frame, text="Auto-save transcriptions:", width=150).pack(side="left")
        self.autosave_switch = ModernSwitch(
            autosave_frame,
            text="",
            command=self.on_autosave_change
        )
        if self.settings_manager.get_setting("autosave", True):
            self.autosave_switch.select()
        self.autosave_switch.pack(side="left", padx=10)
        
        # Streaming transcription toggle
        streaming_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        streaming_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(streaming_frame, text="Real-time transcription:", width=150).pack(side="left")
        self.streaming_switch = ModernSwitch(
            streaming_frame,
            text="Show text as you speak",
            command=self.on_streaming_change
        )
        if self.streaming_enabled:
            self.streaming_switch.select()
        self.streaming_switch.pack(side="left", padx=10)
        
        # VAD toggle
        vad_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        vad_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(vad_frame, text="Voice Activity Detection:", width=150).pack(side="left")
        self.vad_switch = ModernSwitch(
            vad_frame,
            text="Auto-segment by pauses",
            command=self.on_vad_change
        )
        if self.settings_manager.get_setting("use_vad", True):
            self.vad_switch.select()
        self.vad_switch.pack(side="left", padx=10)
        
        # VAD sensitivity
        vad_sens_frame = ctk.CTkFrame(trans_section, fg_color="transparent")
        vad_sens_frame.pack(fill="x", padx=20, pady=(12, 20))
        
        ctk.CTkLabel(vad_sens_frame, text="VAD Sensitivity:", width=150).pack(side="left")
        self.vad_sensitivity_combo = ModernComboBox(
            vad_sens_frame,
            values=["Low", "Medium", "High"],
            width=200,
            command=self.on_vad_sensitivity_change
        )
        self.vad_sensitivity_combo.set(self.settings_manager.get_setting("vad_sensitivity", "Medium"))
        self.vad_sensitivity_combo.pack(side="left", padx=10)
        
        # Speaker Diarization Settings
        speaker_section = ModernCard(settings_scroll, elevation='medium')
        speaker_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            speaker_section,
            text="Speaker Diarization",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Enable speaker diarization
        diarization_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        diarization_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(diarization_frame, text="Enable Speaker Detection:", width=150).pack(side="left")
        self.diarization_switch = ModernSwitch(
            diarization_frame,
            text="Identify multiple speakers",
            command=self.on_diarization_change
        )
        if self.settings_manager.get_setting("enable_diarization", False):
            self.diarization_switch.select()
        self.diarization_switch.pack(side="left", padx=10)

        # HuggingFace token (required for diarization)
        hf_token_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        hf_token_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(hf_token_frame, text="HuggingFace Token:", width=150).pack(side="left")
        self.hf_token_entry = ctk.CTkEntry(
            hf_token_frame,
            width=300,
            placeholder_text="hf_...",
            show="*"
        )
        self.hf_token_entry.insert(0, self.settings_manager.get_setting("huggingface_token", ""))
        self.hf_token_entry.pack(side="left", padx=10)

        ctk.CTkButton(
            hf_token_frame,
            text="Save",
            width=80,
            command=lambda: self.save_hf_token(self.hf_token_entry.get())
        ).pack(side="left", padx=5)

        # Info label for HuggingFace token
        hf_info_label = ctk.CTkLabel(
            hf_token_frame,
            text="Get token at huggingface.co/settings/tokens",
            font=("Segoe UI", 10),
            text_color="#888888"
        )
        hf_info_label.pack(side="left", padx=10)

        # Number of speakers
        num_speakers_frame = ctk.CTkFrame(speaker_section, fg_color="transparent")
        num_speakers_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(num_speakers_frame, text="Number of Speakers:", width=150).pack(side="left")
        self.num_speakers_combo = ModernComboBox(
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
        speaker_names_frame.pack(fill="x", padx=20, pady=12)
        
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
        color_coded_frame.pack(fill="x", padx=20, pady=(12, 20))
        
        ctk.CTkLabel(color_coded_frame, text="Color-coded Display:", width=150).pack(side="left")
        self.color_coded_switch = ModernSwitch(
            color_coded_frame,
            text="Show speakers in different colors",
            command=self.on_color_coded_change
        )
        if self.settings_manager.get_setting("color_coded_speakers", True):
            self.color_coded_switch.select()
        self.color_coded_switch.pack(side="left", padx=10)
        
        # Audio Settings
        audio_section = ModernCard(settings_scroll, elevation='medium')
        audio_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            audio_section,
            text="Audio Settings",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Audio device selection
        device_frame = ctk.CTkFrame(audio_section, fg_color="transparent")
        device_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(device_frame, text="Input Device:", width=150).pack(side="left")
        
        # Get available audio devices
        devices = self.audio_recorder.get_input_devices()
        device_names = [d['name'] for d in devices]

        # Always include "Default" as the first option (uses Windows default input device)
        if device_names:
            device_names = ["Default"] + device_names
        else:
            device_names = ["Default"]

        self.device_combo = ModernComboBox(
            device_frame,
            values=device_names,
            width=300,
            command=self.on_device_change
        )
        current_device = self.settings_manager.get_setting("audio_device", "Default")
        if current_device in device_names:
            self.device_combo.set(current_device)
        else:
            self.device_combo.set("Default")
        self.device_combo.pack(side="left", padx=10)
        
        # Sample rate
        samplerate_frame = ctk.CTkFrame(audio_section, fg_color="transparent")
        samplerate_frame.pack(fill="x", padx=20, pady=(12, 20))
        
        ctk.CTkLabel(samplerate_frame, text="Sample Rate:", width=150).pack(side="left")
        self.samplerate_combo = ModernComboBox(
            samplerate_frame,
            values=["16000 Hz", "22050 Hz", "44100 Hz", "48000 Hz"],
            width=200,
            command=self.on_samplerate_change
        )
        current_rate = str(self.settings_manager.get_setting("sample_rate", 16000))
        self.samplerate_combo.set(f"{current_rate} Hz")
        self.samplerate_combo.pack(side="left", padx=10)
        
        # Export Settings
        export_section = ModernCard(settings_scroll, elevation='medium')
        export_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            export_section,
            text="Export Settings",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Default export format
        format_frame = ctk.CTkFrame(export_section, fg_color="transparent")
        format_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(format_frame, text="Default Format:", width=150).pack(side="left")
        self.format_combo = ModernComboBox(
            format_frame,
            values=["Text (.txt)", "Markdown (.md)", "JSON (.json)", "Word (.docx)", "PDF (.pdf)", "SRT Subtitle (.srt)", "VTT Subtitle (.vtt)"],
            width=200,
            command=self.on_format_change
        )
        self.format_combo.set(self.settings_manager.get_setting("export_format", "Text (.txt)"))
        self.format_combo.pack(side="left", padx=10)
        
        # Include timestamps
        timestamp_frame = ctk.CTkFrame(export_section, fg_color="transparent")
        timestamp_frame.pack(fill="x", padx=20, pady=(12, 20))
        
        ctk.CTkLabel(timestamp_frame, text="Include timestamps:", width=150).pack(side="left")
        self.timestamp_switch = ModernSwitch(
            timestamp_frame,
            text="",
            command=self.on_timestamp_change
        )
        if self.settings_manager.get_setting("include_timestamps", True):
            self.timestamp_switch.select()
        self.timestamp_switch.pack(side="left", padx=10)

        # History Log Settings
        history_section = ModernCard(settings_scroll, elevation='medium')
        history_section.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            history_section,
            text="History Log",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))

        history_entries = len(self.history_manager.get_entries())
        history_file_path = os.path.abspath(self.history_manager.history_file)
        history_summary = (
            f"{history_entries} saved entr{'y' if history_entries == 1 else 'ies'}\n"
            f"Stored in: {history_file_path}"
        )
        self.history_log_summary_label = ctk.CTkLabel(
            history_section,
            text=history_summary,
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            justify="left",
            wraplength=650
        )
        self.history_log_summary_label.pack(anchor="w", padx=20, pady=(0, 12))

        history_actions = ctk.CTkFrame(history_section, fg_color="transparent")
        history_actions.pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkButton(
            history_actions,
            text="Export Markdown Log",
            width=180,
            command=lambda: self.export_history_log("md")
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            history_actions,
            text="Export Text Log",
            width=160,
            command=lambda: self.export_history_log("txt")
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            history_actions,
            text="Open Data Folder",
            width=150,
            command=self.open_history_folder
        ).pack(side="left")

        # Hotkey & Recording Settings
        hotkey_section = ModernCard(settings_scroll, elevation='medium')
        hotkey_section.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            hotkey_section,
            text="Hotkeys & Recording",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))

        # Recording mode selection
        recording_mode_frame = ctk.CTkFrame(hotkey_section, fg_color="transparent")
        recording_mode_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(recording_mode_frame, text="Recording Mode:", width=150).pack(side="left")
        self.recording_mode_combo = ModernComboBox(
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
        global_hotkey_toggle_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(global_hotkey_toggle_frame, text="Global Hotkey:", width=150).pack(side="left")
        self.global_hotkey_switch = ModernSwitch(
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
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0"
        )
        hotkey_info.pack(anchor="w", padx=20, pady=(5, 20))

        # Quick Insert Settings
        quick_insert_section = ModernCard(settings_scroll, elevation='medium')
        quick_insert_section.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            quick_insert_section,
            text="Quick Insert Mode",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))

        # Quick insert description
        quick_insert_desc = ctk.CTkLabel(
            quick_insert_section,
            text="Press a global shortcut to record from anywhere and automatically insert transcribed text into your active application.\nDefault: Ctrl+Shift+Space | Terminal-safe shortcut: F8 (works everywhere, no conflicts)",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            wraplength=600,
            justify="left"
        )
        quick_insert_desc.pack(anchor="w", padx=20, pady=(0, 16))

        # Enable quick insert
        quick_insert_enable_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        quick_insert_enable_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(quick_insert_enable_frame, text="Enable Quick Insert:", width=150).pack(side="left")
        self.quick_insert_switch = ModernSwitch(
            quick_insert_enable_frame,
            text="Enable quick insert with popup overlay (Ctrl+Shift+Space)",
            command=self.on_quick_insert_toggle
        )
        if self.settings_manager.get_setting("enable_quick_insert", True):
            self.quick_insert_switch.select()
        self.quick_insert_switch.pack(side="left", padx=10)

        # Quick insert mode (toggle vs hold)
        quick_insert_mode_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        quick_insert_mode_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(quick_insert_mode_frame, text="Quick Insert Mode:", width=150).pack(side="left")
        self.quick_insert_mode_combo = ModernComboBox(
            quick_insert_mode_frame,
            values=["Toggle (Press once to start/stop)", "Hold (Hold key to record)"],
            width=300,
            command=self.on_quick_insert_mode_change
        )
        current_qi_mode = self.settings_manager.get_setting("quick_insert_mode", "toggle")
        qi_mode_display = "Toggle (Press once to start/stop)" if current_qi_mode == "toggle" else "Hold (Hold key to record)"
        self.quick_insert_mode_combo.set(qi_mode_display)
        self.quick_insert_mode_combo.pack(side="left", padx=10)

        # Text insertion method
        insert_method_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        insert_method_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(insert_method_frame, text="Insertion Method:", width=150).pack(side="left")
        self.insert_method_combo = ModernComboBox(
            insert_method_frame,
            values=["Type (Simulate typing)", "Paste (Clipboard paste)"],
            width=300,
            command=self.on_insert_method_change
        )
        current_method = self.settings_manager.get_setting("quick_insert_method", "type")
        method_display = "Type (Simulate typing)" if current_method == "type" else "Paste (Clipboard paste)"
        self.insert_method_combo.set(method_display)
        self.insert_method_combo.pack(side="left", padx=10)

        # Show recording overlay toggle
        show_overlay_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        show_overlay_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(show_overlay_frame, text="Recording Overlay:", width=150).pack(side="left")
        self.show_overlay_switch = ModernSwitch(
            show_overlay_frame,
            text="Show glass UI with audio visualization",
            command=self.on_show_overlay_change
        )
        if self.settings_manager.get_setting("show_recording_overlay", True):
            self.show_overlay_switch.select()
        self.show_overlay_switch.pack(side="left", padx=10)

        # Overlay position
        overlay_position_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        overlay_position_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(overlay_position_frame, text="Overlay Position:", width=150).pack(side="left")
        self.overlay_position_combo = ModernComboBox(
            overlay_position_frame,
            values=["Top", "Center", "Bottom"],
            width=200,
            command=self.on_overlay_position_change
        )
        current_position = self.settings_manager.get_setting("overlay_position", "bottom")
        self.overlay_position_combo.set(current_position.capitalize())
        self.overlay_position_combo.pack(side="left", padx=10)

        # Terminal-safe shortcut setting
        shortcut_frame = ctk.CTkFrame(quick_insert_section, fg_color="transparent")
        shortcut_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(shortcut_frame, text="Quick Shortcut:", width=150).pack(side="left")
        self.quick_shortcut_combo = ModernComboBox(
            shortcut_frame,
            values=["F8", "F9", "F10", "F12", "None (disable)"],
            width=200,
            command=self.on_quick_shortcut_change
        )
        current_shortcut = self.settings_manager.get_setting("quick_insert_shortcut", "F8")
        self.quick_shortcut_combo.set(current_shortcut if current_shortcut else "None (disable)")
        self.quick_shortcut_combo.pack(side="left", padx=10)

        ctk.CTkLabel(
            shortcut_frame,
            text="Terminal-safe",
            font=self.typography_manager.get_font('caption'),
            text_color="#4ade80"
        ).pack(side="left", padx=5)

        # Quick insert info
        quick_insert_info = ctk.CTkLabel(
            quick_insert_section,
            text="💡 F8 works everywhere — terminals, browsers, editors. No modifier conflicts. Ctrl+Shift+Space also works.",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            wraplength=600,
            justify="left"
        )
        quick_insert_info.pack(anchor="w", padx=20, pady=(5, 20))

        # Appearance Settings
        appearance_section = ModernCard(settings_scroll, elevation='medium')
        appearance_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            appearance_section,
            text="Appearance",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Theme mode selection (Dark mode only for better experience)
        theme_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        theme_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(theme_frame, text="Theme Mode:", width=150).pack(side="left")
        ctk.CTkLabel(
            theme_frame, 
            text="Dark (Light mode disabled for better experience)",
            text_color=self.theme_manager.get_color('text_secondary')
        ).pack(side="left", padx=10)
        
        # Force dark mode
        self.settings_manager.set_setting("appearance_mode", "dark")
        ctk.set_appearance_mode("dark")
        
        # Color scheme selection with visual preview
        color_scheme_label = ctk.CTkLabel(
            appearance_section,
            text="Color Scheme:",
            font=self.typography_manager.get_font('body-medium')
        )
        color_scheme_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        # Theme cards container
        theme_cards_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        theme_cards_frame.pack(fill="x", padx=20, pady=(0, 12))
        
        # Define theme options with colors (minimal palette)
        theme_options = [
            ("orange", "Orange Sunset", "#fbbf24"),
            ("green", "Forest Green", "#10b981")
        ]
        
        current_scheme = self.settings_manager.get_setting("color_scheme", "orange")
        self.theme_card_buttons = {}
        
        for scheme_id, scheme_name, accent_color in theme_options:
            # Create theme card
            theme_card = ctk.CTkFrame(
                theme_cards_frame,
                fg_color=("gray85", "#0a0e1a"),
                corner_radius=10,
                border_width=2 if scheme_id == current_scheme else 0,
                border_color=accent_color if scheme_id == current_scheme else ("gray85", "#0a0e1a")
            )
            theme_card.pack(side="left", padx=(0, 12), pady=4)
            
            # Make card clickable
            theme_button = ctk.CTkButton(
                theme_card,
                text="",
                fg_color="transparent",
                hover_color=("gray75", "#12161f"),
                width=120,
                height=80,
                command=lambda s=scheme_id: self.on_visual_theme_select(s)
            )
            theme_button.pack(fill="both", expand=True, padx=2, pady=2)
            
            # Color swatch
            color_swatch = ctk.CTkFrame(
                theme_button,
                fg_color=accent_color,
                corner_radius=6,
                width=40,
                height=40
            )
            color_swatch.place(relx=0.5, rely=0.35, anchor="center")
            
            # Theme name
            name_label = ctk.CTkLabel(
                theme_button,
                text=scheme_name,
                font=self.typography_manager.get_font('caption')
            )
            name_label.place(relx=0.5, rely=0.75, anchor="center")
            
            # Store reference
            self.theme_card_buttons[scheme_id] = (theme_card, accent_color)
        
        # Theme info label
        theme_info = ctk.CTkLabel(
            appearance_section,
            text="💡 Restart required for color scheme changes to fully apply",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0"
        )
        theme_info.pack(anchor="w", padx=20, pady=(5, 12))
        
        # Modern UI toggle
        modern_ui_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        modern_ui_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(modern_ui_frame, text="Modern UI:", width=150).pack(side="left")
        self.modern_ui_switch = ModernSwitch(
            modern_ui_frame,
            text="Enable modern glassmorphic design",
            command=self.on_modern_ui_change
        )
        if self.theme_manager.is_modern_ui_enabled():
            self.modern_ui_switch.select()
        self.modern_ui_switch.pack(side="left", padx=10)
        
        # High contrast mode toggle
        high_contrast_frame = ctk.CTkFrame(appearance_section, fg_color="transparent")
        high_contrast_frame.pack(fill="x", padx=20, pady=(12, 20))
        
        ctk.CTkLabel(high_contrast_frame, text="High Contrast:", width=150).pack(side="left")
        self.high_contrast_switch = ModernSwitch(
            high_contrast_frame,
            text="Reduce transparency for better readability",
            command=self.on_high_contrast_change
        )
        if self.theme_manager.is_high_contrast_mode():
            self.high_contrast_switch.select()
        self.high_contrast_switch.pack(side="left", padx=10)
        
        # System Settings
        system_section = ModernCard(settings_scroll, elevation='medium')
        system_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            system_section,
            text="System",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # Log viewer button
        log_viewer_frame = ctk.CTkFrame(system_section, fg_color="transparent")
        log_viewer_frame.pack(fill="x", padx=20, pady=12)
        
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
        log_level_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(log_level_frame, text="Log Level:", width=150).pack(side="left")
        self.log_level_combo = ModernComboBox(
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
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0"
        )
        log_info.pack(anchor="w", padx=20, pady=(5, 20))
        
        # AI Enhancement Settings
        ai_section = ModernCard(settings_scroll, elevation='medium')
        ai_section.pack(fill="x", pady=(0, 16))
        
        ctk.CTkLabel(
            ai_section,
            text="✨ AI Enhancement (Magic Wand)",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))
        
        # AI Provider selection
        provider_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        provider_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(provider_frame, text="AI Provider:", width=150).pack(side="left")
        self.ai_provider_combo = ModernComboBox(
            provider_frame,
            values=["openrouter", "openai", "anthropic", "google", "lmstudio"],
            width=200,
            command=self.on_ai_provider_change
        )
        self.ai_provider_combo.set(self.settings_manager.get_setting("ai_provider", "openrouter"))
        self.ai_provider_combo.pack(side="left", padx=10)
        
        # AI Model selection (dynamically populated based on provider)
        model_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        model_frame.pack(fill="x", padx=20, pady=12)
        
        ctk.CTkLabel(model_frame, text="Model:", width=150).pack(side="left")
        self.ai_model_combo = ModernComboBox(
            model_frame,
            values=["Loading..."],
            width=350,
            command=self.on_ai_model_change
        )
        self.ai_model_combo.pack(side="left", padx=10)
        
        # Populate model dropdown based on current provider
        self.update_ai_model_dropdown()
        
        # Info label
        ai_info = ctk.CTkLabel(
            ai_section,
            text="💡 Configure API keys below to enable AI-powered grammar and writing enhancement.",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            wraplength=600
        )
        ai_info.pack(anchor="w", padx=20, pady=(0, 12))
        
        # OpenRouter settings
        openrouter_label = ctk.CTkLabel(
            ai_section,
            text="OpenRouter (Multi-model cloud API)",
            font=self.typography_manager.get_font('body-medium')
        )
        openrouter_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        openrouter_key_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        openrouter_key_frame.pack(fill="x", padx=20, pady=8)
        
        ctk.CTkLabel(openrouter_key_frame, text="API Key:", width=150).pack(side="left")
        self.openrouter_key_entry = ctk.CTkEntry(
            openrouter_key_frame,
            width=300,
            placeholder_text="sk-or-...",
            show="*"
        )
        self.openrouter_key_entry.insert(0, self.settings_manager.get_setting("ai_openrouter_api_key", ""))
        self.openrouter_key_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(
            openrouter_key_frame,
            text="Save",
            width=80,
            command=lambda: self.save_ai_key("openrouter", self.openrouter_key_entry.get())
        ).pack(side="left", padx=5)
        
        # OpenAI settings
        openai_label = ctk.CTkLabel(
            ai_section,
            text="OpenAI (GPT-3.5, GPT-4)",
            font=self.typography_manager.get_font('body-medium')
        )
        openai_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        openai_key_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        openai_key_frame.pack(fill="x", padx=20, pady=8)
        
        ctk.CTkLabel(openai_key_frame, text="API Key:", width=150).pack(side="left")
        self.openai_key_entry = ctk.CTkEntry(
            openai_key_frame,
            width=300,
            placeholder_text="sk-...",
            show="*"
        )
        self.openai_key_entry.insert(0, self.settings_manager.get_setting("ai_openai_api_key", ""))
        self.openai_key_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(
            openai_key_frame,
            text="Save",
            width=80,
            command=lambda: self.save_ai_key("openai", self.openai_key_entry.get())
        ).pack(side="left", padx=5)
        
        # Anthropic settings
        anthropic_label = ctk.CTkLabel(
            ai_section,
            text="Anthropic (Claude)",
            font=self.typography_manager.get_font('body-medium')
        )
        anthropic_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        anthropic_key_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        anthropic_key_frame.pack(fill="x", padx=20, pady=8)
        
        ctk.CTkLabel(anthropic_key_frame, text="API Key:", width=150).pack(side="left")
        self.anthropic_key_entry = ctk.CTkEntry(
            anthropic_key_frame,
            width=300,
            placeholder_text="sk-ant-...",
            show="*"
        )
        self.anthropic_key_entry.insert(0, self.settings_manager.get_setting("ai_anthropic_api_key", ""))
        self.anthropic_key_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(
            anthropic_key_frame,
            text="Save",
            width=80,
            command=lambda: self.save_ai_key("anthropic", self.anthropic_key_entry.get())
        ).pack(side="left", padx=5)
        
        # Google Gemini settings
        google_label = ctk.CTkLabel(
            ai_section,
            text="Google Gemini",
            font=self.typography_manager.get_font('body-medium')
        )
        google_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        google_key_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        google_key_frame.pack(fill="x", padx=20, pady=8)
        
        ctk.CTkLabel(google_key_frame, text="API Key:", width=150).pack(side="left")
        self.google_key_entry = ctk.CTkEntry(
            google_key_frame,
            width=300,
            placeholder_text="AIza..."
        )
        self.google_key_entry.insert(0, self.settings_manager.get_setting("ai_google_api_key", ""))
        self.google_key_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(
            google_key_frame,
            text="Save",
            width=80,
            command=lambda: self.save_ai_key("google", self.google_key_entry.get())
        ).pack(side="left", padx=5)
        
        # LM Studio settings
        lmstudio_label = ctk.CTkLabel(
            ai_section,
            text="LM Studio (Local)",
            font=self.typography_manager.get_font('body-medium')
        )
        lmstudio_label.pack(anchor="w", padx=20, pady=(12, 8))
        
        lmstudio_endpoint_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        lmstudio_endpoint_frame.pack(fill="x", padx=20, pady=8)
        
        ctk.CTkLabel(lmstudio_endpoint_frame, text="Endpoint:", width=150).pack(side="left")
        self.lmstudio_endpoint_entry = ctk.CTkEntry(
            lmstudio_endpoint_frame,
            width=300,
            placeholder_text="http://localhost:1234/v1/chat/completions"
        )
        self.lmstudio_endpoint_entry.insert(0, self.settings_manager.get_setting("ai_lmstudio_endpoint", "http://localhost:1234/v1/chat/completions"))
        self.lmstudio_endpoint_entry.pack(side="left", padx=10)
        
        ctk.CTkButton(
            lmstudio_endpoint_frame,
            text="Save",
            width=80,
            command=lambda: self.save_lmstudio_endpoint(self.lmstudio_endpoint_entry.get())
        ).pack(side="left", padx=5)

        # Separator line
        separator = ctk.CTkFrame(ai_section, height=2, fg_color="#333333")
        separator.pack(fill="x", padx=20, pady=20)

        # TTS (Text-to-Speech) section
        ctk.CTkLabel(
            ai_section,
            text="🔊 Text-to-Speech (ElevenLabs)",
            font=self.typography_manager.get_font('heading')
        ).pack(anchor="w", padx=20, pady=(20, 16))

        # TTS Enable toggle
        tts_enable_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        tts_enable_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(tts_enable_frame, text="Enable TTS:", width=150).pack(side="left")
        self.tts_enable_switch = ctk.CTkSwitch(
            tts_enable_frame,
            text="",
            command=self.on_tts_toggle
        )
        if self.settings_manager.get_setting("enable_tts", False):
            self.tts_enable_switch.select()
        self.tts_enable_switch.pack(side="left", padx=10)

        # TTS hotkey
        tts_hotkey_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        tts_hotkey_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(tts_hotkey_frame, text="TTS Hotkey:", width=150).pack(side="left")
        self.tts_hotkey_entry = ctk.CTkEntry(
            tts_hotkey_frame,
            width=200,
            placeholder_text="ctrl+shift+t"
        )
        self.tts_hotkey_entry.insert(0, self.settings_manager.get_setting("tts_hotkey", "ctrl+shift+t"))
        self.tts_hotkey_entry.pack(side="left", padx=10)

        ctk.CTkButton(
            tts_hotkey_frame,
            text="Save",
            width=80,
            command=self.save_tts_hotkey
        ).pack(side="left", padx=5)

        # ElevenLabs API Key
        elevenlabs_label = ctk.CTkLabel(
            ai_section,
            text="ElevenLabs API Configuration",
            font=self.typography_manager.get_font('body-medium')
        )
        elevenlabs_label.pack(anchor="w", padx=20, pady=(12, 8))

        elevenlabs_key_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        elevenlabs_key_frame.pack(fill="x", padx=20, pady=8)

        ctk.CTkLabel(elevenlabs_key_frame, text="API Key:", width=150).pack(side="left")
        self.elevenlabs_key_entry = ctk.CTkEntry(
            elevenlabs_key_frame,
            width=300,
            placeholder_text="Enter your ElevenLabs API key",
            show="*"
        )
        self.elevenlabs_key_entry.insert(0, self.settings_manager.get_setting("elevenlabs_api_key", ""))
        self.elevenlabs_key_entry.pack(side="left", padx=10)

        ctk.CTkButton(
            elevenlabs_key_frame,
            text="Save",
            width=80,
            command=self.save_elevenlabs_key
        ).pack(side="left", padx=5)

        # Language selection
        language_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        language_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(language_frame, text="Language:", width=150).pack(side="left")
        self.tts_language_combo = ModernComboBox(
            language_frame,
            values=["English"],  # Will be populated when voices are loaded
            width=200,
            command=self.on_tts_language_change
        )
        current_language = self.settings_manager.get_setting("tts_language", "English")
        self.tts_language_combo.set(current_language)
        self.tts_language_combo.pack(side="left", padx=10)

        # Info label for language
        language_info = ctk.CTkLabel(
            language_frame,
            text="Filter voices by language",
            font=("Inter", 11),
            text_color="#888888"
        )
        language_info.pack(side="left", padx=10)

        # Voice selection
        voice_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        voice_frame.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(voice_frame, text="Voice:", width=150).pack(side="left")
        self.tts_voice_combo = ModernComboBox(
            voice_frame,
            values=["(Configure API key first)"],
            width=300,
            command=self.on_tts_voice_change
        )
        self.tts_voice_combo.pack(side="left", padx=10)

        ctk.CTkButton(
            voice_frame,
            text="🔄 Refresh Voices",
            width=130,
            command=self.refresh_tts_voices
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            voice_frame,
            text="▶ Test Voice",
            width=100,
            command=self.test_tts_voice
        ).pack(side="left", padx=5)

        # TTS Info
        tts_info = ctk.CTkLabel(
            ai_section,
            text="💡 Select text anywhere and press the hotkey to hear it spoken with natural AI voices.\nGet your ElevenLabs API key at: elevenlabs.io",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            wraplength=600,
            justify="left"
        )
        tts_info.pack(anchor="w", padx=20, pady=(8, 12))

        # Load voices if API key is configured
        if self.settings_manager.get_setting("elevenlabs_api_key", ""):
            self.refresh_tts_voices()

        # Privacy note
        privacy_note = ctk.CTkLabel(
            ai_section,
            text="🔒 Privacy: API keys are stored locally. Cloud providers process text on their servers.\nLM Studio runs entirely on your computer for maximum privacy.",
            font=self.typography_manager.get_font('caption'),
            text_color="#a0a0a0",
            wraplength=600,
            justify="left"
        )
        privacy_note.pack(anchor="w", padx=20, pady=(12, 20))
    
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
                text_color=("#0a0e1a", "#ffffff"),
                hover_color=("gray70", "#2a2f3a"),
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
                    btn.configure(fg_color=("gray75", "#12161f"))
                else:
                    btn.configure(fg_color="transparent")
    
    def open_help(self, event=None):
        """Open the help dialog window"""
        HelpDialog(self, self.help_manager)
        
    def show_panel(self, panel_name):
        """Show the selected panel and hide others"""
        if panel_name not in self._panel_builders:
            self.logger.warning(f"Unknown or disabled panel requested: {panel_name}")
            return

        # Hide all created panels
        for current_panel in self._panel_builders:
            panel = getattr(self, f"{current_panel}_panel", None)
            if panel is not None:
                panel.pack_forget()

        selected_panel = self._ensure_panel_created(panel_name)
        if selected_panel is None:
            self.logger.warning(f"Failed to create panel: {panel_name}")
            return

        # Set active navigation item with animation
        self.sidebar.set_active(panel_name)

        # Show selected panel
        if panel_name == "record":
            selected_panel.pack(fill="both", expand=True)
        elif panel_name == "orchestration":
            selected_panel.pack(fill="both", expand=True)
        elif panel_name == "history":
            selected_panel.pack(fill="both", expand=True)
            self.refresh_history()
        elif panel_name == "dictionary":
            selected_panel.pack(fill="both", expand=True)
            self.refresh_dictionary()
        elif panel_name == "edit":
            selected_panel.pack(fill="both", expand=True)
        elif panel_name == "settings":
            selected_panel.pack(fill="both", expand=True)
        elif panel_name == "help":
            selected_panel.pack(fill="both", expand=True)
    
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
        """Create a pulsing glow effect on the recording button with modern styling"""
        if not self.is_recording:
            # Reset to default color when not recording
            self.record_button.configure(fg_color=("#fbbf24", "#f59e0b"))
            return  # Stop pulsing when not recording

        # Use animation manager's pulse effect
        self.animation_manager.pulse_effect(
            self.record_button,
            duration=1000,
            color_start="#ef4444",
            color_end="#ff5555"
        )
        
        # Continue animation
        self.after(1000, lambda: self.pulse_recording_button(intensity + 1))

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
        self.magic_wand_button.configure(state="disabled")
        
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
            self.record_button.configure(text="🎤", fg_color=("#f59e0b", "#ea580c"), hover_color=("#ea580c", "#c2410c"))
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
            hf_token = self.settings_manager.get_setting("huggingface_token", "")

            result = self.transcription_engine.transcribe(
                audio_file,
                use_vad=use_vad,
                use_diarization=use_diarization,
                num_speakers=num_speakers,
                hf_token=hf_token if hf_token else None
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
                    # Regular display (text remains editable)
                    self.transcription_text.delete("1.0", "end")
                    self.transcription_text.insert("1.0", self.current_transcription)

                # Update word count
                self.update_word_count()

                # Enable buttons
                self.copy_button.configure(state="normal")
                self.export_button.configure(state="normal")
                self.clear_button.configure(state="normal")
                self.magic_wand_button.configure(state="normal")
                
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
        # Reset record button appearance to initial state
        self.record_button.configure(
            text="🎤",
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
        )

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
        """Copy transcription to clipboard (gets current text from textbox, including any edits)"""
        text = self.transcription_text.get("1.0", "end-1c").strip()
        if text and text != "Your transcription will appear here...":
            try:
                import pyperclip
                pyperclip.copy(text)
                self.show_action_feedback("✓ Copied to clipboard!", "#4ade80")
            except Exception as e:
                self.show_action_feedback(f"✗ Failed to copy: {str(e)}", "#ef4444")
        else:
            self.show_action_feedback("✗ No transcription to copy", "#ef4444")
    
    def enhance_with_ai(self):
        """Enhance transcription using AI (Magic Wand feature)"""
        # Get current text from textbox (including any user edits)
        text = self.transcription_text.get("1.0", "end-1c").strip()
        if not text or text == "Your transcription will appear here...":
            self.show_action_feedback("✗ No transcription to enhance", "#ef4444")
            return
        
        # Check if AI provider is configured
        provider = self.settings_manager.get_setting("ai_provider", "openrouter")
        api_key = self.ai_provider_manager.get_api_key(provider)
        
        if not api_key:
            provider_name = self.ai_provider_manager.PROVIDERS.get(provider, {}).get('name', provider)
            self.show_action_feedback(f"✗ No API key configured for {provider_name}", "#ef4444")
            self.show_error(
                f"AI Enhancement requires an API key.\n\n"
                f"Please configure your {provider_name} API key in Settings > AI Enhancement."
            )
            return
        
        # Store original text for undo
        self.original_transcription = text

        # Disable buttons during processing
        self.magic_wand_button.configure(state="disabled")
        self.copy_button.configure(state="disabled")
        self.export_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")

        # Show processing message
        self.show_action_feedback("✨ Enhancing with AI...", "#fbbf24")

        # Run AI enhancement in background thread
        threading.Thread(
            target=self._enhance_with_ai_thread,
            args=(text, provider),
            daemon=True
        ).start()
    
    def _enhance_with_ai_thread(self, text: str, provider: str):
        """Background thread for AI enhancement"""
        try:
            # Progress callback to update UI
            def progress_callback(message):
                self.after(0, lambda: self.show_action_feedback(f"✨ {message}", "#fbbf24"))

            # Call Prime-Chaos adapter for stability-aware enhancement
            result, stability = self.prime_chaos_adapter.enhance_text_with_stability(
                text,
                provider,
                progress_callback=progress_callback
            )

            # Add stability metadata to result
            result['stability_score'] = stability.value
            result['confidence_level'] = stability.confidence_level()
            result['drift'] = stability.drift

            # Update UI on main thread
            self.after(0, lambda: self._handle_ai_enhancement_result(result))
            
        except Exception as e:
            self.logger.error(f"AI enhancement error: {e}")
            self.after(0, lambda: self._handle_ai_enhancement_result({
                'success': False,
                'error': str(e)
            }))
    
    def _handle_ai_enhancement_result(self, result: dict):
        """Handle AI enhancement result on main thread"""
        # Re-enable buttons
        self.magic_wand_button.configure(state="normal")
        self.copy_button.configure(state="normal")
        self.export_button.configure(state="normal")
        self.clear_button.configure(state="normal")
        
        if result['success']:
            # Update transcription with enhanced text
            self.current_transcription = result['text']

            # Update UI (text remains editable)
            self.transcription_text.delete("1.0", "end")
            self.transcription_text.insert("1.0", self.current_transcription)
            
            # Update word count
            self.update_word_count()
            
            # Show success message
            tokens = result.get('tokens_used', 0)
            if tokens > 0:
                self.show_action_feedback(f"✓ Enhanced! ({tokens} tokens used)", "#4ade80")
            else:
                self.show_action_feedback("✓ Enhanced successfully!", "#4ade80")
            
            self.logger.info(f"AI enhancement completed successfully")
        else:
            # Show error
            error_msg = result.get('error', 'Unknown error')
            self.show_action_feedback(f"✗ Enhancement failed", "#ef4444")
            self.show_error(f"AI Enhancement Error:\n\n{error_msg}")
            self.logger.error(f"AI enhancement failed: {error_msg}")
    
    def export_transcription(self):
        """Export transcription to file (uses current text from textbox, including edits)"""
        # Get current text from textbox (including any user edits)
        text = self.transcription_text.get("1.0", "end-1c").strip()
        if not text or text == "Your transcription will appear here...":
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
                    "text": text,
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
                    f.write(text)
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
                content_para = doc.add_paragraph(text)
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
                paragraphs = text.split('\n')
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
                    f.write(text)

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
        self.magic_wand_button.configure(state="disabled")

        self.update_word_count()
        self.show_action_feedback("✓ Transcription cleared", "#fbbf24")

    def debounced_refresh_history(self):
        """Debounced wrapper for refresh_history to prevent excessive widget recreation"""
        if self._history_search_debounce_id:
            self.after_cancel(self._history_search_debounce_id)
        self._history_search_debounce_id = self.after(300, self.refresh_history)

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
        duration_filter = self.history_duration_filter.get() if hasattr(self, 'history_duration_filter') else "All Durations"
        sort_option = self.history_sort_option.get() if hasattr(self, 'history_sort_option') else "Newest First"
        
        # Get filtered entries
        if search_query or language_filter != "All Languages":
            entries = self.history_manager.search_entries(
                query=search_query,
                language=language_filter if language_filter != "All Languages" else None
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
            self.create_history_empty_state(total_entries == 0)
        else:
            # Limit to first 20 items for better performance (optimized from 50)
            # Virtual scrolling: only render what's likely visible (~2-3 screens worth)
            max_items = 20
            displayed_entries = entries[:max_items]

            for entry in displayed_entries:
                self.create_history_item(entry)

            # Show "load more" message if there are more items
            if len(entries) > max_items:
                load_more_label = ctk.CTkLabel(
                    self.history_scrollable,
                    text=f"Showing {max_items} of {len(entries)} items. Use search/filters to find specific entries.",
                    text_color=self.theme_manager.get_color('text_secondary'),
                    font=self.typography_manager.get_font('caption')
                )
                load_more_label.pack(pady=20)
    
    def create_history_empty_state(self, is_empty_history):
        """Create modern empty state for history panel"""
        from design_system.components import ModernCard
        
        # Create centered container
        empty_container = ctk.CTkFrame(self.history_scrollable, fg_color="transparent")
        empty_container.pack(fill="both", expand=True, pady=80)
        
        # Create card for empty state
        empty_card = ModernCard(
            empty_container,
            elevation="low",
            corner_radius=16
        )
        empty_card.pack(padx=40, pady=20)
        
        content_frame = ctk.CTkFrame(empty_card, fg_color="transparent")
        content_frame.pack(padx=40, pady=40)
        
        # Icon with vector graphics
        if is_empty_history:
            icon_name = "mic"
            title_text = "No transcription history yet"
            message_text = "Start recording to create your first transcription!\nYour recordings will appear here."
        else:
            icon_name = "search"
            title_text = "No results found"
            message_text = "Try adjusting your search or filters.\nClear filters to see all transcriptions."
        
        # Get icon from icon manager
        icon_image = self.icon_manager.get_icon(
            icon_name, 
            size=64, 
            color=self.theme_manager.get_color("text_secondary")
        )
        
        icon_label = ctk.CTkLabel(
            content_frame,
            text="",
            image=icon_image
        )
        icon_label.image = icon_image  # Keep reference
        icon_label.pack(pady=(0, 16))
        
        # Title
        title_label = ctk.CTkLabel(
            content_frame,
            text=title_text,
            font=self.theme_manager.typography.get_font("heading"),
            text_color=self.theme_manager.get_color("text_primary")
        )
        title_label.pack(pady=(0, 8))
        
        # Message
        message_label = ctk.CTkLabel(
            content_frame,
            text=message_text,
            font=self.theme_manager.typography.get_font("body"),
            text_color=self.theme_manager.get_color("text_secondary"),
            justify="center"
        )
        message_label.pack()
    
    def create_history_item(self, entry):
        """Create a history item widget with modern card styling"""
        from design_system.components import ModernCard, ModernButton
        
        # Create modern card for history item
        item_card = ModernCard(
            self.history_scrollable,
            elevation="low",
            corner_radius=12
        )
        item_card.pack(fill="x", pady=8, padx=5)
        
        # Add hover effect
        def on_enter(e):
            if hasattr(self, 'theme_manager') and hasattr(self.theme_manager, 'animation_manager'):
                self.theme_manager.animation_manager.scale_on_hover(item_card, scale_factor=1.02)
            # Subtle shadow increase
            current_border = item_card.cget("border_color")
            item_card.configure(border_color=self.theme_manager.get_color("primary"))
        
        def on_leave(e):
            # Reset border
            item_card.configure(border_color=self.theme_manager.get_color("surface_hover"))
        
        item_card.bind("<Enter>", on_enter)
        item_card.bind("<Leave>", on_leave)
        
        # Content frame inside card
        content_frame = ctk.CTkFrame(item_card, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=16, pady=12)
        
        # Date and time with modern typography
        date_label = ctk.CTkLabel(
            content_frame,
            text=entry['timestamp'],
            font=self.theme_manager.typography.get_font("caption"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        date_label.pack(anchor="w", pady=(0, 6))
        
        # Preview text with modern typography
        preview = entry['text'][:120] + "..." if len(entry['text']) > 120 else entry['text']
        text_label = ctk.CTkLabel(
            content_frame,
            text=preview,
            font=self.theme_manager.typography.get_font("body"),
            anchor="w",
            justify="left",
            text_color=self.theme_manager.get_color("text_primary")
        )
        text_label.pack(anchor="w", pady=(0, 8))
        
        # Bottom row: metadata and actions
        bottom_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        bottom_frame.pack(fill="x")
        
        # Left side: metadata badges
        metadata_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        metadata_frame.pack(side="left", fill="x", expand=True)
        
        # Duration badge with icon
        duration_badge = ctk.CTkFrame(
            metadata_frame,
            fg_color=self.theme_manager.get_color("surface_hover"),
            corner_radius=6
        )
        duration_badge.pack(side="left", padx=(0, 8))
        
        duration_inner = ctk.CTkFrame(duration_badge, fg_color="transparent")
        duration_inner.pack(padx=8, pady=4)
        
        # Clock icon
        clock_icon = self.icon_manager.get_icon(
            "clock", 
            size=14, 
            color=self.theme_manager.get_color("primary")
        )
        clock_icon_label = ctk.CTkLabel(
            duration_inner,
            text="",
            image=clock_icon
        )
        clock_icon_label.image = clock_icon
        clock_icon_label.pack(side="left", padx=(0, 4))
        
        duration_label = ctk.CTkLabel(
            duration_inner,
            text=entry['duration'],
            font=self.theme_manager.typography.get_font("caption"),
            text_color=self.theme_manager.get_color("primary")
        )
        duration_label.pack(side="left")
        
        # Language badge with icon
        language_badge = ctk.CTkFrame(
            metadata_frame,
            fg_color=self.theme_manager.get_color("surface_hover"),
            corner_radius=6
        )
        language_badge.pack(side="left")
        
        lang_inner = ctk.CTkFrame(language_badge, fg_color="transparent")
        lang_inner.pack(padx=8, pady=4)
        
        # Globe icon
        globe_icon = self.icon_manager.get_icon(
            "globe", 
            size=14, 
            color=self.theme_manager.get_color("text_secondary")
        )
        globe_icon_label = ctk.CTkLabel(
            lang_inner,
            text="",
            image=globe_icon
        )
        globe_icon_label.image = globe_icon
        globe_icon_label.pack(side="left", padx=(0, 4))
        
        lang_label = ctk.CTkLabel(
            lang_inner,
            text=entry.get('language', 'Unknown'),
            font=self.theme_manager.typography.get_font("caption"),
            text_color=self.theme_manager.get_color("text_secondary")
        )
        lang_label.pack(side="left")
        
        # Right side: action buttons
        actions_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        actions_frame.pack(side="right")
        
        # View button
        view_btn = ModernButton(
            actions_frame,
            text="View",
            variant="primary",
            width=70,
            height=32,
            command=lambda e=entry: self.view_history_item(e)
        )
        view_btn.pack(side="right", padx=(8, 0))
        
        # Delete button with vector icon
        try:
            delete_icon = self.icon_manager.get_icon('trash-2', size=20, color='#ffffff')
        except:
            delete_icon = None
        
        delete_btn = ModernButton(
            actions_frame,
            text="🗑️" if not delete_icon else "",
            variant="ghost",
            icon=delete_icon,
            width=32,
            height=32,
            command=lambda e=entry: self.delete_history_item(e)
        )
        delete_btn.pack(side="right")
    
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
        self.magic_wand_button.configure(state="normal")
    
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
    def show_settings_feedback(self, message, duration=2000):
        """Show a temporary feedback message for settings changes"""
        # Create feedback label if it doesn't exist
        if not hasattr(self, 'settings_feedback_label'):
            self.settings_feedback_label = ctk.CTkLabel(
                self.settings_panel,
                text="",
                font=self.typography_manager.get_font('body'),
                fg_color=self.theme_manager.get_color('accent'),
                corner_radius=8,
                height=40
            )
        
        # Update and show the label
        self.settings_feedback_label.configure(text=f"✓ {message}")
        self.settings_feedback_label.place(relx=0.5, rely=0.95, anchor="center")
        
        # Fade in animation
        self.animation_manager.fade_in(self.settings_feedback_label, duration=200)
        
        # Hide after duration
        self.after(duration, lambda: self.settings_feedback_label.place_forget())

    def export_history_log(self, export_format="md"):
        """Export persisted history as a lightweight text or markdown log."""
        entries = self.history_manager.get_entries()
        if not entries:
            self.show_settings_feedback("No history entries to export")
            return

        extension = ".md" if export_format == "md" else ".txt"
        file_type = "Markdown files" if export_format == "md" else "Text files"
        default_name = f"wisperflow-history-{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"

        filepath = filedialog.asksaveasfilename(
            title="Export History Log",
            defaultextension=extension,
            initialfile=default_name,
            filetypes=[(file_type, f"*{extension}"), ("All files", "*.*")]
        )
        if not filepath:
            return

        try:
            self.history_manager.export_history_log(filepath, export_format)
            self.show_settings_feedback(f"History log exported to {os.path.basename(filepath)}", duration=3000)
        except Exception as e:
            self.logger.error(f"Failed to export history log: {e}", exc_info=True)
            self.show_settings_feedback("Failed to export history log", duration=3000)

    def open_history_folder(self):
        """Open the folder containing persisted history data."""
        history_dir = os.path.abspath(os.path.dirname(self.history_manager.history_file))
        try:
            if sys.platform.startswith("win"):
                os.startfile(history_dir)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", history_dir])
            else:
                subprocess.Popen(["xdg-open", history_dir])
            self.show_settings_feedback("Opened history data folder")
        except Exception as e:
            self.logger.error(f"Failed to open history folder: {e}", exc_info=True)
            self.show_settings_feedback("Could not open history folder", duration=3000)
    
    def on_language_change(self, value):
        self.settings_manager.set_setting("language", value)
        self.show_settings_feedback(f"Language set to {value}")

    def on_context_mode_change(self, value):
        """Handle context mode change"""
        # Find the mode enum from the display name
        mode_enum = None
        for mode in TranscriptionMode:
            if self.mode_manager.get_mode_info(mode)['name'] == value:
                mode_enum = mode
                break

        if mode_enum:
            # Set the mode
            self.mode_manager.set_mode(mode_enum)
            # Save to settings
            self.settings_manager.set_setting("context_mode", mode_enum.value)
            # Update info label in settings
            mode_info = self.mode_manager.get_mode_info(mode_enum)
            if hasattr(self, 'mode_info_label'):
                mode_info_text = f"{mode_info['icon']} {mode_info['description']}"
                self.mode_info_label.configure(text=mode_info_text)
            # Update mode indicator badge in record panel
            if hasattr(self, 'mode_indicator_label'):
                self.mode_indicator_label.configure(
                    text=f"{mode_info['icon']} {mode_info['name']}",
                    text_color=mode_info['color']
                )
            # Show feedback
            self.show_settings_feedback(f"Context mode: {mode_info['name']}")
            self.logger.info(f"Context mode changed to: {mode_info['name']}")

    def on_model_change(self, value):
        self.settings_manager.set_setting("model", value)
        # Reload transcription engine with new model
        self.transcription_engine = TranscriptionEngine(
            self.settings_manager,
            self.dictionary_manager,
            self.mode_manager
        )
        self.show_settings_feedback(f"Model changed to {value}")

    def on_whisper_mode_change(self, value):
        """Handle Whisper mode change (local vs cloud)"""
        self.settings_manager.set_setting("whisper_mode", value)
        mode_desc = "Cloud API (faster)" if value == "cloud" else "Local processing"
        self.show_settings_feedback(f"Transcription mode: {mode_desc}")

        # Disable/enable model selection based on mode
        if value == "cloud":
            # Cloud API only has one model (whisper-1 = large-v2)
            self.model_combo.configure(state="disabled")
            api_key = self.settings_manager.get_setting("ai_openai_api_key", "")
            if not api_key or api_key.strip() == "":
                self.show_settings_feedback("⚠ OpenAI API key required for cloud mode. Configure in AI Settings.")
        else:
            # Local mode allows model selection
            self.model_combo.configure(state="normal")

    def on_autosave_change(self):
        value = self.autosave_switch.get() == 1
        self.settings_manager.set_setting("autosave", value)
        status = "enabled" if value else "disabled"
        self.show_settings_feedback(f"Auto-save {status}")
    
    def on_streaming_change(self):
        """Handle streaming transcription toggle"""
        self.streaming_enabled = self.streaming_switch.get() == 1
        status = "enabled" if self.streaming_enabled else "disabled"
        print(f"Real-time transcription {status}")
        self.show_settings_feedback(f"Real-time transcription {status}")
    
    def on_device_change(self, value):
        self.settings_manager.set_setting("audio_device", value)
        self.update_device_indicator()
        self.show_settings_feedback(f"Audio device changed")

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
        self.show_settings_feedback(f"Voice Activity Detection {status}")
    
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
        self.show_settings_feedback(f"Speaker diarization {status}")
    
    def on_theme_change(self, value):
        """Handle theme mode change (Dark/Light/System)"""
        theme_name = value.lower()
        self.theme_manager.apply_theme(theme_name)
        print(f"Theme changed to: {value}")
    
    def on_color_scheme_change(self, value):
        """Handle color scheme change"""
        # Map display names to scheme keys
        scheme_map = {
            "Orange Sunset": "orange",
            "Forest Green": "green"
        }
    
    def on_ai_provider_change(self, value):
        """Handle AI provider selection change"""
        self.settings_manager.set_setting("ai_provider", value)
        provider_name = self.ai_provider_manager.PROVIDERS.get(value, {}).get('name', value)
        self.show_settings_feedback(f"AI provider set to {provider_name}")
        
        # Update model dropdown with models for this provider
        self.update_ai_model_dropdown()
    
    def update_ai_model_dropdown(self):
        """Update the model dropdown based on selected provider"""
        provider = self.settings_manager.get_setting("ai_provider", "openrouter")
        provider_config = self.ai_provider_manager.PROVIDERS.get(provider, {})
        models = provider_config.get('models', [])
        
        if models:
            self.ai_model_combo.configure(values=models)
            
            # Set current model or default
            current_model = self.settings_manager.get_setting(f"ai_{provider}_model")
            if current_model and current_model in models:
                self.ai_model_combo.set(current_model)
            else:
                default_model = provider_config.get('default_model', models[0])
                self.ai_model_combo.set(default_model)
        else:
            self.ai_model_combo.configure(values=["No models available"])
            self.ai_model_combo.set("No models available")
    
    def on_ai_model_change(self, value):
        """Handle AI model selection change"""
        provider = self.settings_manager.get_setting("ai_provider", "openrouter")
        model_key = f"ai_{provider}_model"
        self.settings_manager.set_setting(model_key, value)
        self.show_settings_feedback(f"Model set to {value}")
    
    def save_ai_key(self, provider: str, api_key: str):
        """Save AI provider API key"""
        key_name = f"ai_{provider}_api_key"
        self.settings_manager.set_setting(key_name, api_key)
        provider_name = self.ai_provider_manager.PROVIDERS.get(provider, {}).get('name', provider)
        self.show_settings_feedback(f"✓ {provider_name} API key saved")
        self.logger.info(f"API key saved for {provider}")

    def save_hf_token(self, token: str):
        """Save HuggingFace token for speaker diarization"""
        self.settings_manager.set_setting("huggingface_token", token)
        self.show_settings_feedback("✓ HuggingFace token saved")
        self.logger.info("HuggingFace token saved for speaker diarization")
    
    def save_lmstudio_endpoint(self, endpoint: str):
        """Save LM Studio endpoint"""
        self.settings_manager.set_setting("ai_lmstudio_endpoint", endpoint)
        self.show_settings_feedback("✓ LM Studio endpoint saved")

    def on_tts_toggle(self):
        """Handle TTS enable/disable toggle"""
        enabled = self.tts_enable_switch.get() == 1
        self.settings_manager.set_setting("enable_tts", enabled)
        self.tts_manager.is_enabled = enabled

        # Restart hotkey listener to apply changes
        if hasattr(self, 'hotkey_manager'):
            self.hotkey_manager.stop_listening()
            self.hotkey_manager.start_listening()

        status = "enabled" if enabled else "disabled"
        self.show_settings_feedback(f"✓ Text-to-Speech {status}")
        self.logger.info(f"TTS {status}")

    def save_tts_hotkey(self):
        """Save TTS hotkey"""
        hotkey = self.tts_hotkey_entry.get().strip()
        if hotkey:
            self.settings_manager.set_setting("tts_hotkey", hotkey)

            # Restart hotkey listener to apply changes
            if hasattr(self, 'hotkey_manager'):
                self.hotkey_manager.stop_listening()
                self.hotkey_manager.start_listening()

            self.show_settings_feedback(f"✓ TTS hotkey set to: {hotkey}")
            self.logger.info(f"TTS hotkey changed to: {hotkey}")
        else:
            self.show_settings_feedback("❌ Please enter a valid hotkey")

    def save_elevenlabs_key(self):
        """Save ElevenLabs API key"""
        api_key = self.elevenlabs_key_entry.get().strip()
        if api_key:
            self.settings_manager.set_setting("elevenlabs_api_key", api_key)
            self.tts_manager.api_key = api_key
            self.show_settings_feedback("✓ ElevenLabs API key saved")
            self.logger.info("ElevenLabs API key saved")

            # Refresh voices list
            self.refresh_tts_voices()
        else:
            self.show_settings_feedback("❌ Please enter an API key")

    def refresh_tts_voices(self):
        """Refresh the list of available TTS voices and languages"""
        try:
            # Get all voices from API
            voices = self.tts_manager.get_available_voices()

            if voices:
                # Update language dropdown
                languages = self.tts_manager.get_supported_languages()
                if languages:
                    # Add "All Languages" option
                    language_options = ["All Languages"] + languages
                    self.tts_language_combo.configure(values=language_options)

                # Get current language filter
                current_language = self.settings_manager.get_setting("tts_language", "English")

                # Filter voices by language (unless "All Languages" is selected)
                if current_language == "All Languages":
                    filtered_voices = voices
                else:
                    filtered_voices = self.tts_manager.get_voices_by_language(current_language)

                # Create voice display names with language indicator
                voice_names = [f"{v['name']} [{v.get('language', 'Unknown')}]" for v in filtered_voices]
                self.tts_voice_combo.configure(values=voice_names)

                # Store voice mapping for later use
                self.tts_voice_map = {f"{v['name']} [{v.get('language', 'Unknown')}]": v['voice_id'] for v in filtered_voices}

                # Select current voice if set
                current_voice_id = self.settings_manager.get_setting("elevenlabs_voice_id", "")
                if current_voice_id:
                    for name, vid in self.tts_voice_map.items():
                        if vid == current_voice_id:
                            self.tts_voice_combo.set(name)
                            break
                elif voice_names:
                    self.tts_voice_combo.set(voice_names[0])
                    # Auto-select first voice
                    self.settings_manager.set_setting("elevenlabs_voice_id", voices[0]['voice_id'])
                    self.tts_manager.voice_id = voices[0]['voice_id']

                self.show_settings_feedback(f"✓ Loaded {len(voices)} voices")
                self.logger.info(f"Loaded {len(voices)} TTS voices")
            else:
                self.tts_voice_combo.configure(values=["(No voices available)"])
                self.show_settings_feedback("❌ Could not load voices. Check your API key.")

        except Exception as e:
            self.logger.error(f"Error refreshing TTS voices: {e}")
            self.show_settings_feedback(f"❌ Error loading voices: {str(e)}")

    def on_tts_voice_change(self, value):
        """Handle TTS voice selection change"""
        if hasattr(self, 'tts_voice_map') and value in self.tts_voice_map:
            voice_id = self.tts_voice_map[value]
            self.settings_manager.set_setting("elevenlabs_voice_id", voice_id)
            self.tts_manager.voice_id = voice_id
            # Extract just the voice name (before the language bracket)
            voice_name = value.split(' [')[0]
            self.show_settings_feedback(f"✓ Voice changed to: {voice_name}")
            self.logger.info(f"TTS voice changed to: {voice_id}")

    def on_tts_language_change(self, value):
        """Handle TTS language selection change"""
        self.settings_manager.set_setting("tts_language", value)
        self.logger.info(f"TTS language filter changed to: {value}")

        # Refresh voice list with new language filter
        try:
            voices = self.tts_manager.get_available_voices()

            if voices:
                # Filter voices by language
                if value == "All Languages":
                    filtered_voices = voices
                else:
                    filtered_voices = self.tts_manager.get_voices_by_language(value)

                if filtered_voices:
                    # Create voice display names with language indicator
                    voice_names = [f"{v['name']} [{v.get('language', 'Unknown')}]" for v in filtered_voices]
                    self.tts_voice_combo.configure(values=voice_names)

                    # Store voice mapping
                    self.tts_voice_map = {f"{v['name']} [{v.get('language', 'Unknown')}]": v['voice_id'] for v in filtered_voices}

                    # Try to maintain current voice selection if it's in the filtered list
                    current_voice_id = self.settings_manager.get_setting("elevenlabs_voice_id", "")
                    voice_found = False
                    if current_voice_id:
                        for display_name, vid in self.tts_voice_map.items():
                            if vid == current_voice_id:
                                self.tts_voice_combo.set(display_name)
                                voice_found = True
                                break

                    if not voice_found and voice_names:
                        self.tts_voice_combo.set(voice_names[0])

                    self.show_settings_feedback(f"✓ Filtered to {len(filtered_voices)} {value} voice(s)")
                else:
                    self.tts_voice_combo.configure(values=[f"(No {value} voices available)"])
                    self.show_settings_feedback(f"⚠ No voices found for {value}")
        except Exception as e:
            self.logger.error(f"Error filtering voices by language: {e}")
            self.show_settings_feedback(f"❌ Error filtering voices: {str(e)}")

    def test_tts_voice(self):
        """Test the currently selected TTS voice"""
        if not self.tts_manager.is_configured():
            self.show_settings_feedback("❌ Please configure TTS first (API key and voice)")
            return

        test_text = "Hello! This is a test of the text to speech voice. How do I sound?"

        def callback(success, message):
            if success:
                self.show_settings_feedback("▶ Playing test audio...")
            else:
                self.show_settings_feedback(f"❌ Test failed: {message}")

        self.tts_manager.speak_selected_text(callback)
        # Temporarily override the capture method to use test text
        original_capture = self.tts_manager.capture_selected_text
        self.tts_manager.capture_selected_text = lambda: test_text

        # Run the TTS
        threading.Thread(target=lambda: [
            self.tts_manager.speak_selected_text(callback),
            setattr(self.tts_manager, 'capture_selected_text', original_capture)
        ], daemon=True).start()
    
    def on_visual_theme_select(self, scheme_id):
        """Handle visual theme card selection"""
        # Update border colors for all theme cards
        for sid, (card, accent_color) in self.theme_card_buttons.items():
            if sid == scheme_id:
                # Highlight selected theme
                card.configure(border_color=accent_color, border_width=2)
                # Animate selection
                self.animation_manager.scale_on_hover(card, scale_factor=1.02)
            else:
                # Remove highlight from others
                card.configure(border_width=0)
        
        # Apply the theme
        self.theme_manager.apply_color_scheme(scheme_id)
        self.settings_manager.set_setting("color_scheme", scheme_id)
        
        print(f"Color scheme changed to: {scheme_id}")
        print("Note: Restart the application for color scheme changes to fully apply")
    
    def on_modern_ui_change(self):
        """Handle modern UI toggle"""
        enabled = self.modern_ui_switch.get() == 1
        self.theme_manager.set_modern_ui_enabled(enabled)
        
        status = "enabled" if enabled else "disabled"
        print(f"Modern UI {status}")
        print("Note: Restart the application for changes to fully apply")
        self.show_settings_feedback(f"Modern UI {status} - Restart required")
    
    def on_high_contrast_change(self):
        """Handle high contrast mode toggle"""
        enabled = self.high_contrast_switch.get() == 1
        self.theme_manager.set_high_contrast_mode(enabled)
        
        status = "enabled" if enabled else "disabled"
        print(f"High contrast mode {status}")
        print("Note: Restart the application for changes to fully apply")
        self.show_settings_feedback(f"High contrast mode {status} - Restart required")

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

    def on_quick_insert_toggle(self):
        """Handle quick insert enable/disable toggle"""
        enabled = self.quick_insert_switch.get() == 1
        self.settings_manager.set_setting("enable_quick_insert", enabled)

        # Reload hotkey manager to register/unregister quick insert hotkey
        self.hotkey_manager.reload_hotkeys()

        status = "enabled" if enabled else "disabled"
        self.logger.info(f"Quick insert {status}")
        print(f"Quick insert (Ctrl+Shift+Space) {status}")

    def on_quick_insert_mode_change(self, value):
        """Handle quick insert mode change (Toggle/Hold)"""
        mode = "toggle" if "Toggle" in value else "hold"
        self.settings_manager.set_setting("quick_insert_mode", mode)

        # Reload hotkey manager to apply new mode
        self.hotkey_manager.reload_hotkeys()

        self.logger.info(f"Quick insert mode changed to: {mode}")
        print(f"Quick insert mode changed to: {mode.capitalize()}")

    def on_insert_method_change(self, value):
        """Handle text insertion method change"""
        method = "type" if "Type" in value else "paste"
        self.settings_manager.set_setting("quick_insert_method", method)

        self.logger.info(f"Text insertion method changed to: {method}")
        print(f"Text insertion method: {method.capitalize()}")

    def on_show_overlay_change(self):
        """Handle recording overlay show/hide toggle"""
        enabled = self.show_overlay_switch.get() == 1
        self.settings_manager.set_setting("show_recording_overlay", enabled)

        status = "enabled" if enabled else "disabled"
        self.logger.info(f"Recording overlay {status}")
        print(f"Recording overlay {status}")

    def on_overlay_position_change(self, value):
        """Handle overlay position change"""
        position = value.lower()
        self.settings_manager.set_setting("overlay_position", position)

        # Recreate overlay if it exists to apply new position
        if hasattr(self, 'quick_insert_overlay'):
            self.quick_insert_overlay.destroy()
            self.quick_insert_overlay = QuickInsertOverlay(self, self.settings_manager)
            self.quick_insert_manager.overlay = self.quick_insert_overlay

        self.logger.info(f"Overlay position changed to: {position}")
        print(f"Overlay position: {position.capitalize()}")

    def on_quick_shortcut_change(self, value):
        """Handle quick insert shortcut key change"""
        shortcut = None if "None" in value else value
        self.settings_manager.set_setting("quick_insert_shortcut", shortcut)
        # Reload hotkeys to pick up new shortcut
        self.hotkey_manager.reload_hotkeys()
        self.logger.info(f"Quick insert shortcut changed to: {shortcut or 'disabled'}")
        self.show_settings_feedback(f"Quick shortcut: {shortcut or 'disabled'}")

    def update_local_hotkey_bindings(self):
        """Update local hotkey bindings based on recording mode"""
        recording_mode = self.settings_manager.get_setting("recording_mode", "toggle")

        # Bind globally within the app so the shortcut still works when a child
        # textbox or input control has focus.
        self.unbind_all("<Control-space>")
        self.unbind_all("<KeyRelease-space>")

        if recording_mode == "hold":
            # Hold mode: bind press and release
            self.bind_all("<Control-space>", self.on_keyboard_press)
            self.bind_all("<KeyRelease-space>", self.on_keyboard_release)
            self.logger.info("Local hotkey set to hold mode")
        else:
            # Toggle mode: bind only press for toggle
            self.bind_all("<Control-space>", self.on_keyboard_toggle)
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
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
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
            fg_color=("#f8f9fa", "#0a0e1a"),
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
            
            # Define speaker colors (minimal palette - no blue)
            speaker_color_palette = [
                "#f59e0b",  # Orange
                "#10b981",  # Green
                "#fbbf24",  # Amber/Yellow
                "#ef4444",  # Red
                "#ec4899",  # Pink
                "#a855f7",  # Purple (alternative)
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

    def debounced_refresh_dictionary(self):
        """Debounced wrapper for refresh_dictionary to prevent excessive widget recreation"""
        if self._dict_search_debounce_id:
            self.after_cancel(self._dict_search_debounce_id)
        self._dict_search_debounce_id = self.after(300, self.refresh_dictionary)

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
            # Modern empty state with icon and helpful text
            empty_frame = ctk.CTkFrame(self.dict_scroll_frame, fg_color="transparent")
            empty_frame.pack(pady=60, padx=40)
            
            # Icon
            book_icon = self.icon_manager.get_icon("book-open", size=48, color="#f59e0b")
            icon_label = ctk.CTkLabel(
                empty_frame,
                image=book_icon,
                text=""
            )
            icon_label.pack(pady=(0, 16))
            
            # Main message
            empty_title = ctk.CTkLabel(
                empty_frame,
                text="No Dictionary Entries",
                font=self.typography_manager.get_font("heading"),
                text_color=("#ffffff", "#e0e0e0")
            )
            empty_title.pack(pady=(0, 8))
            
            # Subtitle
            empty_subtitle = ctk.CTkLabel(
                empty_frame,
                text="Add custom words and technical terms to improve\ntranscription accuracy for specialized vocabulary.",
                font=self.typography_manager.get_font("body"),
                text_color=("#e0e0e0", "#a0a0a0"),
                justify="center"
            )
            empty_subtitle.pack(pady=(0, 20))
            
            # Helpful tip
            tip_frame = ctk.CTkFrame(
                empty_frame,
                fg_color=("#2a2a3e40", "#1a1a2e40"),
                corner_radius=8
            )
            tip_frame.pack(fill="x", pady=(0, 0))
            
            tip_icon = self.icon_manager.get_icon("lightbulb", size=16, color="#fbbf24")
            tip_icon_label = ctk.CTkLabel(
                tip_frame,
                image=tip_icon,
                text=""
            )
            tip_icon_label.pack(side="left", padx=(12, 8), pady=12)
            
            tip_text = ctk.CTkLabel(
                tip_frame,
                text="Tip: Use the form above to add words like names, brands, or technical terms",
                font=self.typography_manager.get_font("caption"),
                text_color=("#fbbf24", "#fbbf24"),
                anchor="w"
            )
            tip_text.pack(side="left", padx=(0, 12), pady=12, fill="x", expand=True)
        else:
            # Limit to first 30 items for better performance (virtual scrolling optimization)
            # Only render what's likely visible (~2-3 screens worth)
            max_items = 30
            displayed_entries = entries[:max_items]

            for entry in displayed_entries:
                self.create_dictionary_item(entry)

            # Show "showing X of Y" message if there are more items
            if len(entries) > max_items:
                load_more_label = ctk.CTkLabel(
                    self.dict_scroll_frame,
                    text=f"Showing {max_items} of {len(entries)} entries. Use search to find specific words.",
                    text_color=self.theme_manager.get_color('text_secondary'),
                    font=self.typography_manager.get_font('caption')
                )
                load_more_label.pack(pady=20)
    
    def create_dictionary_item(self, entry):
        """Create a dictionary entry item widget"""
        from design_system.components import ModernCard, ModernButton
        
        # Use ModernCard for glassmorphic styling
        item_frame = ModernCard(self.dict_scroll_frame, elevation="low")
        item_frame.pack(fill="x", pady=8, padx=5)
        
        # Left side - entry info
        info_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=12)
        
        # Word and replacement with modern typography
        word_text = entry["word"]
        if entry.get("replacement") and entry["replacement"] != entry["word"]:
            word_text += f" → {entry['replacement']}"
        
        word_label = ctk.CTkLabel(
            info_frame,
            text=word_text,
            font=self.typography_manager.get_font("subheading"),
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
                font=self.typography_manager.get_font("caption"),
                text_color=("#e0e0e0", "#a0a0a0"),
                anchor="w"
            )
            details_label.pack(anchor="w", pady=(4, 0))
        
        # Created date
        if entry.get("created"):
            date_label = ctk.CTkLabel(
                info_frame,
                text=f"Added: {entry['created']}",
                font=self.typography_manager.get_font("caption"),
                text_color=("#b0b0b0", "#808080"),
                anchor="w"
            )
            date_label.pack(anchor="w", pady=(2, 0))
        
        # Right side - action buttons
        button_frame = ctk.CTkFrame(item_frame, fg_color="transparent")
        button_frame.pack(side="right", padx=10)
        
        # Edit button with icon
        edit_icon = self.icon_manager.get_icon("edit-3", size=14, color="#f59e0b")
        edit_btn = ModernButton(
            button_frame,
            text="Edit",
            command=lambda e=entry: self.edit_dictionary_entry(e),
            variant="secondary",
            icon=edit_icon,
            width=80,
            height=32
        )
        edit_btn.pack(side="left", padx=5)
        
        # Delete button with icon
        delete_icon = self.icon_manager.get_icon("trash-2", size=14, color="#ffffff")
        delete_btn = ModernButton(
            button_frame,
            text="",
            command=lambda e=entry: self.delete_dictionary_entry(e),
            variant="danger",
            icon=delete_icon,
            width=40,
            height=32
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
            fg_color=("#fbbf24", "#f59e0b"),
            hover_color=("#f59e0b", "#ea580c")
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
            border_color=("#f59e0b", "#ea580c")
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

    # ============================================================
    # ORCHESTRATION HANDLER METHODS
    # ============================================================

    def send_orchestration_request(self):
        """Handle text-based orchestration request with optional images"""
        user_input = self.orch_input.get("1.0", "end").strip()

        if not user_input:
            return

        # Check if orchestration engine is available
        if not self.orchestration_engine:
            self._append_to_orch_response(
                "⚠️ Orchestration engine not available. Please ensure all AI dependencies are installed.\n",
                "error"
            )
            return

        # Clear input
        self.orch_input.delete("1.0", "end")

        # Add user message to display
        image_indicator = f" 📷×{len(self.pending_images)}" if self.pending_images else ""
        self._append_to_orch_response(f"\n🧑 You{image_indicator}: {user_input}\n", "user")

        # Show current context if available (Jarvis feature!)
        if self.context_engine and self.context_engine.get_context_for_ai():
            context_info = self.context_engine.get_context_for_ai()
            self._append_to_orch_response(f"[🔍 Context: {context_info}]\n", "context")

        # Capture images before clearing
        images_to_send = self.pending_images.copy()

        # Clear pending images and hide preview
        self.pending_images.clear()
        self.image_preview_frame.pack_forget()
        for widget in self.image_preview_container.winfo_children():
            widget.destroy()

        # Disable send button during processing
        self.orch_send_btn.configure(state="disabled", text="Thinking...")

        # Process in background
        def process():
            try:
                # Inject smart context if enabled and available
                enriched_input = user_input
                if self.smart_context and self.settings_manager.get_setting('smart_context_auto_inject', True):
                    try:
                        enriched_input = self.smart_context.get_context_for_query(
                            user_query=user_input,
                            force_capture=False  # Use cached if available
                        )
                        self.logger.info("Smart context injected into query")
                    except Exception as e:
                        self.logger.warning(f"Failed to inject smart context: {e}")
                        # Continue with original input if context injection fails

                response = self.orchestration_engine.process(
                    user_input=enriched_input,
                    images=images_to_send if images_to_send else None,
                    progress_callback=lambda msg: self.after(0,
                        lambda m=msg: self._append_to_orch_response(f"[{m}]\n", "system"))
                )

                # Update UI on main thread
                self.after(0, lambda r=response: self._handle_orch_response(r))
            except Exception as e:
                self.logger.error(f"Orchestration error: {e}", exc_info=True)
                self.after(0, lambda e=e: self._handle_orch_error(str(e)))

        threading.Thread(target=process, daemon=True).start()

    def _handle_orch_response(self, response):
        """Handle orchestration response"""
        # Re-enable send button
        self.orch_send_btn.configure(state="normal", text="Send")

        if response['success']:
            # Display response
            self._append_to_orch_response(f"🤖 Assistant: {response['text']}\n", "assistant")

            # Speak if requested
            if response.get('should_speak') and self.tts_manager:
                try:
                    self.tts_manager.speak(response['text'])
                except Exception as e:
                    self.logger.error(f"TTS error: {e}")

            # Show enhanced Jarvis metadata
            metadata = response.get('metadata', {})
            meta_parts = []

            # Model and complexity
            model = metadata.get('model', 'unknown')
            complexity = metadata.get('complexity', '?')
            meta_parts.append(f"Model: {model}")
            meta_parts.append(f"Complexity: {complexity}/10")

            # Show if this was a follow-up conversation
            if metadata.get('is_followup'):
                meta_parts.append("📝 Follow-up")

            # Show if context was injected
            if self.context_engine and self.context_engine.get_context_for_ai():
                context_text = self.context_engine.get_context_for_ai()
                meta_parts.append(f"Context: {context_text[:50]}...")

            # Show if reasoning layer was used
            if metadata.get('has_reasoning'):
                meta_parts.append("🧠 Advanced Reasoning")

            # Show if saved to MongoDB
            if self.mongo_memory and self.mongo_memory.available:
                meta_parts.append("💾 Saved")

            model_info = f"[{' | '.join(meta_parts)}]\n"
            self._append_to_orch_response(model_info, "meta")
        else:
            self._append_to_orch_response(f"❌ Error: {response['text']}\n", "error")

    def _handle_orch_error(self, error_msg):
        """Handle orchestration error"""
        self.orch_send_btn.configure(state="normal", text="Send")
        self._append_to_orch_response(f"❌ Error: {error_msg}\n", "error")

    def _append_to_orch_response(self, text, role="assistant"):
        """Append text to orchestration response display"""
        self.orch_response.configure(state="normal")
        self.orch_response.insert("end", text)
        self.orch_response.configure(state="disabled")
        self.orch_response.see("end")

    def clear_orchestration_conversation(self):
        """Clear orchestration conversation"""
        if self.orchestration_engine:
            self.orchestration_engine.clear_conversation()
        self.orch_response.configure(state="normal")
        self.orch_response.delete("1.0", "end")
        self.orch_response.configure(state="disabled")

        clear_msg = "✨ Conversation cleared. Starting fresh!\n\n"

        # Note: MongoDB still has history if user wants to browse it later
        if self.mongo_memory and self.mongo_memory.available:
            clear_msg += "💾 Note: Previous conversations are still saved in MongoDB\n\n"

        clear_msg += (
            "I can help you with:\n"
            "• Answering questions (with context awareness)\n"
            "• Writing and debugging code\n"
            "• Explaining complex topics\n"
            "• Creating content\n"
            "• Multi-turn conversations\n"
            "• And much more!\n\n"
        )

        self._append_to_orch_response(clear_msg, "system")

    # ============================================================
    # IMAGE UPLOAD AND VISION METHODS
    # ============================================================

    def upload_image_for_ai(self):
        """Handle image upload for vision AI"""
        file_types = [
            ("Image files", "*.jpg *.jpeg *.png *.webp *.gif *.bmp"),
            ("All files", "*.*")
        ]

        file_path = filedialog.askopenfilename(
            title="Upload Image",
            filetypes=file_types
        )

        if not file_path:
            return

        # Validate file format
        if not self.image_handler.validate_format(file_path):
            self.logger.error(f"Unsupported image format: {file_path}")
            self._append_to_orch_response("❌ Unsupported image format. Please use JPG, PNG, WebP, GIF, or BMP.\n", "error")
            return

        # Upload and encode image
        result = self.image_handler.upload_image(file_path)

        if result['success']:
            # Add to pending images
            self.pending_images.append(result['data'])
            self.logger.info(f"Image uploaded: {result['file_name']}")

            # Show image preview
            self._add_image_preview(result)
        else:
            self.logger.error(f"Image upload failed: {result['error']}")
            self._append_to_orch_response(f"❌ {result['error']}\n", "error")

    def _add_image_preview(self, image_data):
        """Add image thumbnail to preview area"""
        # Show preview frame if hidden
        if not self.image_preview_frame.winfo_ismapped():
            self.image_preview_frame.pack(fill="x", padx=20, pady=(0, 10), before=self.orch_input.master.master)

        # Create thumbnail container
        thumb_frame = ctk.CTkFrame(
            self.image_preview_container,
            fg_color=self.theme_manager.get_color('surface_hover'),
            corner_radius=8,
            width=80,
            height=80
        )
        thumb_frame.pack(side="left", padx=5)
        thumb_frame.pack_propagate(False)

        # Image info label
        img_name = image_data.get('file_name', 'image')
        img_size = image_data.get('size', (0, 0))
        info_label = ctk.CTkLabel(
            thumb_frame,
            text=f"📷\n{img_name[:10]}\n{img_size[0]}×{img_size[1]}",
            font=self.typography_manager.get_font('caption'),
            text_color=self.theme_manager.get_color('text_secondary')
        )
        info_label.pack(expand=True)

        # Remove button
        remove_btn = ctk.CTkButton(
            thumb_frame,
            text="×",
            command=lambda idx=len(self.pending_images)-1: self._remove_image_preview(idx),
            width=20,
            height=20,
            fg_color="red",
            hover_color="darkred"
        )
        remove_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-2, y=2)

    def _remove_image_preview(self, index):
        """Remove image from pending list"""
        if 0 <= index < len(self.pending_images):
            self.pending_images.pop(index)

            # Rebuild preview
            for widget in self.image_preview_container.winfo_children():
                widget.destroy()

            # Hide preview if no images left
            if not self.pending_images:
                self.image_preview_frame.pack_forget()
            else:
                # Re-add remaining images
                # Note: In production, you'd want to store image_data separately
                # For now, we'll just show a simple counter
                for i, img_data in enumerate(self.pending_images):
                    thumb_frame = ctk.CTkFrame(
                        self.image_preview_container,
                        fg_color=self.theme_manager.get_color('surface_hover'),
                        corner_radius=8,
                        width=80,
                        height=80
                    )
                    thumb_frame.pack(side="left", padx=5)
                    thumb_frame.pack_propagate(False)

                    info_label = ctk.CTkLabel(
                        thumb_frame,
                        text=f"📷\nImage {i+1}",
                        font=self.typography_manager.get_font('caption'),
                        text_color=self.theme_manager.get_color('text_secondary')
                    )
                    info_label.pack(expand=True)

                    remove_btn = ctk.CTkButton(
                        thumb_frame,
                        text="×",
                        command=lambda idx=i: self._remove_image_preview(idx),
                        width=20,
                        height=20,
                        fg_color="red",
                        hover_color="darkred"
                    )
                    remove_btn.place(relx=1.0, rely=0.0, anchor="ne", x=-2, y=2)

    # ============================================================
    # VOICE MODE METHODS
    # ============================================================

    def toggle_voice_mode(self):
        """Toggle voice mode on/off"""
        if not self.voice_manager or not self.voice_overlay:
            self.logger.info("Voice mode is disabled in slim app mode")
            return
        if self.voice_manager.is_active:
            self._close_voice_mode()
        else:
            self._open_voice_mode()

    def _open_voice_mode(self):
        """Open voice mode overlay"""
        if not self.voice_manager or not self.voice_overlay:
            return
        self.logger.info("Opening voice mode")

        # Activate voice manager
        self.voice_manager.activate()

        # Show overlay
        self.voice_overlay.show()

        # Update button
        self.orch_voice_btn.configure(
            text="🎤 Active",
            fg_color="#2ecc71",
            hover_color="#27ae60"
        )

        # Add to conversation display
        self._append_to_orch_response("\n🎤 Voice Mode activated! Press Ctrl+Space to talk.\n", "system")

    def _close_voice_mode(self):
        """Close voice mode overlay"""
        if not self.voice_manager or not self.voice_overlay:
            return
        self.logger.info("Closing voice mode")

        # Deactivate voice manager
        self.voice_manager.deactivate()

        # Hide overlay
        self.voice_overlay.hide()

        # Update button
        self.orch_voice_btn.configure(
            text="🎤 Voice",
            fg_color=self.theme_manager.get_color('surface'),
            hover_color=self.theme_manager.get_color('surface_hover')
        )

    def _handle_voice_state_change(self, state: VoiceState, message: str):
        """Handle voice state changes"""
        if not self.voice_overlay:
            return
        # Update overlay
        self.voice_overlay.update_state(state, message)

        self.logger.info(f"Voice state: {state.value} - {message}")

    def _handle_voice_transcription(self, text: str):
        """Handle voice transcription updates"""
        if not self.voice_overlay:
            return
        # Update overlay
        self.voice_overlay.update_transcription(text)

        # Add to conversation display
        self._append_to_orch_response(f"\n🧑 You (voice): {text}\n", "user")

    def on_voice_hotkey_press(self):
        """Handle voice mode hotkey press (PTT start)"""
        if not self.voice_manager:
            return
        if self.voice_manager.is_active:
            if self.voice_manager.is_recording:
                # Already recording, ignore
                return
            else:
                # Start listening
                self.voice_manager.start_listening()

    def on_voice_hotkey_release(self):
        """Handle voice mode hotkey release (PTT end)"""
        if not self.voice_manager:
            return
        if self.voice_manager.is_active and self.voice_manager.is_recording:
            # Stop listening and process
            self.voice_manager.stop_listening()

    # ============================================================
    # ANALYTICS DASHBOARD METHODS
    # ============================================================

    def open_analytics_dashboard(self):
        """Open analytics dashboard window to show usage stats and Prime-Chaos savings"""
        try:
            from src.ui.analytics_dashboard import AnalyticsDashboard

            # Create and show dashboard
            dashboard = AnalyticsDashboard(
                parent=self,
                analytics_tracker=self.prime_chaos_adapter.analytics_tracker,
                settings_manager=self.settings_manager
            )

            self.logger.info("Analytics dashboard opened")

        except Exception as e:
            self.logger.error(f"Failed to open analytics dashboard: {e}")
            messagebox.showerror(
                "Error",
                f"Failed to open analytics dashboard:\n{str(e)}"
            )

    # ============================================================
    # SMART CONTEXT (VISION) METHODS
    # ============================================================

    def analyze_screen_context(self):
        """
        Capture screenshot and analyze with GPT-4o Vision
        Shows what AI can see on your screen
        """
        if not self.smart_context:
            self._append_to_orch_response(
                "⚠️ Smart Context not available. Vision features require optional dependencies.\n",
                "error"
            )
            return

        try:
            self._append_to_orch_response("\n🔍 Analyzing your screen...\n", "system")

            # Force capture new screenshot
            smart_context = self.smart_context.build_smart_context(force_capture=True)

            if not smart_context:
                self._append_to_orch_response(
                    "❌ Failed to capture screen context. Make sure Smart Context is enabled in settings.\n",
                    "system"
                )
                return

            # Show what AI sees
            summary = self.smart_context.format_context_summary_for_ui()
            self._append_to_orch_response(f"\n{summary}\n", "system")

            # If vision analysis succeeded, show detailed context
            if smart_context.screenshot_analysis:
                analysis = smart_context.screenshot_analysis

                self._append_to_orch_response(
                    f"\n📊 Analysis Details:\n"
                    f"   App: {smart_context.app_name}\n"
                    f"   Activity: {analysis.activity}\n"
                    f"   Language: {analysis.detected_language or 'N/A'}\n"
                    f"   Summary: {analysis.context_summary}\n",
                    "system"
                )

                # Show detected issues if any
                if analysis.detected_issues:
                    self._append_to_orch_response("\n🔴 Detected Issues:\n", "system")
                    for issue in analysis.detected_issues:
                        self._append_to_orch_response(f"   - {issue}\n", "system")

                # Show visible text preview
                if analysis.visible_text:
                    preview = analysis.visible_text[:300]
                    if len(analysis.visible_text) > 300:
                        preview += "..."
                    self._append_to_orch_response(
                        f"\n📄 Visible Content:\n{preview}\n",
                        "system"
                    )

            self._append_to_orch_response(
                "\n✅ Context captured! Your next AI query will use this context automatically.\n",
                "system"
            )

            self.logger.info("Screen context analyzed and displayed")

        except Exception as e:
            self.logger.error(f"Failed to analyze screen context: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error analyzing screen: {str(e)}\n",
                "system"
            )

    # ============================================================
    # COUNCIL MODE METHODS
    # ============================================================

    def consult_council(self):
        """
        Consult the AI Council - multi-model voting democracy
        Asks 5 different AI models the same question and they vote on best answer
        """
        try:
            # Get current input
            user_query = self.orch_input.get("1.0", "end-1c").strip()

            if not user_query:
                self._append_to_orch_response(
                    "\n⚠️ Please enter a question first, then click Council Mode.\n",
                    "system"
                )
                return

            # Clear input
            self.orch_input.delete("1.0", "end")

            # Show user's query
            self._append_to_orch_response(f"\nYou: {user_query}\n\n", "user")

            # Progress callback for updates
            def progress_update(message: str):
                self._append_to_orch_response(f"{message}\n", "system")
                self.update_idletasks()

            # Start council consultation
            self._append_to_orch_response("🏛️ Assembling the Council...\n\n", "system")

            # Get smart context if available
            context = None
            if self.smart_context and self.settings_manager.get_setting('smart_context_auto_inject', True):
                try:
                    smart_context = self.smart_context.build_smart_context(force_capture=False)
                    if smart_context and smart_context.formatted_context:
                        context = smart_context.formatted_context
                        self.logger.info("Smart context added to council query")
                except Exception as e:
                    self.logger.warning(f"Failed to add smart context: {e}")

            # Run async council consultation in thread
            import threading
            import asyncio

            def run_council():
                try:
                    # Create new event loop for thread
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                    # Run consultation
                    result = loop.run_until_complete(
                        self.council_mode.consult_council(
                            query=user_query,
                            context=context,
                            progress_callback=progress_update
                        )
                    )

                    # Display result
                    self.after(0, lambda: self._display_council_result(result))

                    loop.close()

                except Exception as e:
                    error_msg = f"❌ Council consultation failed: {str(e)}\n"
                    self.after(0, lambda: self._append_to_orch_response(error_msg, "error"))
                    self.logger.error(f"Council mode error: {e}", exc_info=True)

            # Start in background thread
            thread = threading.Thread(target=run_council, daemon=True)
            thread.start()

            self.logger.info("Council Mode consultation started")

        except Exception as e:
            self.logger.error(f"Failed to start council consultation: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error starting Council Mode: {str(e)}\n",
                "system"
            )

    def _display_council_result(self, result):
        """Display council voting result in chat"""
        try:
            # Show winner
            self._append_to_orch_response(
                f"\n{'='*60}\n"
                f"🏆 COUNCIL DECISION\n"
                f"{'='*60}\n\n",
                "system"
            )

            self._append_to_orch_response(
                f"Winner: {result.winner.emoji} {result.winner.name} ({result.winner.model})\n"
                f"Votes: {result.votes_received}/{result.total_votes} ({result.confidence:.0%} confidence)\n"
                f"Consensus: {'✅ Strong' if result.consensus else '⚠️ Split decision'}\n"
                f"Time: {result.deliberation_time:.1f}s\n\n",
                "system"
            )

            # Show winning answer
            self._append_to_orch_response(
                f"📜 Winning Answer:\n\n{result.winning_answer}\n\n",
                "assistant"
            )

            # Show voting breakdown
            self._append_to_orch_response("🗳️ Voting Details:\n", "system")

            vote_counts = {}
            for vote in result.all_votes:
                voted_for = vote.voted_for
                vote_counts[voted_for] = vote_counts.get(voted_for, 0) + 1

            # Sort by vote count
            sorted_votes = sorted(vote_counts.items(), key=lambda x: x[1], reverse=True)

            for member_name, count in sorted_votes:
                # Find the member
                member = None
                for response in result.all_responses:
                    if response.member.name == member_name:
                        member = response.member
                        break

                emoji = member.emoji if member else "❓"
                self._append_to_orch_response(
                    f"   {emoji} {member_name}: {count} vote(s)\n",
                    "system"
                )

            # Show individual votes with reasoning
            self._append_to_orch_response("\n💭 Vote Reasoning:\n", "system")
            for vote in result.all_votes:
                self._append_to_orch_response(
                    f"   • {vote.voter} voted for {vote.voted_for}\n"
                    f"     Reason: {vote.reasoning}\n",
                    "system"
                )

            # Show all responses (expandable)
            self._append_to_orch_response(
                f"\n📚 All Council Responses ({len(result.all_responses)} members):\n",
                "system"
            )

            for i, response in enumerate(result.all_responses, 1):
                if response.success:
                    votes = vote_counts.get(response.member.name, 0)
                    self._append_to_orch_response(
                        f"\n{i}. {response.member.emoji} {response.member.name} "
                        f"({votes} vote{'s' if votes != 1 else ''}) - {response.response_time:.1f}s:\n"
                        f"{response.answer[:200]}{'...' if len(response.answer) > 200 else ''}\n",
                        "system"
                    )
                else:
                    self._append_to_orch_response(
                        f"\n{i}. {response.member.emoji} {response.member.name}: ❌ Failed ({response.error})\n",
                        "system"
                    )

            self._append_to_orch_response(f"\n{'='*60}\n\n", "system")

            self.logger.info("Council result displayed successfully")

        except Exception as e:
            self.logger.error(f"Failed to display council result: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error displaying result: {str(e)}\n",
                "system"
            )

    # ============================================================
    # DEEP RESEARCH MODE METHODS
    # ============================================================

    def start_deep_research(self):
        """
        Start Deep Research Mode - multi-round search expansion
        Goes 3-5 rounds deep, generating follow-up questions and synthesizing findings
        """
        try:
            # Get current input
            user_query = self.orch_input.get("1.0", "end-1c").strip()

            if not user_query:
                self._append_to_orch_response(
                    "\n⚠️ Please enter a research question first, then click Deep Research.\n",
                    "system"
                )
                return

            # Check if search is available
            if not self.search_manager.is_available():
                self._append_to_orch_response(
                    "\n❌ Deep Research requires web search. Please configure Tavily API key in Settings.\n",
                    "system"
                )
                return

            # Clear input
            self.orch_input.delete("1.0", "end")

            # Show user's query
            self._append_to_orch_response(f"\nYou: {user_query}\n\n", "user")

            # Progress callback for updates
            def progress_update(message: str):
                self._append_to_orch_response(f"{message}\n", "system")
                self.update_idletasks()

            # Start deep research
            self._append_to_orch_response("🔬 Deep Research Mode Active\n", "system")

            # Run async research in thread
            import threading
            import asyncio

            def run_research():
                try:
                    # Create new event loop for thread
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                    # Run research
                    result = loop.run_until_complete(
                        self.deep_research.deep_research(
                            query=user_query,
                            max_rounds=5,
                            min_rounds=3,
                            max_sources_per_round=5,
                            progress_callback=progress_update
                        )
                    )

                    # Display result
                    self.after(0, lambda: self._display_research_result(result))

                    loop.close()

                except Exception as e:
                    error_msg = f"❌ Deep Research failed: {str(e)}\n"
                    self.after(0, lambda: self._append_to_orch_response(error_msg, "error"))
                    self.logger.error(f"Deep Research error: {e}", exc_info=True)

            # Start in background thread
            thread = threading.Thread(target=run_research, daemon=True)
            thread.start()

            self.logger.info("Deep Research started")

        except Exception as e:
            self.logger.error(f"Failed to start deep research: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error starting Deep Research: {str(e)}\n",
                "system"
            )

    def _display_research_result(self, result):
        """Display deep research result in chat"""
        try:
            # Show header
            self._append_to_orch_response(
                f"\n{'='*60}\n"
                f"🔬 DEEP RESEARCH COMPLETE\n"
                f"{'='*60}\n\n",
                "system"
            )

            # Show research stats
            self._append_to_orch_response(
                f"Research Query: {result.original_query}\n"
                f"Total Rounds: {result.total_rounds}\n"
                f"Total Sources: {result.total_sources}\n"
                f"Research Time: {result.research_time:.1f}s\n"
                f"Confidence: {result.confidence:.0%}\n\n",
                "system"
            )

            # Show comprehensive answer
            self._append_to_orch_response(
                f"📋 Comprehensive Answer:\n\n{result.comprehensive_answer}\n\n",
                "assistant"
            )

            # Show research rounds
            self._append_to_orch_response(
                f"🔍 Research Rounds ({result.total_rounds}):\n",
                "system"
            )

            for round_data in result.all_rounds:
                self._append_to_orch_response(
                    f"\nRound {round_data.round_number}: {round_data.query}\n"
                    f"   Sources: {round_data.sources_found}\n"
                    f"   Time: {round_data.round_time:.1f}s\n",
                    "system"
                )

                # Show key findings
                if round_data.key_findings:
                    self._append_to_orch_response("   Key Findings:\n", "system")
                    for finding in round_data.key_findings[:3]:
                        self._append_to_orch_response(f"   • {finding[:100]}...\n", "system")

                # Show follow-up questions generated
                if round_data.follow_up_questions and round_data.round_number < result.total_rounds:
                    self._append_to_orch_response("   Generated Questions:\n", "system")
                    for question in round_data.follow_up_questions[:2]:
                        self._append_to_orch_response(f"   ? {question[:80]}...\n", "system")

            # Show sources (top 10)
            all_sources = []
            for round_data in result.all_rounds:
                all_sources.extend(round_data.sources)

            if all_sources:
                self._append_to_orch_response(
                    f"\n📚 Sources ({len(all_sources)} total, showing top 10):\n",
                    "system"
                )

                for i, source in enumerate(all_sources[:10], 1):
                    title = source.get('title', 'No title')
                    url = source.get('url', '')
                    self._append_to_orch_response(
                        f"{i}. {title}\n   {url}\n",
                        "system"
                    )

            self._append_to_orch_response(f"\n{'='*60}\n\n", "system")

            self.logger.info("Research result displayed successfully")

        except Exception as e:
            self.logger.error(f"Failed to display research result: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error displaying result: {str(e)}\n",
                "system"
            )

    def manage_rag(self):
        """
        Manage Local RAG - personal knowledge base
        Shows dialog with options: Index Documents, Search Knowledge, View Stats
        """
        try:
            # Check if RAG is available
            if not self.local_rag or not self.local_rag.is_available():
                self._append_to_orch_response(
                    "\n❌ Local RAG is not available. Please install dependencies:\n"
                    "  pip install chromadb sentence-transformers PyPDF2\n",
                    "system"
                )
                return

            # Show RAG management dialog
            import tkinter.simpledialog as simpledialog
            import tkinter.filedialog as filedialog
            from tkinter import messagebox
            from pathlib import Path

            # Create dialog window
            dialog = ctk.CTkToplevel(self)
            dialog.title("🧠 Local RAG - Personal Knowledge Base")
            dialog.geometry("500x400")
            dialog.transient(self)
            dialog.grab_set()

            # Title
            title_label = ctk.CTkLabel(
                dialog,
                text="🧠 Local RAG Manager",
                font=self.typography_manager.get_font('heading-large')
            )
            title_label.pack(pady=20)

            # Stats display
            stats = self.local_rag.get_stats()
            stats_text = (
                f"Status: {'✅ Ready' if stats['available'] else '❌ Not Available'}\n"
                f"Total Documents: {stats['total_documents']:,} chunks\n"
                f"Storage: {stats.get('data_dir', 'N/A')}"
            )
            stats_label = ctk.CTkLabel(
                dialog,
                text=stats_text,
                font=self.typography_manager.get_font('body-medium'),
                justify="left"
            )
            stats_label.pack(pady=10)

            # Button container
            btn_frame = ctk.CTkFrame(dialog)
            btn_frame.pack(pady=20, padx=20, fill="both", expand=True)

            # Index Documents button
            def index_docs():
                directory = filedialog.askdirectory(
                    title="Select Directory to Index",
                    initialdir=str(Path.home())
                )
                if directory:
                    dialog.destroy()
                    self._index_directory(directory)

            index_btn = ctk.CTkButton(
                btn_frame,
                text="📁 Index Documents",
                command=index_docs,
                width=200,
                height=50,
                font=self.typography_manager.get_font('body-large')
            )
            index_btn.pack(pady=10)

            # Search Knowledge button
            def search_rag():
                dialog.destroy()
                self._search_rag()

            search_btn = ctk.CTkButton(
                btn_frame,
                text="🔍 Search Knowledge",
                command=search_rag,
                width=200,
                height=50,
                font=self.typography_manager.get_font('body-large')
            )
            search_btn.pack(pady=10)

            # Clear All button (dangerous)
            def clear_all():
                if messagebox.askyesno(
                    "Confirm Delete",
                    "⚠️ This will delete ALL indexed documents!\nAre you sure?"
                ):
                    self.local_rag.delete_all()
                    dialog.destroy()
                    self._append_to_orch_response(
                        "\n✅ All documents cleared from knowledge base.\n",
                        "system"
                    )

            clear_btn = ctk.CTkButton(
                btn_frame,
                text="🗑️ Clear All Documents",
                command=clear_all,
                width=200,
                height=50,
                font=self.typography_manager.get_font('body-medium'),
                fg_color="red",
                hover_color="darkred"
            )
            clear_btn.pack(pady=10)

            # Close button
            close_btn = ctk.CTkButton(
                btn_frame,
                text="Close",
                command=dialog.destroy,
                width=200,
                height=40,
                font=self.typography_manager.get_font('body-medium')
            )
            close_btn.pack(pady=10)

        except Exception as e:
            self.logger.error(f"Failed to open RAG manager: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error opening RAG manager: {str(e)}\n",
                "system"
            )

    def _index_directory(self, directory: str):
        """Index all documents in a directory"""
        try:
            self._append_to_orch_response(
                f"\n🧠 Local RAG - Indexing Directory\n"
                f"{'='*60}\n\n",
                "system"
            )

            # Progress callback
            def progress_update(message: str):
                self._append_to_orch_response(f"{message}\n", "system")
                self.update_idletasks()

            # Index in background thread
            import threading

            def run_indexing():
                try:
                    stats = self.local_rag.index_directory(
                        directory=directory,
                        recursive=True,
                        progress_callback=progress_update
                    )

                    # Display results
                    result_msg = (
                        f"\n{'='*60}\n"
                        f"✅ Indexing Complete!\n\n"
                        f"Total Files: {stats['total_files']}\n"
                        f"Indexed: {stats['indexed_files']}\n"
                        f"Skipped: {stats['skipped_files']}\n"
                        f"Total Chunks: {stats['total_chunks']}\n"
                        f"{'='*60}\n\n"
                    )
                    self.after(0, lambda: self._append_to_orch_response(result_msg, "system"))

                except Exception as e:
                    error_msg = f"❌ Indexing failed: {str(e)}\n"
                    self.after(0, lambda: self._append_to_orch_response(error_msg, "error"))
                    self.logger.error(f"Indexing error: {e}", exc_info=True)

            thread = threading.Thread(target=run_indexing, daemon=True)
            thread.start()

            self.logger.info(f"Indexing started for: {directory}")

        except Exception as e:
            self.logger.error(f"Failed to start indexing: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error starting indexing: {str(e)}\n",
                "system"
            )

    def _search_rag(self):
        """Search the local knowledge base"""
        try:
            # Get search query from input or prompt
            query = self.orch_input.get("1.0", "end-1c").strip()

            if not query:
                # Prompt for query
                import tkinter.simpledialog as simpledialog
                query = simpledialog.askstring(
                    "Search Knowledge Base",
                    "Enter your search query:",
                    parent=self
                )

            if not query:
                return

            # Clear input
            self.orch_input.delete("1.0", "end")

            # Show user's query
            self._append_to_orch_response(f"\nYou: {query}\n\n", "user")

            # Search
            self._append_to_orch_response("🔍 Searching knowledge base...\n", "system")

            # Run search in background
            import threading

            def run_search():
                try:
                    result = self.local_rag.search(query=query, top_k=5)

                    # Display results
                    self.after(0, lambda: self._display_rag_result(result))

                except Exception as e:
                    error_msg = f"❌ Search failed: {str(e)}\n"
                    self.after(0, lambda: self._append_to_orch_response(error_msg, "error"))
                    self.logger.error(f"RAG search error: {e}", exc_info=True)

            thread = threading.Thread(target=run_search, daemon=True)
            thread.start()

            self.logger.info(f"RAG search started: {query}")

        except Exception as e:
            self.logger.error(f"Failed to search RAG: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error searching: {str(e)}\n",
                "system"
            )

    def _display_rag_result(self, result):
        """Display RAG search result"""
        from pathlib import Path

        try:
            # Show header
            self._append_to_orch_response(
                f"\n{'='*60}\n"
                f"🧠 LOCAL RAG SEARCH RESULTS\n"
                f"{'='*60}\n\n",
                "system"
            )

            # Show search stats
            self._append_to_orch_response(
                f"Query: {result.query}\n"
                f"Results Found: {result.total_results}\n"
                f"Search Time: {result.search_time:.3f}s\n\n",
                "system"
            )

            # Show results
            if result.total_results > 0:
                self._append_to_orch_response("📚 Relevant Information:\n\n", "system")

                for i, source in enumerate(result.sources, 1):
                    file_name = Path(source.source_file).name
                    relevance_pct = source.relevance_score * 100

                    self._append_to_orch_response(
                        f"**Source {i}: {file_name}** (Relevance: {relevance_pct:.0f}%)\n",
                        "system"
                    )
                    self._append_to_orch_response(
                        f"{source.content[:300]}...\n\n",
                        "assistant"
                    )

                # Optionally enhance with AI
                self._append_to_orch_response(
                    "💡 Tip: Use AI Assistant to ask questions about these results!\n\n",
                    "system"
                )

            else:
                self._append_to_orch_response(
                    "No relevant documents found in your knowledge base.\n"
                    "Try indexing documents first using '🧠 Local RAG' button.\n\n",
                    "system"
                )

            self._append_to_orch_response(f"{'='*60}\n\n", "system")

            self.logger.info("RAG result displayed successfully")

        except Exception as e:
            self.logger.error(f"Failed to display RAG result: {e}", exc_info=True)
            self._append_to_orch_response(
                f"\n❌ Error displaying result: {str(e)}\n",
                "system"
            )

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

        # Cleanup quick insert
        if hasattr(self, 'quick_insert_manager'):
            self.quick_insert_manager.cleanup()

        # Cleanup Jarvis components
        if hasattr(self, 'context_engine') and self.context_engine is not None:
            self.context_engine.stop_monitoring()
            self.logger.info("Context monitoring stopped")

        if hasattr(self, 'mongo_memory') and self.mongo_memory is not None:
            self.mongo_memory.close()
            self.logger.info("MongoDB connection closed")

        # Shutdown logging
        self.logging_manager.shutdown()

        self.destroy()


def main():
    """Main entry point"""
    app = WisperFlowApp()
    app.mainloop()


if __name__ == "__main__":
    main()
