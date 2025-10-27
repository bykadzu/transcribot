"""
Recording Overlay - Glass UI popup for quick insert mode
Displays a beautiful glass morphism UI with audio wave visualization during recording
"""

import customtkinter as ctk
import tkinter as tk
from typing import Optional, Callable
import numpy as np
from datetime import datetime
import threading
import time


class RecordingOverlay(ctk.CTkToplevel):
    """
    Translucent overlay window that appears during quick insert recording.
    Features glass morphism design with real-time audio visualization.
    """

    def __init__(self, parent, position: str = "bottom", theme: str = "dark"):
        super().__init__(parent)

        self.position = position
        self.theme = theme
        self.is_animating = False
        self.audio_data = []
        self.waveform_points = []

        # Window configuration
        self._configure_window()

        # Create UI elements
        self._create_ui()

        # Animation variables
        self.pulse_phase = 0
        self.animation_running = False

    def _configure_window(self):
        """Configure the overlay window properties"""
        # Window size - compact and unobtrusive
        self.width = 400
        self.height = 150

        # Remove window decorations
        self.overrideredirect(True)

        # Always on top
        self.attributes('-topmost', True)

        # Transparency (0.0 = fully transparent, 1.0 = opaque)
        try:
            self.attributes('-alpha', 0.92)
        except:
            pass  # Some platforms may not support this

        # Position window
        self._position_window()

        # Hide initially
        self.withdraw()

    def _position_window(self):
        """Position the window based on screen size and position preference"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        # Center horizontally
        x = (screen_width - self.width) // 2

        # Vertical position based on preference
        if self.position == "top":
            y = 50
        elif self.position == "center":
            y = (screen_height - self.height) // 2
        else:  # bottom
            y = screen_height - self.height - 100

        self.geometry(f"{self.width}x{self.height}+{x}+{y}")

    def _create_ui(self):
        """Create the glass UI elements"""
        # Main container with rounded corners effect
        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20,
            fg_color=("#1a1a1a", "#0a0a0a") if self.theme == "dark" else ("#f0f0f0", "#ffffff"),
            border_width=1,
            border_color=("#3a3a3a", "#2a2a2a") if self.theme == "dark" else ("#d0d0d0", "#c0c0c0")
        )
        self.main_frame.pack(fill="both", expand=True, padx=2, pady=2)

        # Recording indicator
        self.status_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent",
            height=30
        )
        self.status_frame.pack(fill="x", padx=20, pady=(15, 5))

        # Pulsing red dot
        self.recording_dot = tk.Canvas(
            self.status_frame,
            width=12,
            height=12,
            bg=("#1a1a1a" if self.theme == "dark" else "#f0f0f0"),
            highlightthickness=0
        )
        self.recording_dot.pack(side="left", padx=(0, 8))
        self.dot_circle = self.recording_dot.create_oval(2, 2, 10, 10, fill="#ef4444", outline="")

        # Status text
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Recording...",
            font=ctk.CTkFont(size=13, weight="normal"),
            text_color=("#e0e0e0", "#f0f0f0") if self.theme == "dark" else ("#2a2a2a", "#1a1a1a")
        )
        self.status_label.pack(side="left")

        # Timer
        self.timer_label = ctk.CTkLabel(
            self.status_frame,
            text="0:00",
            font=ctk.CTkFont(size=13, weight="normal"),
            text_color=("#a0a0a0", "#b0b0b0") if self.theme == "dark" else ("#5a5a5a", "#4a4a4a")
        )
        self.timer_label.pack(side="right")

        # Audio waveform canvas
        self.waveform_canvas = tk.Canvas(
            self.main_frame,
            height=60,
            bg=("#1a1a1a" if self.theme == "dark" else "#f0f0f0"),
            highlightthickness=0
        )
        self.waveform_canvas.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        # Initialize waveform bars - fewer bars for cleaner look
        self.num_bars = 40
        self.bars = []
        self._create_waveform_bars()

    def _create_waveform_bars(self):
        """Create the initial waveform visualization bars"""
        canvas_width = self.width - 40  # Account for padding
        bar_width = (canvas_width / self.num_bars) * 0.8  # Slightly thicker bars
        bar_spacing = canvas_width / self.num_bars

        # Create bars with rounded caps (using polygons for rounded effect)
        for i in range(self.num_bars):
            x = i * bar_spacing + (bar_spacing - bar_width) / 2
            # Initial color (will be updated dynamically based on amplitude)
            bar = self.waveform_canvas.create_rectangle(
                x, 30, x + bar_width, 30,
                fill="#4ade80",  # Start with green
                outline=""
            )
            self.bars.append(bar)

    def show_recording(self):
        """Show the overlay and start animations"""
        self.deiconify()
        self.lift()
        self.focus_force()

        # Start animations (must be set before calling animation methods)
        self.animation_running = True

        # Start timer
        self.start_time = time.time()
        self._update_timer()

        # Start visual animations
        self._animate_dot()
        self._animate_waveform()

    def hide_overlay(self):
        """Hide the overlay and stop animations"""
        self.animation_running = False
        self.withdraw()

    def set_status(self, text: str):
        """Update the status text"""
        self.status_label.configure(text=text)

    def update_audio_data(self, audio_chunk: np.ndarray):
        """
        Update the waveform visualization with new audio data

        Args:
            audio_chunk: Audio data as numpy array
        """
        if len(audio_chunk) == 0:
            return

        # Calculate RMS (root mean square) for amplitude
        rms = np.sqrt(np.mean(audio_chunk**2))

        # Add to audio data buffer (keep last N samples)
        self.audio_data.append(rms)
        if len(self.audio_data) > self.num_bars:
            self.audio_data.pop(0)

    def _update_timer(self):
        """Update the recording timer"""
        if not self.animation_running:
            return

        elapsed = time.time() - self.start_time
        minutes = int(elapsed // 60)
        seconds = int(elapsed % 60)
        self.timer_label.configure(text=f"{minutes}:{seconds:02d}")

        # Schedule next update
        self.after(1000, self._update_timer)

    def _animate_dot(self):
        """Animate the pulsing recording dot"""
        if not self.animation_running:
            return

        # Pulse animation (fade in/out)
        self.pulse_phase = (self.pulse_phase + 0.1) % (2 * np.pi)
        opacity = int(128 + 127 * np.sin(self.pulse_phase))
        color = f"#{opacity:02x}4444"  # Red with varying opacity

        try:
            self.recording_dot.itemconfig(self.dot_circle, fill=color)
        except:
            pass

        # Schedule next frame
        self.after(50, self._animate_dot)

    def _animate_waveform(self):
        """Animate the audio waveform visualization"""
        if not self.animation_running:
            return

        canvas_width = self.width - 40
        bar_width = (canvas_width / self.num_bars) * 0.8
        bar_spacing = canvas_width / self.num_bars

        # Check if we have real audio data
        has_audio_data = len(self.audio_data) > 0

        # Update each bar based on audio data or idle animation
        for i, bar in enumerate(self.bars):
            if has_audio_data:
                # Use real audio data - display most recent values
                # Map bar index to audio data (most recent on the right)
                data_index = len(self.audio_data) - self.num_bars + i

                if data_index >= 0 and data_index < len(self.audio_data):
                    # Real audio data - scale RMS value
                    # RMS is typically 0.0 to 1.0, scale to pixel height
                    # Better scaling for more responsive visualization
                    rms_value = self.audio_data[data_index]
                    amplitude = max(2, min(rms_value * 400, 50))  # Min 2px, max 50px
                else:
                    # No data for this bar yet, use minimum
                    amplitude = 2
            else:
                # Idle wave animation (no recording data yet)
                phase = (time.time() * 2 + i * 0.2) % (2 * np.pi)
                amplitude = 4 + 8 * np.sin(phase)

            # Calculate bar position (centered vertically)
            center_y = 30
            half_height = amplitude / 2
            y1 = center_y - half_height
            y2 = center_y + half_height

            # Dynamic color based on amplitude (gradient from green → yellow → red)
            # Normalize amplitude to 0-1 range for color calculation
            normalized = min(amplitude / 50.0, 1.0)

            if normalized < 0.5:
                # Green to yellow (quiet to medium)
                ratio = normalized * 2
                r = int(74 + (251 - 74) * ratio)   # 74 → 251
                g = int(222 + (191 - 222) * ratio) # 222 → 191
                b = int(128 - 64 * ratio)          # 128 → 64
            else:
                # Yellow to red (medium to loud)
                ratio = (normalized - 0.5) * 2
                r = int(251 + (239 - 251) * ratio)  # 251 → 239
                g = int(191 - (123 - 68) * ratio)   # 191 → 68
                b = int(64 - (64 - 68) * ratio)     # 64 → 68

            bar_color = f"#{r:02x}{g:02x}{b:02x}"

            # Update bar position and color
            x = i * bar_spacing + (bar_spacing - bar_width) / 2
            try:
                self.waveform_canvas.coords(bar, x, y1, x + bar_width, y2)
                self.waveform_canvas.itemconfig(bar, fill=bar_color)
            except:
                pass

        # Schedule next frame (~30 FPS)
        self.after(33, self._animate_waveform)

    def show_processing(self):
        """Show processing state"""
        self.set_status("Processing...")
        self.audio_data.clear()

    def show_error(self, message: str):
        """Show error state"""
        self.set_status(f"Error: {message}")
        self.recording_dot.itemconfig(self.dot_circle, fill="#ef4444")


class QuickInsertOverlay:
    """
    Manager for the recording overlay, handles showing/hiding and updates
    """

    def __init__(self, parent, settings_manager):
        self.parent = parent
        self.settings = settings_manager
        self.overlay: Optional[RecordingOverlay] = None
        self.audio_callback: Optional[Callable] = None

    def create_overlay(self):
        """Create the overlay window if it doesn't exist"""
        if self.overlay is None:
            position = self.settings.get_setting("overlay_position", "bottom")
            theme = self.settings.get_setting("overlay_theme", "glass_dark")
            theme_mode = "dark" if "dark" in theme else "light"

            self.overlay = RecordingOverlay(self.parent, position=position, theme=theme_mode)

    def show(self):
        """Show the recording overlay"""
        if self.settings.get_setting("show_recording_overlay", True):
            self.create_overlay()
            if self.overlay:
                self.overlay.show_recording()

    def hide(self):
        """Hide the recording overlay"""
        if self.overlay:
            self.overlay.hide_overlay()

    def update_audio(self, audio_data: np.ndarray):
        """
        Update the overlay with new audio data (thread-safe)

        Args:
            audio_data: Audio data as numpy array
        """
        if self.overlay and audio_data is not None:
            # Schedule update on main thread for thread safety
            # Audio callback runs on a different thread, so we must use after()
            try:
                self.parent.after(0, lambda: self.overlay.update_audio_data(audio_data))
            except Exception as e:
                # Silently ignore if window is destroyed or not available
                pass

    def set_status(self, status: str):
        """Update the overlay status text"""
        if self.overlay:
            self.overlay.set_status(status)

    def show_processing(self):
        """Show processing state"""
        if self.overlay:
            self.overlay.show_processing()

    def show_error(self, message: str):
        """Show error state"""
        if self.overlay:
            self.overlay.show_error(message)

    def destroy(self):
        """Destroy the overlay window"""
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
