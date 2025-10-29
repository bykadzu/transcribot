"""
Quick Insert Manager - Handles global shortcut text insertion workflow
Manages the flow: capture focus → record → transcribe → insert text
"""

import sys
import time
import logging
import threading
from typing import Optional, Callable
import keyboard
import pyperclip

# Platform-specific imports
if sys.platform == "win32":
    try:
        import win32gui
        import win32con
        import win32process
        import win32clipboard
        HAS_WIN32 = True
    except ImportError:
        HAS_WIN32 = False
        logging.warning("win32gui not available - window focus tracking disabled")
elif sys.platform == "darwin":
    try:
        from AppKit import NSWorkspace
        HAS_APPKIT = True
    except ImportError:
        HAS_APPKIT = False
        logging.warning("AppKit not available - window focus tracking disabled")
else:
    # Linux - could use xdotool or wmctrl
    HAS_WIN32 = False
    HAS_APPKIT = False


class QuickInsertManager:
    """
    Manages the quick insert recording workflow:
    1. Capture currently focused window
    2. Show recording overlay
    3. Record audio
    4. Transcribe audio
    5. Return focus to original window
    6. Insert transcribed text
    """

    def __init__(self, app, settings_manager, audio_recorder, transcription_engine, overlay_manager):
        """
        Initialize the quick insert manager

        Args:
            app: Main application instance
            settings_manager: Settings manager instance
            audio_recorder: Audio recorder instance
            transcription_engine: Transcription engine instance
            overlay_manager: Recording overlay manager instance
        """
        self.app = app
        self.settings = settings_manager
        self.audio_recorder = audio_recorder
        self.transcription_engine = transcription_engine
        self.overlay = overlay_manager

        self.is_recording = False
        self.focused_window = None
        self.focused_window_title = None
        self.transcription_result = None

        # Audio data buffer for visualization
        self.audio_buffer = []

        self.logger = logging.getLogger(__name__)

    def _get_clipboard_text(self) -> Optional[str]:
        """
        Get text from clipboard with platform-specific handling.
        Windows: Uses win32clipboard API (more reliable)
        Other: Uses pyperclip

        Returns:
            Clipboard text or None
        """
        if sys.platform == "win32" and HAS_WIN32:
            try:
                win32clipboard.OpenClipboard()
                try:
                    if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                        data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                        return data
                    elif win32clipboard.IsClipboardFormatAvailable(win32con.CF_TEXT):
                        data = win32clipboard.GetClipboardData(win32con.CF_TEXT)
                        return data.decode('utf-8', errors='ignore')
                finally:
                    win32clipboard.CloseClipboard()
            except Exception as e:
                self.logger.debug(f"Error reading Windows clipboard: {e}")
        else:
            try:
                return pyperclip.paste()
            except Exception as e:
                self.logger.debug(f"Error reading clipboard: {e}")

        return None

    def _set_clipboard_text(self, text: str):
        """
        Set clipboard text with platform-specific handling.

        Args:
            text: Text to set in clipboard
        """
        if sys.platform == "win32" and HAS_WIN32:
            try:
                win32clipboard.OpenClipboard()
                try:
                    win32clipboard.EmptyClipboard()
                    win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
                finally:
                    win32clipboard.CloseClipboard()
            except Exception as e:
                self.logger.debug(f"Error setting Windows clipboard: {e}")
        else:
            try:
                pyperclip.copy(text)
            except Exception as e:
                self.logger.debug(f"Error setting clipboard: {e}")

    def start_quick_insert(self):
        """Start the quick insert recording process"""
        if self.is_recording:
            self.logger.warning("Quick insert already in progress")
            return False

        try:
            # Capture currently focused window
            self._capture_focused_window()

            # Show overlay
            self.overlay.show()

            # Small delay to ensure overlay is visible
            time.sleep(0.1)

            # Start recording
            success = self._start_recording()

            if success:
                self.is_recording = True
                self.logger.info(f"Quick insert recording started (focused window: {self.focused_window_title})")
                return True
            else:
                self.overlay.hide()
                self.logger.error("Failed to start recording")
                return False

        except Exception as e:
            self.logger.error(f"Error starting quick insert: {e}")
            self.overlay.hide()
            return False

    def stop_quick_insert(self):
        """Stop recording and process transcription"""
        if not self.is_recording:
            self.logger.warning("No quick insert recording in progress")
            return False

        try:
            # Update overlay status
            self.overlay.show_processing()

            # Stop recording
            audio_file = self._stop_recording()

            if not audio_file:
                self.overlay.hide()
                self.is_recording = False
                self.logger.error("Failed to stop recording")
                return False

            # Transcribe in background thread
            threading.Thread(
                target=self._transcribe_and_insert,
                args=(audio_file,),
                daemon=True
            ).start()

            return True

        except Exception as e:
            self.logger.error(f"Error stopping quick insert: {e}")
            self.overlay.hide()
            self.is_recording = False
            return False

    def _capture_focused_window(self):
        """Capture information about the currently focused window"""
        self.focused_window = None
        self.focused_window_title = "Unknown"

        if sys.platform == "win32" and HAS_WIN32:
            try:
                # Get foreground window handle
                hwnd = win32gui.GetForegroundWindow()
                self.focused_window = hwnd
                self.focused_window_title = win32gui.GetWindowText(hwnd)
                self.logger.debug(f"Captured Windows window: {self.focused_window_title}")
            except Exception as e:
                self.logger.error(f"Failed to capture Windows window: {e}")

        elif sys.platform == "darwin" and HAS_APPKIT:
            try:
                # Get active application
                workspace = NSWorkspace.sharedWorkspace()
                active_app = workspace.frontmostApplication()
                self.focused_window_title = active_app.localizedName()
                self.focused_window = active_app
                self.logger.debug(f"Captured macOS window: {self.focused_window_title}")
            except Exception as e:
                self.logger.error(f"Failed to capture macOS window: {e}")

        else:
            self.logger.warning("Window focus tracking not supported on this platform")

    def _start_recording(self) -> bool:
        """Start audio recording"""
        try:
            # Set up audio visualization callback
            self.audio_recorder.visualization_callback = self._on_audio_data

            # Use the audio recorder's start method
            self.audio_recorder.start_recording()

            return True

        except Exception as e:
            self.logger.error(f"Failed to start recording: {e}")
            return False

    def _stop_recording(self) -> Optional[str]:
        """Stop audio recording and return the audio file path"""
        try:
            # Clear visualization callback
            self.audio_recorder.visualization_callback = None

            audio_file = self.audio_recorder.stop_recording()
            return audio_file

        except Exception as e:
            self.logger.error(f"Failed to stop recording: {e}")
            return None

    def _on_audio_data(self, audio_chunk):
        """
        Callback for real-time audio data from the recorder.
        Updates the overlay waveform visualization.

        Args:
            audio_chunk: Audio data chunk (numpy array)
        """
        try:
            # Update overlay with audio data (thread-safe via overlay's methods)
            if self.overlay:
                self.overlay.update_audio(audio_chunk)
        except Exception as e:
            self.logger.error(f"Error updating audio visualization: {e}")

    def _transcribe_and_insert(self, audio_file: str):
        """
        Transcribe audio and insert text into the original window

        Args:
            audio_file: Path to the recorded audio file
        """
        try:
            # Transcribe audio
            self.logger.info(f"Transcribing audio file: {audio_file}")

            result = self.transcription_engine.transcribe(
                audio_file,
                use_vad=self.settings.get_setting("use_vad", False)
            )

            if result and "text" in result:
                text = result["text"].strip()
                self.transcription_result = text

                if text:
                    self.logger.info(f"Transcription result: {text}")

                    # Hide overlay
                    self.overlay.hide()

                    # Small delay before inserting text
                    time.sleep(0.3)

                    # Insert text into original window
                    success = self._insert_text(text)

                    if success:
                        self.logger.info("Text inserted successfully")
                    else:
                        self.logger.error("Failed to insert text")
                        # Fallback: copy to clipboard
                        self._copy_to_clipboard(text)
                        self.logger.info("Text copied to clipboard as fallback")

                else:
                    self.logger.warning("Transcription returned empty text")
                    self.overlay.show_error("No speech detected")
                    time.sleep(2)
                    self.overlay.hide()

            else:
                self.logger.error("Transcription failed")
                self.overlay.show_error("Transcription failed")
                time.sleep(2)
                self.overlay.hide()

        except Exception as e:
            self.logger.error(f"Error during transcription: {e}")
            self.overlay.show_error("Processing error")
            time.sleep(2)
            self.overlay.hide()

        finally:
            self.is_recording = False

    def _insert_text(self, text: str) -> bool:
        """
        Insert text into the previously focused window

        Args:
            text: Text to insert

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get insertion method from settings
            insert_method = self.settings.get_setting("quick_insert_method", "type")

            if insert_method == "type":
                # Use keyboard library to simulate typing
                return self._type_text(text)
            else:
                # Use clipboard + paste
                return self._paste_text(text)

        except Exception as e:
            self.logger.error(f"Error inserting text: {e}")
            return False

    def _type_text(self, text: str) -> bool:
        """
        Type text using keyboard simulation

        Args:
            text: Text to type

        Returns:
            True if successful, False otherwise
        """
        try:
            # Try to restore focus to original window first
            self._restore_focus()

            # Small delay to ensure window is focused
            time.sleep(0.2)

            # Type the text
            # Note: keyboard.write() may have issues with special characters
            # We'll use a careful approach
            keyboard.write(text, delay=0.01)

            return True

        except Exception as e:
            self.logger.error(f"Error typing text: {e}")
            return False

    def _paste_text(self, text: str) -> bool:
        """
        Paste text using clipboard with preservation of original clipboard content.

        This method:
        1. Saves the original clipboard content
        2. Copies the transcription to clipboard
        3. Pastes it into the focused window
        4. Restores the original clipboard content in background (dynamic delay)

        The restoration delay is calculated based on text length to ensure paste completes:
        - Minimum 5 seconds (safe for most pastes)
        - Additional time for very long text (1ms per character)

        Args:
            text: Text to paste

        Returns:
            True if successful, False otherwise
        """
        try:
            # Save original clipboard content
            original_clipboard = self._get_clipboard_text()
            self.logger.debug(f"Saved original clipboard ({len(original_clipboard) if original_clipboard else 0} chars)")

            # Copy transcription to clipboard
            self._set_clipboard_text(text)
            self.logger.debug(f"Copied transcription to clipboard ({len(text)} chars)")

            # Try to restore focus to original window
            self._restore_focus()

            # Small delay to ensure window focus and clipboard is ready
            time.sleep(0.2)

            # Simulate Ctrl+V to paste
            keyboard.press_and_release('ctrl+v')

            # Calculate dynamic delay for clipboard restoration based on text length
            base_delay = 0.5  # Base delay in seconds
            char_delay = 0.001  # 1ms per character for very long text
            dynamic_delay = base_delay + (len(text) * char_delay)
            min_delay = 5.0  # Minimum 5 seconds as suggested
            restoration_delay = max(dynamic_delay, min_delay)

            self.logger.debug(f"Scheduling clipboard restoration in {restoration_delay:.2f}s (text length: {len(text)} chars)")

            # Restore clipboard in background thread after calculated delay
            def restore_clipboard_delayed():
                try:
                    time.sleep(restoration_delay)
                    if original_clipboard:
                        self._set_clipboard_text(original_clipboard)
                        self.logger.debug("Restored original clipboard in background")
                    else:
                        # Clear clipboard if there was nothing originally
                        self._set_clipboard_text("")
                        self.logger.debug("Cleared clipboard in background (was empty)")
                except Exception as e:
                    self.logger.error(f"Error restoring clipboard in background: {e}")

            # Start background restoration thread
            threading.Thread(target=restore_clipboard_delayed, daemon=True).start()

            return True

        except Exception as e:
            self.logger.error(f"Error pasting text: {e}")
            # Try to restore clipboard immediately on error
            try:
                if original_clipboard:
                    self._set_clipboard_text(original_clipboard)
            except:
                pass
            return False

    def _copy_to_clipboard(self, text: str):
        """
        Copy text to clipboard (used as fallback when insertion fails)

        Args:
            text: Text to copy
        """
        try:
            self._set_clipboard_text(text)
        except Exception as e:
            self.logger.error(f"Error copying to clipboard: {e}")

    def _restore_focus(self):
        """Attempt to restore focus to the original window"""
        if not self.focused_window:
            return

        try:
            if sys.platform == "win32" and HAS_WIN32:
                # Windows: Set foreground window
                win32gui.SetForegroundWindow(self.focused_window)
                self.logger.debug(f"Restored focus to: {self.focused_window_title}")

            elif sys.platform == "darwin" and HAS_APPKIT:
                # macOS: Activate application
                if self.focused_window:
                    self.focused_window.activateWithOptions_(1)  # NSApplicationActivateIgnoringOtherApps
                    self.logger.debug(f"Restored focus to: {self.focused_window_title}")

        except Exception as e:
            self.logger.error(f"Error restoring focus: {e}")

    def update_audio_visualization(self, audio_chunk):
        """
        Update the overlay with new audio data for visualization

        Args:
            audio_chunk: Audio data chunk (numpy array)
        """
        if self.is_recording and self.overlay:
            try:
                self.overlay.update_audio(audio_chunk)
            except Exception as e:
                self.logger.error(f"Error updating audio visualization: {e}")

    def is_active(self) -> bool:
        """Check if quick insert is currently active"""
        return self.is_recording

    def get_last_transcription(self) -> Optional[str]:
        """Get the last transcription result"""
        return self.transcription_result

    def cleanup(self):
        """Cleanup resources"""
        if self.is_recording:
            try:
                self.stop_quick_insert()
            except:
                pass

        if self.overlay:
            try:
                self.overlay.hide()
            except:
                pass
