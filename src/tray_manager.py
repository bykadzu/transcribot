"""
System Tray Manager for WisperFlow Local

This module manages the system tray icon, menu, and related functionality
for running WisperFlow in the background.
"""

import threading
from typing import Callable, Optional
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item


class TrayManager:
    """Manages system tray icon and menu for background operation"""
    
    def __init__(self, app_instance, settings_manager):
        """
        Initialize the TrayManager
        
        Args:
            app_instance: Reference to the main WisperFlowApp instance
            settings_manager: Reference to the SettingsManager instance
        """
        self.app = app_instance
        self.settings = settings_manager
        self.icon = None
        self.tray_thread = None
        self.is_running = False
        
    def create_tray_icon(self):
        """Create the system tray icon with menu"""
        # Create the icon image
        icon_image = self._create_icon_image('gray')
        
        # Create the menu
        menu = pystray.Menu(
            item('Show Window', self.on_show_window, default=True),
            item('Start Recording', self.on_start_recording),
            item('Settings', self.on_open_settings),
            pystray.Menu.SEPARATOR,
            item('Exit', self.on_exit)
        )
        
        # Create the icon
        self.icon = pystray.Icon(
            'wisperflow',
            icon_image,
            'WisperFlow Local',
            menu
        )
        
    def _create_icon_image(self, color: str) -> Image.Image:
        """
        Create a simple microphone icon for the system tray
        
        Args:
            color: Color name ('gray', 'red', 'orange')
            
        Returns:
            PIL Image object
        """
        # Color mapping
        color_map = {
            'gray': (128, 128, 128),
            'red': (220, 53, 69),
            'orange': (255, 165, 0)
        }
        
        fill_color = color_map.get(color, color_map['gray'])
        
        # Create image
        img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Draw microphone shape
        # Mic head (ellipse)
        draw.ellipse([20, 10, 44, 40], fill=fill_color)
        # Mic handle (rectangle)
        draw.rectangle([28, 40, 36, 55], fill=fill_color)
        # Mic base (rectangle)
        draw.rectangle([20, 55, 44, 60], fill=fill_color)
        
        return img

    def start_tray(self):
        """Start the system tray icon in a separate thread"""
        if self.is_running:
            return
            
        self.create_tray_icon()
        self.is_running = True
        
        # Run the tray icon in a separate thread
        self.tray_thread = threading.Thread(target=self._run_tray, daemon=True)
        self.tray_thread.start()
        
    def _run_tray(self):
        """Run the tray icon (blocking call)"""
        if self.icon:
            self.icon.run()
            
    def stop_tray(self):
        """Stop the system tray icon"""
        if self.icon and self.is_running:
            self.icon.stop()
            self.is_running = False
            
    def show_window(self):
        """Show the main application window"""
        if self.app:
            self.app.after(0, self._show_window_main_thread)
            
    def _show_window_main_thread(self):
        """Show window in main thread (thread-safe)"""
        self.app.deiconify()
        self.app.lift()
        self.app.focus_force()
        
    def hide_window(self):
        """Hide the main application window"""
        if self.app:
            self.app.after(0, self._hide_window_main_thread)
            
    def _hide_window_main_thread(self):
        """Hide window in main thread (thread-safe)"""
        self.app.withdraw()
        
    def toggle_window(self):
        """Toggle window visibility"""
        if self.app:
            self.app.after(0, self._toggle_window_main_thread)
            
    def _toggle_window_main_thread(self):
        """Toggle window in main thread (thread-safe)"""
        if self.app.state() == 'withdrawn':
            self.app.deiconify()
            self.app.lift()
            self.app.focus_force()
        else:
            self.app.withdraw()
            
    def on_show_window(self, icon=None, item=None):
        """Handle 'Show Window' menu item click"""
        self.toggle_window()
        
    def on_start_recording(self, icon=None, item=None):
        """Handle 'Start Recording' menu item click"""
        if self.app:
            self.app.after(0, self.app.toggle_recording)
            
    def on_open_settings(self, icon=None, item=None):
        """Handle 'Settings' menu item click"""
        if self.app:
            self.app.after(0, lambda: self.app.show_panel('settings'))
            self.show_window()
            
    def on_exit(self, icon=None, item=None):
        """Handle 'Exit' menu item click"""
        if self.app:
            self.app.after(0, self.app.quit)
            
    def update_icon_state(self, is_recording: bool):
        """
        Update the tray icon based on application state

        Args:
            is_recording: True if currently recording, False otherwise
        """
        if not self.icon:
            return

        color = 'red' if is_recording else 'gray'
        new_image = self._create_icon_image(color)

        # Update icon image
        self.icon.icon = new_image

    def show_notification(self, title: str, message: str):
        """
        Show a system notification

        Args:
            title: Notification title
            message: Notification message
        """
        if self.icon:
            try:
                self.icon.notify(title=title, message=message)
            except Exception as e:
                print(f"Could not show notification: {e}")

    def show_recording_notification(self):
        """Show notification that recording has started"""
        self.show_notification("Recording Started", "Recording audio...")
