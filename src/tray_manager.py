"""
TrayManager - System Tray Integration for WisperFlow Local

Manages the system tray icon, menu, and notifications for background operation.
"""

import threading
from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem
from typing import Callable, Optional
import os


class TrayManager:
    """
    Manages system tray icon and menu for WisperFlow Local.

    Provides functionality to:
    - Display system tray icon with different states (idle, recording, processing)
    - Show context menu with application actions
    - Toggle window visibility
    - Display notifications
    - Handle tray icon clicks
    """

    def __init__(self, app_instance, settings_manager, logger=None):
        """
        Initialize the TrayManager.

        Args:
            app_instance: Reference to main WisperFlowApp instance
            settings_manager: Reference to SettingsManager for preferences
            logger: Optional logger instance for debugging
        """
        self.app = app_instance
        self.settings_manager = settings_manager
        self.logger = logger

        # Tray icon state
        self.icon = None
        self.is_running = False
        self.tray_thread = None

        # Icon states
        self.icon_idle = None
        self.icon_recording = None
        self.icon_processing = None

        # Create icons
        self._create_icons()

        if self.logger:
            self.logger.info("TrayManager initialized")

    def _create_icons(self):
        """
        Create tray icons for different states using PIL.
        """
        # Idle state - gray microphone
        self.icon_idle = self._create_microphone_icon((128, 128, 128))

        # Recording state - red microphone
        self.icon_recording = self._create_microphone_icon((220, 38, 38))

        # Processing state - orange microphone
        self.icon_processing = self._create_microphone_icon((251, 146, 60))

        if self.logger:
            self.logger.info("Tray icons created successfully")

    def _create_microphone_icon(self, color):
        """
        Create a simple microphone icon for the system tray.

        Args:
            color: RGB tuple for the microphone color

        Returns:
            PIL Image object
        """
        # Create a 64x64 image with transparency
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Draw microphone shape
        # Microphone head (rounded rectangle/capsule)
        draw.ellipse([20, 10, 44, 40], fill=color)  # Top circle
        draw.rectangle([20, 25, 44, 40], fill=color)  # Middle rectangle

        # Microphone handle
        draw.rectangle([28, 40, 36, 50], fill=color)

        # Microphone base (stand)
        draw.ellipse([22, 50, 42, 56], fill=color)  # Base circle
        draw.rectangle([22, 53, 42, 56], fill=color)  # Base bottom

        # Add a small highlight for depth (lighter color)
        highlight = tuple(min(255, c + 40) for c in color)
        draw.ellipse([24, 14, 32, 22], fill=highlight)

        return img

    def _create_menu(self):
        """
        Create the system tray context menu.

        Returns:
            pystray Menu object
        """
        return Menu(
            MenuItem(
                '🎙️ WisperFlow',
                lambda: None,
                enabled=False  # Title item, not clickable
            ),
            Menu.SEPARATOR,
            MenuItem(
                'Show Window',
                self._on_show_window,
                default=True,  # Default action on double-click
                visible=lambda item: not self.app.winfo_viewable()
            ),
            MenuItem(
                'Hide Window',
                self._on_hide_window,
                visible=lambda item: self.app.winfo_viewable()
            ),
            MenuItem(
                'Start Recording',
                self._on_start_recording,
                visible=lambda item: not self.app.is_recording
            ),
            MenuItem(
                'Stop Recording',
                self._on_stop_recording,
                visible=lambda item: self.app.is_recording
            ),
            Menu.SEPARATOR,
            MenuItem(
                'Exit',
                self._on_exit
            )
        )

    def start_tray(self):
        """
        Start the system tray icon in a separate thread.
        This must be called after the main window is created.
        """
        if self.is_running:
            if self.logger:
                self.logger.warning("Tray icon already running")
            return

        # Create the icon
        self.icon = Icon(
            "WisperFlow",
            self.icon_idle,
            "WisperFlow Local",
            menu=self._create_menu()
        )

        # Run icon in separate thread
        self.is_running = True
        self.tray_thread = threading.Thread(target=self._run_icon, daemon=True)
        self.tray_thread.start()

        if self.logger:
            self.logger.info("System tray icon started")

    def _run_icon(self):
        """
        Run the tray icon (called in separate thread).
        """
        try:
            self.icon.run()
        except Exception as e:
            if self.logger:
                self.logger.error(f"Tray icon error: {e}")
            self.is_running = False

    def stop_tray(self):
        """
        Stop the system tray icon and clean up.
        """
        if not self.is_running:
            return

        self.is_running = False

        if self.icon:
            try:
                self.icon.stop()
            except Exception as e:
                if self.logger:
                    self.logger.error(f"Error stopping tray icon: {e}")

        if self.logger:
            self.logger.info("System tray icon stopped")

    def update_icon_state(self, state: str):
        """
        Update the tray icon to reflect current application state.

        Args:
            state: One of 'idle', 'recording', 'processing'
        """
        if not self.icon or not self.is_running:
            return

        icon_map = {
            'idle': self.icon_idle,
            'recording': self.icon_recording,
            'processing': self.icon_processing
        }

        new_icon = icon_map.get(state, self.icon_idle)
        self.icon.icon = new_icon

        if self.logger:
            self.logger.debug(f"Tray icon state updated to: {state}")

    def show_window(self):
        """
        Show the main application window.
        """
        try:
            self.app.deiconify()  # Show window
            self.app.lift()  # Bring to front
            self.app.focus_force()  # Give focus

            if self.logger:
                self.logger.info("Window shown from tray")
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error showing window: {e}")

    def hide_window(self):
        """
        Hide the main application window to system tray.
        """
        try:
            self.app.withdraw()  # Hide window

            if self.logger:
                self.logger.info("Window hidden to tray")
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error hiding window: {e}")

    def toggle_window(self):
        """
        Toggle window visibility (show if hidden, hide if shown).
        """
        try:
            if self.app.winfo_viewable():
                self.hide_window()
            else:
                self.show_window()
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error toggling window: {e}")

    # Menu callback handlers

    def _on_show_window(self):
        """Handle 'Show Window' menu item click."""
        self.show_window()

    def _on_hide_window(self):
        """Handle 'Hide Window' menu item click."""
        self.hide_window()

    def _on_start_recording(self):
        """Handle 'Start Recording' menu item click."""
        try:
            # Call the app's recording method
            if not self.app.is_recording:
                self.app.after(0, self.app.toggle_recording)

            if self.logger:
                self.logger.info("Recording started from tray menu")
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error starting recording from tray: {e}")

    def _on_stop_recording(self):
        """Handle 'Stop Recording' menu item click."""
        try:
            # Call the app's recording method
            if self.app.is_recording:
                self.app.after(0, self.app.toggle_recording)

            if self.logger:
                self.logger.info("Recording stopped from tray menu")
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping recording from tray: {e}")

    def _on_exit(self):
        """Handle 'Exit' menu item click."""
        try:
            if self.logger:
                self.logger.info("Exit requested from tray menu")

            # Stop tray icon first
            self.stop_tray()

            # Close the application
            self.app.after(0, self.app.on_closing)
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error during exit from tray: {e}")

    def show_notification(self, title: str, message: str, duration: int = 3):
        """
        Show a system notification.

        Args:
            title: Notification title
            message: Notification message
            duration: How long to show notification (seconds)
        """
        if not self.icon or not self.is_running:
            return

        # Check if notifications are enabled in settings
        show_notifications = self.settings_manager.get_setting('show_notifications', True)
        if not show_notifications:
            return

        try:
            self.icon.notify(message, title)

            if self.logger:
                self.logger.info(f"Notification shown: {title} - {message}")
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error showing notification: {e}")

    def show_recording_notification(self):
        """Show notification when recording starts."""
        self.show_notification(
            "Recording Started",
            "WisperFlow is now recording audio..."
        )

    def show_transcription_notification(self, preview_text: str):
        """
        Show notification when transcription completes.

        Args:
            preview_text: Preview of the transcribed text
        """
        # Limit preview to 100 characters
        if len(preview_text) > 100:
            preview_text = preview_text[:100] + "..."

        self.show_notification(
            "Transcription Complete",
            preview_text
        )
