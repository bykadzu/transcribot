"""
TTS Overlay - Glass UI popup for text-to-speech
Displays a beautiful glass morphism UI with pulsing animation during TTS processing
"""

import customtkinter as ctk
import tkinter as tk
from typing import Optional
import math


class TTSOverlay(ctk.CTkToplevel):
    """
    Translucent overlay window that appears during TTS processing.
    Features glass morphism design with pulsing speaker animation.
    """

    def __init__(self, parent, position: str = "bottom", theme: str = "dark"):
        super().__init__(parent)

        self.position = position
        self.theme = theme
        self.pulse_phase = 0
        self.animation_running = False

        # Window configuration
        self._configure_window()

        # Create UI elements
        self._create_ui()

    def _configure_window(self):
        """Configure the overlay window properties"""
        # Window size - compact and unobtrusive
        self.width = 350
        self.height = 120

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

        # Content frame
        content_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent"
        )
        content_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Speaker icon and status container
        icon_status_frame = ctk.CTkFrame(
            content_frame,
            fg_color="transparent"
        )
        icon_status_frame.pack(expand=True)

        # Pulsing speaker icon canvas
        self.speaker_canvas = tk.Canvas(
            icon_status_frame,
            width=40,
            height=40,
            bg=("#1a1a1a" if self.theme == "dark" else "#f0f0f0"),
            highlightthickness=0
        )
        self.speaker_canvas.pack(side="left", padx=(0, 15))

        # Draw speaker icon
        self._draw_speaker_icon()

        # Status text
        status_container = ctk.CTkFrame(
            icon_status_frame,
            fg_color="transparent"
        )
        status_container.pack(side="left")

        self.status_label = ctk.CTkLabel(
            status_container,
            text="Generating speech...",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=("#e0e0e0", "#f0f0f0") if self.theme == "dark" else ("#2a2a2a", "#1a1a1a")
        )
        self.status_label.pack(anchor="w")

        self.sub_label = ctk.CTkLabel(
            status_container,
            text="Please wait",
            font=ctk.CTkFont(size=12, weight="normal"),
            text_color=("#a0a0a0", "#b0b0b0") if self.theme == "dark" else ("#5a5a5a", "#4a4a4a")
        )
        self.sub_label.pack(anchor="w", pady=(2, 0))

    def _draw_speaker_icon(self):
        """Draw a speaker icon on the canvas"""
        # Speaker base (rectangle)
        self.speaker_canvas.create_rectangle(
            8, 14, 16, 26,
            fill="#8b5cf6",
            outline=""
        )
        # Speaker cone (polygon)
        self.speaker_canvas.create_polygon(
            16, 14, 16, 26, 22, 30, 22, 10,
            fill="#8b5cf6",
            outline=""
        )
        # Sound waves (arcs) - will be animated
        self.wave1 = self.speaker_canvas.create_arc(
            24, 12, 34, 28,
            start=300, extent=120,
            outline="#8b5cf6",
            width=2,
            style="arc"
        )
        self.wave2 = self.speaker_canvas.create_arc(
            26, 8, 38, 32,
            start=300, extent=120,
            outline="#a78bfa",
            width=2,
            style="arc"
        )
        self.wave3 = self.speaker_canvas.create_arc(
            28, 4, 42, 36,
            start=300, extent=120,
            outline="#c4b5fd",
            width=2,
            style="arc"
        )

    def show_overlay(self, status_text: str = "Generating speech...", sub_text: str = "Please wait"):
        """Show the overlay with specified text"""
        self.status_label.configure(text=status_text)
        self.sub_label.configure(text=sub_text)
        self.deiconify()
        self.lift()
        self.start_animation()

    def hide_overlay(self):
        """Hide the overlay"""
        self.stop_animation()
        self.withdraw()

    def start_animation(self):
        """Start the pulsing animation"""
        if not self.animation_running:
            self.animation_running = True
            self.pulse_phase = 0
            self._animate()

    def stop_animation(self):
        """Stop the pulsing animation"""
        self.animation_running = False

    def _animate(self):
        """Animate the speaker icon with pulsing waves"""
        if not self.animation_running:
            return

        try:
            # Update pulse phase
            self.pulse_phase += 0.15
            if self.pulse_phase > 2 * math.pi:
                self.pulse_phase = 0

            # Calculate opacity for each wave based on phase
            opacity1 = int(155 + 100 * math.sin(self.pulse_phase))
            opacity2 = int(155 + 100 * math.sin(self.pulse_phase + math.pi * 0.33))
            opacity3 = int(155 + 100 * math.sin(self.pulse_phase + math.pi * 0.66))

            # Convert to hex color
            color1 = f"#{opacity1:02x}5c{opacity1:02x}"  # Purple-ish
            color2 = f"#{opacity2:02x}8b{opacity2:02x}"
            color3 = f"#{opacity3:02x}b5{opacity3:02x}"

            # Update wave colors
            self.speaker_canvas.itemconfig(self.wave1, outline=color1)
            self.speaker_canvas.itemconfig(self.wave2, outline=color2)
            self.speaker_canvas.itemconfig(self.wave3, outline=color3)

            # Schedule next frame
            self.after(50, self._animate)

        except Exception:
            # If there's any error (e.g., window closed), stop animation
            self.animation_running = False

    def update_status(self, status_text: str, sub_text: str = ""):
        """Update the status text while overlay is visible"""
        self.status_label.configure(text=status_text)
        if sub_text:
            self.sub_label.configure(text=sub_text)


class QuickInsertOverlay(ctk.CTkToplevel):
    """
    Quick Insert Overlay - shows during quick insert recording.
    This is a simpler version that just shows status without complex animations.
    """

    def __init__(self, parent, settings_manager):
        super().__init__(parent)

        self.settings = settings_manager
        self.position = settings_manager.get_setting("overlay_position", "bottom")
        self.theme = settings_manager.get_setting("overlay_theme", "glass_dark").replace("glass_", "")

        # Window configuration
        self._configure_window()

        # Create UI
        self._create_ui()

        # Animation state
        self.pulse_phase = 0
        self.animation_running = False
        self.start_time = None

    def _configure_window(self):
        """Configure the overlay window"""
        self.width = 400
        self.height = 150

        self.overrideredirect(True)
        self.attributes('-topmost', True)

        try:
            self.attributes('-alpha', 0.92)
        except:
            pass

        self._position_window()
        self.withdraw()

    def _position_window(self):
        """Position the window on screen"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - self.width) // 2

        if self.position == "top":
            y = 50
        elif self.position == "center":
            y = (screen_height - self.height) // 2
        else:
            y = screen_height - self.height - 100

        self.geometry(f"{self.width}x{self.height}+{x}+{y}")

    def _create_ui(self):
        """Create UI elements"""
        is_dark = self.theme == "dark"

        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20,
            fg_color=("#1a1a1a", "#0a0a0a") if is_dark else ("#f0f0f0", "#ffffff"),
            border_width=1,
            border_color=("#3a3a3a", "#2a2a2a") if is_dark else ("#d0d0d0", "#c0c0c0")
        )
        self.main_frame.pack(fill="both", expand=True, padx=2, pady=2)

        # Status frame
        self.status_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent",
            height=30
        )
        self.status_frame.pack(fill="x", padx=20, pady=(15, 5))

        # Recording dot
        self.recording_dot = tk.Canvas(
            self.status_frame,
            width=12,
            height=12,
            bg=("#1a1a1a" if is_dark else "#f0f0f0"),
            highlightthickness=0
        )
        self.recording_dot.pack(side="left", padx=(0, 8))
        self.dot_circle = self.recording_dot.create_oval(2, 2, 10, 10, fill="#ef4444", outline="")

        # Status label
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Recording...",
            font=ctk.CTkFont(size=13, weight="normal"),
            text_color=("#e0e0e0", "#f0f0f0") if is_dark else ("#2a2a2a", "#1a1a1a")
        )
        self.status_label.pack(side="left")

        # Timer
        self.timer_label = ctk.CTkLabel(
            self.status_frame,
            text="0:00",
            font=ctk.CTkFont(size=13, weight="normal"),
            text_color=("#a0a0a0", "#b0b0b0") if is_dark else ("#5a5a5a", "#4a4a4a")
        )
        self.timer_label.pack(side="right")

        # Waveform placeholder
        self.waveform_canvas = tk.Canvas(
            self.main_frame,
            height=60,
            bg=("#1a1a1a" if is_dark else "#f0f0f0"),
            highlightthickness=0
        )
        self.waveform_canvas.pack(fill="both", expand=True, padx=20, pady=(5, 15))

    def show_overlay(self):
        """Show the overlay"""
        import time
        self.start_time = time.time()
        self.deiconify()
        self.lift()
        self.start_animation()
        self._update_timer()

    def hide_overlay(self):
        """Hide the overlay"""
        self.stop_animation()
        self.withdraw()

    def start_animation(self):
        """Start pulsing animation"""
        if not self.animation_running:
            self.animation_running = True
            self._animate()

    def stop_animation(self):
        """Stop animation"""
        self.animation_running = False

    def _animate(self):
        """Animate the recording dot"""
        if not self.animation_running:
            return

        try:
            self.pulse_phase += 0.2
            if self.pulse_phase > 2 * math.pi:
                self.pulse_phase = 0

            opacity = int(155 + 100 * math.sin(self.pulse_phase))
            color = f"#{opacity:02x}44{opacity:02x}"
            self.recording_dot.itemconfig(self.dot_circle, fill=color)

            self.after(50, self._animate)
        except:
            self.animation_running = False

    def _update_timer(self):
        """Update the timer display"""
        if not self.animation_running or not self.start_time:
            return

        try:
            import time
            elapsed = int(time.time() - self.start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.timer_label.configure(text=f"{minutes}:{seconds:02d}")

            self.after(1000, self._update_timer)
        except:
            pass

    def update_status(self, status_text: str):
        """Update status text"""
        self.status_label.configure(text=status_text)
