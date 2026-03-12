"""
HotkeyManager - Global Hotkey Support for WisperFlow Local

Manages global keyboard shortcuts that work across all applications.
"""

import keyboard
import threading
from typing import Callable, Optional, Dict


class HotkeyManager:
    """
    Manages global keyboard hotkeys for WisperFlow Local.

    Provides functionality to:
    - Register global hotkeys that work system-wide
    - Listen for hotkey presses across all applications
    - Trigger recording and window actions from anywhere
    - Handle permission and conflict issues
    """

    def __init__(self, app_instance, settings_manager, logger=None):
        """
        Initialize the HotkeyManager.

        Args:
            app_instance: Reference to main WisperFlowApp instance
            settings_manager: Reference to SettingsManager for preferences
            logger: Optional logger instance for debugging
        """
        self.app = app_instance
        self.settings_manager = settings_manager
        self.logger = logger

        # State
        self.is_listening = False
        self.registered_hotkeys = {}
        self.hotkey_enabled = True
        self.is_hotkey_held = False  # Track if hotkey is held down (for hold mode)
        self.is_quick_insert_held = False  # Track if quick insert hotkey is held
        self.is_voice_held = False  # Track if voice mode hotkey is held
        self.is_tts_held = False  # Track if TTS hotkey is held

        # Debounce timing for smoother hold mode (prevents accidental double-triggers)
        self.hold_debounce_ms = 50  # Milliseconds to wait before registering hold/release
        self.last_tts_press_time = 0
        self.last_tts_release_time = 0
        self.last_voice_press_time = 0
        self.last_voice_release_time = 0
        self.last_quick_insert_press_time = 0
        self.last_quick_insert_release_time = 0
        self.last_record_press_time = 0
        self.last_record_release_time = 0

        # Default hotkeys
        self.default_record_hotkey = "ctrl+shift+r"
        self.default_window_hotkey = "ctrl+shift+w"
        self.default_quick_insert_hotkey = "ctrl+shift+space"
        self.default_quick_insert_shortcut = "F8"  # Terminal-safe shortcut for quick insert

        if self.logger:
            self.logger.info("HotkeyManager initialized")

    def start_listening(self):
        """
        Start listening for global hotkeys.
        Must be called to enable hotkey functionality.
        """
        if self.is_listening:
            if self.logger:
                self.logger.warning("Hotkey listener already running")
            return

        # Check if hotkeys are enabled in settings
        self.hotkey_enabled = self.settings_manager.get_setting('enable_global_hotkey', True)

        if not self.hotkey_enabled:
            if self.logger:
                self.logger.info("Global hotkeys are disabled in settings")
            return

        try:
            # Get configured hotkeys from settings
            record_hotkey = self.settings_manager.get_setting('global_hotkey', self.default_record_hotkey)
            recording_mode = self.settings_manager.get_setting('recording_mode', 'toggle')

            # Register recording hotkey based on mode
            if recording_mode == 'hold':
                # Hold mode: separate press and release handlers
                self.register_hotkey(record_hotkey, self._on_record_press, "Record Press (Hold Mode)")
                # Store the release callback for cleanup
                self.registered_hotkeys[record_hotkey]['release_callback'] = self._on_record_release
                self.registered_hotkeys[record_hotkey]['release_hook'] = keyboard.on_release_key(
                    record_hotkey.split('+')[-1],
                    self._on_record_release
                )
            else:
                # Toggle mode: single toggle handler
                self.register_hotkey(record_hotkey, self._on_record_toggle, "Record Toggle")

            # Register window toggle hotkey (optional)
            # self.register_hotkey(self.default_window_hotkey, self._on_window_toggle, "Window Toggle")

            # Register quick insert hotkey (if enabled)
            quick_insert_enabled = self.settings_manager.get_setting('enable_quick_insert', True)
            if quick_insert_enabled:
                quick_insert_hotkey = self.settings_manager.get_setting('quick_insert_hotkey', self.default_quick_insert_hotkey)
                quick_insert_mode = self.settings_manager.get_setting('quick_insert_mode', 'toggle')

                if quick_insert_mode == 'hold':
                    # Hold mode: separate press and release handlers
                    self.register_hotkey(quick_insert_hotkey, self._on_quick_insert_press, "Quick Insert Press (Hold Mode)")
                    self.registered_hotkeys[quick_insert_hotkey]['release_callback'] = self._on_quick_insert_release
                    self.registered_hotkeys[quick_insert_hotkey]['release_hook'] = keyboard.on_release_key(
                        quick_insert_hotkey.split('+')[-1],
                        self._on_quick_insert_release
                    )
                else:
                    # Toggle mode: single toggle handler
                    self.register_hotkey(quick_insert_hotkey, self._on_quick_insert_toggle, "Quick Insert Toggle")

                if self.logger:
                    self.logger.info(f"Quick Insert hotkey registered: {quick_insert_hotkey} (Mode: {quick_insert_mode})")

                # Also register terminal-safe shortcut (F8 by default)
                # F8 doesn't conflict with any terminal emulator or shell shortcuts
                quick_shortcut = self.settings_manager.get_setting(
                    'quick_insert_shortcut', self.default_quick_insert_shortcut
                )
                if quick_shortcut and quick_shortcut != quick_insert_hotkey:
                    if quick_insert_mode == 'hold':
                        self.register_hotkey(quick_shortcut, self._on_quick_insert_press, "Quick Insert Shortcut Press (Hold)")
                        self.registered_hotkeys[quick_shortcut]['release_callback'] = self._on_quick_insert_release
                        self.registered_hotkeys[quick_shortcut]['release_hook'] = keyboard.on_release_key(
                            quick_shortcut.split('+')[-1],
                            self._on_quick_insert_release
                        )
                    else:
                        self.register_hotkey(quick_shortcut, self._on_quick_insert_toggle, "Quick Insert Shortcut Toggle")

                    if self.logger:
                        self.logger.info(f"Quick Insert shortcut also registered: {quick_shortcut} (terminal-safe)")

            # Register TTS hotkey (if enabled)
            tts_enabled = self.settings_manager.get_setting('enable_tts', False)
            if tts_enabled:
                tts_hotkey = self.settings_manager.get_setting('tts_hotkey', 'ctrl+shift+t')
                tts_mode = self.settings_manager.get_setting('tts_mode', 'press')

                if tts_mode == 'hold':
                    # Hold mode: separate press and release handlers
                    self.register_hotkey(tts_hotkey, self._on_tts_press, "TTS Press (Hold Mode)", suppress=True)
                    self.registered_hotkeys[tts_hotkey]['release_callback'] = self._on_tts_release
                    self.registered_hotkeys[tts_hotkey]['release_hook'] = keyboard.on_release_key(
                        tts_hotkey.split('+')[-1],
                        self._on_tts_release
                    )
                elif tts_mode == 'toggle':
                    # Toggle mode: single toggle handler
                    self.register_hotkey(tts_hotkey, self._on_tts_toggle, "TTS Toggle", suppress=True)
                else:
                    # Press mode (default): single trigger
                    self.register_hotkey(tts_hotkey, self._on_tts_trigger, "TTS Speak Selected Text", suppress=True)

                if self.logger:
                    self.logger.info(f"TTS hotkey registered: {tts_hotkey} (Mode: {tts_mode})")

            # Register Voice Mode hotkey (Push-to-Talk)
            voice_mode_enabled = self.settings_manager.get_setting('enable_voice_mode', False)
            if voice_mode_enabled and getattr(self.app, 'voice_manager', None):
                voice_hotkey = self.settings_manager.get_setting('voice_mode_hotkey', 'ctrl+space')
                # Register press handler
                self.register_hotkey(voice_hotkey, self._on_voice_press, "Voice Mode Press (PTT)")
                # Register release handler
                self.registered_hotkeys[voice_hotkey]['release_callback'] = self._on_voice_release
                self.registered_hotkeys[voice_hotkey]['release_hook'] = keyboard.on_release_key(
                    voice_hotkey.split('+')[-1],
                    self._on_voice_release
                )

                if self.logger:
                    self.logger.info(f"Voice Mode hotkey registered: {voice_hotkey} (Push-to-Talk)")

            self.is_listening = True

            if self.logger:
                self.logger.info(f"Global hotkeys started - Record: {record_hotkey} (Mode: {recording_mode})")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to start hotkey listener: {e}")
                self.logger.info("This may require administrator privileges on Windows")

            # Disable hotkeys if setup fails
            self.hotkey_enabled = False
            self.is_listening = False

    def stop_listening(self):
        """
        Stop listening for global hotkeys and unregister all.
        """
        if not self.is_listening:
            return

        try:
            # Unregister all hotkeys
            for hotkey_str in list(self.registered_hotkeys.keys()):
                self.unregister_hotkey(hotkey_str)

            self.is_listening = False

            if self.logger:
                self.logger.info("Global hotkeys stopped")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping hotkey listener: {e}")

    def register_hotkey(self, hotkey_string: str, callback: Callable, name: str = "", suppress: bool = False):
        """
        Register a global hotkey.

        Args:
            hotkey_string: Hotkey combination (e.g., "ctrl+shift+r")
            callback: Function to call when hotkey is pressed
            name: Optional name for logging
            suppress: If True, prevents OS from processing the hotkey (preserves text selection)
        """
        if not self.hotkey_enabled:
            return

        try:
            # Validate hotkey format
            if not self._validate_hotkey(hotkey_string):
                if self.logger:
                    self.logger.error(f"Invalid hotkey format: {hotkey_string}")
                return

            # Register with keyboard library
            hotkey_handle = keyboard.add_hotkey(hotkey_string, callback, suppress=suppress)

            # Store in registry
            self.registered_hotkeys[hotkey_string] = {
                'handle': hotkey_handle,
                'callback': callback,
                'name': name
            }

            if self.logger:
                log_msg = f"Registered hotkey: {hotkey_string}"
                if name:
                    log_msg += f" ({name})"
                self.logger.info(log_msg)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to register hotkey {hotkey_string}: {e}")

    def unregister_hotkey(self, hotkey_string: str):
        """
        Unregister a global hotkey.

        Args:
            hotkey_string: Hotkey combination to unregister
        """
        try:
            if hotkey_string in self.registered_hotkeys:
                info = self.registered_hotkeys[hotkey_string]
                handle = info.get('handle', hotkey_string)
                keyboard.remove_hotkey(handle)

                release_hook = info.get('release_hook')
                if release_hook is not None:
                    keyboard.unhook(release_hook)
                del self.registered_hotkeys[hotkey_string]

                if self.logger:
                    self.logger.info(f"Unregistered hotkey: {hotkey_string}")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to unregister hotkey {hotkey_string}: {e}")

    def update_hotkey(self, old_hotkey: str, new_hotkey: str, callback: Callable, name: str = "", suppress: bool = False):
        """
        Update an existing hotkey to a new combination.

        Args:
            old_hotkey: Current hotkey to replace
            new_hotkey: New hotkey combination
            callback: Callback function
            name: Optional name for logging
            suppress: If True, prevents OS from processing the hotkey
        """
        # Unregister old
        self.unregister_hotkey(old_hotkey)

        # Register new
        self.register_hotkey(new_hotkey, callback, name, suppress)

    def _validate_hotkey(self, hotkey_string: str) -> bool:
        """
        Validate hotkey format.

        Args:
            hotkey_string: Hotkey to validate

        Returns:
            True if valid, False otherwise
        """
        if not hotkey_string or not isinstance(hotkey_string, str):
            return False

        # Must contain at least one modifier and one key
        parts = hotkey_string.lower().split('+')
        if len(parts) < 2:
            return False

        valid_modifiers = {'ctrl', 'alt', 'shift', 'win', 'cmd'}
        modifiers = [p for p in parts[:-1] if p in valid_modifiers]

        # At least one modifier required
        if not modifiers:
            return False

        return True

    def is_hotkey_available(self, hotkey_string: str) -> tuple[bool, str]:
        """
        Check if a hotkey is available (not already registered).

        Args:
            hotkey_string: Hotkey to check

        Returns:
            Tuple of (is_available, conflict_description)
        """
        # Check if already registered in this app
        if hotkey_string in self.registered_hotkeys:
            conflict_name = self.registered_hotkeys[hotkey_string].get('name', 'Unknown')
            return False, f"Already used by: {conflict_name}"

        # Test if the hotkey can be registered (might be used by system)
        try:
            # Try to temporarily register it
            keyboard.add_hotkey(hotkey_string, lambda: None, suppress=False)
            keyboard.remove_hotkey(hotkey_string)
            return True, "Available"
        except Exception as e:
            return False, f"System conflict: {str(e)}"

    def suggest_available_hotkeys(self, base_key: str = None, feature_name: str = None) -> list[dict]:
        """
        Suggest available hotkey combinations.

        Args:
            base_key: Optional base key to build suggestions around (e.g., 'r', 't', 's')
            feature_name: Optional feature name to extract initial letter from

        Returns:
            List of dictionaries with suggested hotkeys and their availability status
        """
        suggestions = []

        # Determine base key
        if not base_key and feature_name:
            # Extract first letter from feature name
            base_key = feature_name[0].lower()
        elif not base_key:
            base_key = 'x'  # Default fallback

        # Common modifier combinations (ordered by likelihood of being free)
        modifier_combos = [
            ['ctrl', 'shift', 'alt'],      # Triple modifier - rarely used
            ['ctrl', 'alt'],                # Ctrl+Alt
            ['ctrl', 'shift'],              # Ctrl+Shift
            ['alt', 'shift'],               # Alt+Shift
            ['win', 'shift'],               # Win+Shift
            ['win', 'ctrl'],                # Win+Ctrl
            ['win', 'alt'],                 # Win+Alt
            ['win', 'ctrl', 'shift'],       # Win+Ctrl+Shift
        ]

        # Common keys that are often available
        common_keys = [
            base_key,
            't', 'r', 's', 'q', 'w', 'e',  # Common command keys
            'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11', 'f12',  # Function keys
            'space', 'tab',                 # Special keys
            '`', '-', '=', '[', ']',       # Symbol keys
        ]

        # Ensure base_key is first in common_keys if not already
        if base_key in common_keys:
            common_keys.remove(base_key)
        common_keys.insert(0, base_key)

        # Generate suggestions
        for modifiers in modifier_combos:
            for key in common_keys:
                hotkey = '+'.join(modifiers + [key])

                is_available, status = self.is_hotkey_available(hotkey)

                suggestions.append({
                    'hotkey': hotkey,
                    'available': is_available,
                    'status': status,
                    'modifiers': modifiers,
                    'key': key,
                    'complexity': len(modifiers)  # Higher = more complex/harder to press
                })

                # Stop after finding a few available options
                if len([s for s in suggestions if s['available']]) >= 5:
                    break

            if len([s for s in suggestions if s['available']]) >= 5:
                break

        return suggestions

    def get_hotkey_recommendations(self, feature_name: str, preferred_key: str = None) -> dict:
        """
        Get smart hotkey recommendations for a feature.

        Args:
            feature_name: Name of the feature (e.g., "TTS", "Recording", "Quick Insert")
            preferred_key: Optional preferred key to use

        Returns:
            Dictionary with recommended hotkey and alternatives
        """
        # Extract initial letter if no preferred key
        if not preferred_key and feature_name:
            preferred_key = feature_name[0].lower()

        # Get suggestions
        suggestions = self.suggest_available_hotkeys(base_key=preferred_key, feature_name=feature_name)

        # Filter to only available suggestions
        available = [s for s in suggestions if s['available']]

        if not available:
            return {
                'recommended': None,
                'alternatives': [],
                'message': 'No available hotkeys found. You may need to free up existing shortcuts.'
            }

        # Sort by complexity (prefer simpler combinations)
        available.sort(key=lambda x: (x['complexity'], x['hotkey']))

        return {
            'recommended': available[0]['hotkey'],
            'alternatives': [s['hotkey'] for s in available[1:min(5, len(available))]],
            'all_suggestions': available,
            'message': f'Found {len(available)} available hotkey combinations'
        }

    def check_conflicts(self) -> list[dict]:
        """
        Check all registered hotkeys for potential conflicts.

        Returns:
            List of conflict dictionaries
        """
        conflicts = []

        for hotkey, info in self.registered_hotkeys.items():
            # Check if still valid
            is_available, status = self.is_hotkey_available(hotkey)

            if not is_available and "Already used by" not in status:
                conflicts.append({
                    'hotkey': hotkey,
                    'name': info.get('name', 'Unknown'),
                    'conflict': status
                })

        return conflicts

    def get_hotkey_info(self) -> dict:
        """
        Get comprehensive information about hotkey usage.

        Returns:
            Dictionary with hotkey statistics and information
        """
        total_registered = len(self.registered_hotkeys)

        # Group by feature
        by_feature = {}
        for hotkey, info in self.registered_hotkeys.items():
            name = info.get('name', 'Unknown')
            by_feature[name] = hotkey

        return {
            'total_registered': total_registered,
            'is_listening': self.is_listening,
            'is_enabled': self.hotkey_enabled,
            'hotkeys_by_feature': by_feature,
            'conflicts': self.check_conflicts()
        }

    # Hotkey callback handlers

    def _on_record_toggle(self):
        """
        Handle global hotkey for recording toggle.
        This is called from the keyboard library thread.
        """
        try:
            if self.logger:
                self.logger.info("Global hotkey pressed: Record Toggle")

            # Schedule the action on the main UI thread
            # This is crucial because we can't modify UI from background thread
            self.app.after(0, self._handle_record_toggle)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in record toggle hotkey: {e}")

    def _handle_record_toggle(self):
        """
        Handle recording toggle on the main UI thread.
        """
        try:
            # Toggle recording
            self.app.toggle_recording()

            # Show notification
            if self.app.is_recording:
                self.app.tray_manager.show_recording_notification()
            else:
                self.app.tray_manager.show_notification(
                    "Recording Stopped",
                    "Processing transcription..."
                )

            if self.logger:
                action = "started" if self.app.is_recording else "stopped"
                self.logger.info(f"Recording {action} via global hotkey")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error handling record toggle: {e}")

    def _on_record_press(self):
        """
        Handle global hotkey press for hold mode.
        Start recording when key is pressed down.
        """
        try:
            # Debounce: Ignore if pressed too soon after last release or if already held
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_release = current_time - self.last_record_release_time

            # Skip if already held (key repeat events)
            if self.is_hotkey_held:
                return

            if time_since_last_release < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Record press debounced ({time_since_last_release:.0f}ms since release)")
                return

            if self.logger:
                self.logger.info("Global hotkey pressed: Record Press (Hold Mode)")

            # Only start if not already recording
            if not self.app.is_recording:
                self.is_hotkey_held = True
                self.last_record_press_time = current_time
                self.app.after(0, self._handle_record_start)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in record press hotkey: {e}")

    def _on_record_release(self, event=None):
        """
        Handle global hotkey release for hold mode.
        Stop recording when key is released.
        """
        try:
            # Debounce: Ignore if released too soon after last press
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_press = current_time - self.last_record_press_time

            if time_since_last_press < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Record release debounced ({time_since_last_press:.0f}ms since press)")
                return

            # Only stop if we started via this hotkey
            if self.is_hotkey_held and self.app.is_recording:
                if self.logger:
                    self.logger.info("Global hotkey released: Record Release (Hold Mode)")

                self.is_hotkey_held = False
                self.last_record_release_time = current_time
                self.app.after(0, self._handle_record_stop)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in record release hotkey: {e}")

    def _handle_record_start(self):
        """Start recording on the main UI thread (hold mode)."""
        try:
            if not self.app.is_recording:
                self.app.start_recording()
                self.app.tray_manager.show_recording_notification()

                if self.logger:
                    self.logger.info("Recording started via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error starting recording: {e}")

    def _handle_record_stop(self):
        """Stop recording on the main UI thread (hold mode)."""
        try:
            if self.app.is_recording:
                self.app.stop_recording()
                self.app.tray_manager.show_notification(
                    "Recording Stopped",
                    "Processing transcription..."
                )

                if self.logger:
                    self.logger.info("Recording stopped via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping recording: {e}")

    def _on_window_toggle(self):
        """
        Handle global hotkey for window show/hide toggle.
        """
        try:
            if self.logger:
                self.logger.info("Global hotkey pressed: Window Toggle")

            # Schedule on main thread
            self.app.after(0, self.app.tray_manager.toggle_window)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in window toggle hotkey: {e}")

    def is_enabled(self) -> bool:
        """
        Check if global hotkeys are currently enabled.

        Returns:
            True if enabled and listening, False otherwise
        """
        return self.hotkey_enabled and self.is_listening

    def get_registered_hotkeys(self) -> Dict:
        """
        Get all currently registered hotkeys.

        Returns:
            Dictionary of hotkey strings and their info
        """
        return self.registered_hotkeys.copy()

    def reload_hotkeys(self):
        """
        Reload hotkeys from settings.
        Useful when user changes hotkey configuration.
        """
        if not self.is_listening:
            return

        try:
            # Stop current hotkeys
            self.stop_listening()

            # Restart with new settings
            self.start_listening()

            if self.logger:
                self.logger.info("Hotkeys reloaded from settings")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error reloading hotkeys: {e}")

    # Quick Insert hotkey handlers

    def _on_quick_insert_toggle(self):
        """
        Handle global hotkey for quick insert toggle.
        This is called from the keyboard library thread.
        """
        try:
            if self.logger:
                self.logger.info("Global hotkey pressed: Quick Insert Toggle")

            # Schedule the action on the main UI thread
            self.app.after(0, self._handle_quick_insert_toggle)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in quick insert toggle hotkey: {e}")

    def _handle_quick_insert_toggle(self):
        """
        Handle quick insert toggle on the main UI thread.
        """
        try:
            # Check if quick insert manager exists
            if not hasattr(self.app, 'quick_insert_manager'):
                if self.logger:
                    self.logger.error("Quick insert manager not initialized")
                return

            # Toggle quick insert
            if self.app.quick_insert_manager.is_active():
                # Stop quick insert
                self.app.quick_insert_manager.stop_quick_insert()
            else:
                # Start quick insert
                self.app.quick_insert_manager.start_quick_insert()

            if self.logger:
                action = "started" if self.app.quick_insert_manager.is_active() else "stopped"
                self.logger.info(f"Quick insert {action} via global hotkey")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error handling quick insert toggle: {e}")

    def _on_quick_insert_press(self):
        """
        Handle global hotkey press for quick insert hold mode.
        Start quick insert when key is pressed down.
        """
        try:
            # Debounce: Ignore if pressed too soon after last release or if already held
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_release = current_time - self.last_quick_insert_release_time

            # Skip if already held (key repeat events)
            if self.is_quick_insert_held:
                return

            if time_since_last_release < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Quick insert press debounced ({time_since_last_release:.0f}ms since release)")
                return

            if self.logger:
                self.logger.info("Global hotkey pressed: Quick Insert Press (Hold Mode)")

            # Only start if not already holding
            self.is_quick_insert_held = True
            self.last_quick_insert_press_time = current_time
            self.app.after(0, self._handle_quick_insert_start)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in quick insert press hotkey: {e}")

    def _on_quick_insert_release(self, event=None):
        """
        Handle global hotkey release for quick insert hold mode.
        Stop quick insert when key is released.
        """
        try:
            # Debounce: Ignore if released too soon after last press
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_press = current_time - self.last_quick_insert_press_time

            if time_since_last_press < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Quick insert release debounced ({time_since_last_press:.0f}ms since press)")
                return

            # Only stop if we started via this hotkey
            if self.is_quick_insert_held:
                if self.logger:
                    self.logger.info("Global hotkey released: Quick Insert Release (Hold Mode)")

                self.is_quick_insert_held = False
                self.last_quick_insert_release_time = current_time
                self.app.after(0, self._handle_quick_insert_stop)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in quick insert release hotkey: {e}")

    def _handle_quick_insert_start(self):
        """Start quick insert on the main UI thread (hold mode)."""
        try:
            if hasattr(self.app, 'quick_insert_manager'):
                if not self.app.quick_insert_manager.is_active():
                    self.app.quick_insert_manager.start_quick_insert()

                    if self.logger:
                        self.logger.info("Quick insert started via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error starting quick insert: {e}")

    def _handle_quick_insert_stop(self):
        """Stop quick insert on the main UI thread (hold mode)."""
        try:
            if hasattr(self.app, 'quick_insert_manager'):
                if self.app.quick_insert_manager.is_active():
                    self.app.quick_insert_manager.stop_quick_insert()

                    if self.logger:
                        self.logger.info("Quick insert stopped via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping quick insert: {e}")

    def _on_tts_trigger(self):
        """
        Handle global hotkey for TTS (text-to-speech).
        This is called from the keyboard library thread.
        """
        try:
            if self.logger:
                self.logger.info("Global hotkey pressed: TTS Speak Selected Text")

            # Schedule the action on the main UI thread
            self.app.after(0, self._handle_tts_speak)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in TTS hotkey: {e}")

    def _handle_tts_speak(self):
        """
        Handle TTS speak on the main UI thread (press mode).
        """
        try:
            if hasattr(self.app, 'tts_manager'):
                # Show TTS overlay
                if hasattr(self.app, 'tts_overlay'):
                    self.app.tts_overlay.show_overlay("Generating speech...", "Please wait")

                # Callback to show notification and manage overlay
                def tts_callback(success, message):
                    if success:
                        # Update overlay to show playing status
                        if hasattr(self.app, 'tts_overlay'):
                            self.app.tts_overlay.update_status("Playing audio...", "")
                            # Hide overlay after a short delay
                            self.app.after(1500, self.app.tts_overlay.hide_overlay)

                        self.app.tray_manager.show_notification(
                            "Text-to-Speech",
                            "Playing audio..."
                        )
                    else:
                        # Hide overlay on error
                        if hasattr(self.app, 'tts_overlay'):
                            self.app.tts_overlay.hide_overlay()

                        self.app.tray_manager.show_notification(
                            "Text-to-Speech Error",
                            message
                        )

                self.app.tts_manager.speak_selected_text(tts_callback)

                if self.logger:
                    self.logger.info("TTS speak triggered via global hotkey")

        except Exception as e:
            # Hide overlay on exception
            if hasattr(self.app, 'tts_overlay'):
                self.app.tts_overlay.hide_overlay()

            if self.logger:
                self.logger.error(f"Error handling TTS speak: {e}")

    def _on_tts_press(self):
        """
        Handle TTS hotkey press for hold mode.
        Start TTS when key is pressed down.
        """
        try:
            # Debounce: Ignore if pressed too soon after last release
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_release = current_time - self.last_tts_release_time

            if time_since_last_release < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"TTS press debounced ({time_since_last_release:.0f}ms since release)")
                return

            if self.logger:
                self.logger.info("Global hotkey pressed: TTS Press (Hold Mode)")

            # Only start if not already holding
            if not self.is_tts_held:
                self.is_tts_held = True
                self.last_tts_press_time = current_time
                self.app.after(0, self._handle_tts_start)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in TTS press hotkey: {e}")

    def _on_tts_release(self, event=None):
        """
        Handle TTS hotkey release for hold mode.
        Stop TTS when key is released.
        """
        try:
            # Debounce: Ignore if released too soon after last press
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_press = current_time - self.last_tts_press_time

            if time_since_last_press < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"TTS release debounced ({time_since_last_press:.0f}ms since press)")
                return

            if self.logger:
                self.logger.info("Global hotkey released: TTS Release (Hold Mode)")

            # Only stop if we started via this hotkey
            if self.is_tts_held:
                self.is_tts_held = False
                self.last_tts_release_time = current_time
                self.app.after(0, self._handle_tts_stop)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in TTS release hotkey: {e}")

    def _on_tts_toggle(self):
        """
        Handle TTS hotkey for toggle mode.
        Toggle TTS playback on/off.
        """
        try:
            if self.logger:
                self.logger.info("Global hotkey pressed: TTS Toggle")

            # Schedule the action on the main UI thread
            self.app.after(0, self._handle_tts_toggle_action)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in TTS toggle hotkey: {e}")

    def _handle_tts_start(self):
        """Start TTS on the main UI thread (hold mode)."""
        try:
            if hasattr(self.app, 'tts_manager'):
                # Show TTS overlay
                if hasattr(self.app, 'tts_overlay'):
                    self.app.tts_overlay.show_overlay("Generating speech...", "Hold to continue")

                # Callback to show notification and manage overlay
                def tts_callback(success, message):
                    if success:
                        # Update overlay to show playing status
                        if hasattr(self.app, 'tts_overlay'):
                            self.app.tts_overlay.update_status("Playing audio...", "Release to stop")
                    else:
                        # Hide overlay on error
                        if hasattr(self.app, 'tts_overlay'):
                            self.app.tts_overlay.hide_overlay()

                        self.app.tray_manager.show_notification(
                            "Text-to-Speech Error",
                            message
                        )

                self.app.tts_manager.speak_selected_text(tts_callback)

                if self.logger:
                    self.logger.info("TTS started via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error starting TTS: {e}")

    def _handle_tts_stop(self):
        """Stop TTS on the main UI thread (hold mode)."""
        try:
            if hasattr(self.app, 'tts_manager'):
                self.app.tts_manager.stop_audio()

                # Hide overlay
                if hasattr(self.app, 'tts_overlay'):
                    self.app.tts_overlay.hide_overlay()

                if self.logger:
                    self.logger.info("TTS stopped via global hotkey (hold mode)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping TTS: {e}")

    def _handle_tts_toggle_action(self):
        """Handle TTS toggle on the main UI thread."""
        try:
            if hasattr(self.app, 'tts_manager'):
                # Check if TTS is currently playing
                if self.app.tts_manager.is_playing:
                    # Stop playback
                    self.app.tts_manager.stop_audio()

                    # Hide overlay
                    if hasattr(self.app, 'tts_overlay'):
                        self.app.tts_overlay.hide_overlay()

                    if self.logger:
                        self.logger.info("TTS stopped via toggle")
                else:
                    # Start TTS
                    if hasattr(self.app, 'tts_overlay'):
                        self.app.tts_overlay.show_overlay("Generating speech...", "Press again to stop")

                    def tts_callback(success, message):
                        if success:
                            if hasattr(self.app, 'tts_overlay'):
                                self.app.tts_overlay.update_status("Playing audio...", "Press again to stop")
                        else:
                            if hasattr(self.app, 'tts_overlay'):
                                self.app.tts_overlay.hide_overlay()

                            self.app.tray_manager.show_notification(
                                "Text-to-Speech Error",
                                message
                            )

                    self.app.tts_manager.speak_selected_text(tts_callback)

                    if self.logger:
                        self.logger.info("TTS started via toggle")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error handling TTS toggle: {e}")

    # Voice Mode hotkey handlers

    def _on_voice_press(self):
        """
        Handle global hotkey press for voice mode (PTT).
        Start listening when key is pressed down.
        """
        try:
            # Debounce: Ignore if pressed too soon after last release
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_release = current_time - self.last_voice_release_time

            if time_since_last_release < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Voice press debounced ({time_since_last_release:.0f}ms since release)")
                return

            if self.logger:
                self.logger.info("Global hotkey pressed: Voice Mode Press (PTT)")

            # Only start if not already holding and voice mode is active
            if not self.is_voice_held:
                self.is_voice_held = True
                self.last_voice_press_time = current_time
                self.app.after(0, self._handle_voice_start)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in voice mode press hotkey: {e}")

    def _on_voice_release(self, event=None):
        """
        Handle global hotkey release for voice mode (PTT).
        Stop listening when key is released.
        """
        try:
            # Debounce: Ignore if released too soon after last press
            import time
            current_time = time.time() * 1000  # Convert to milliseconds
            time_since_last_press = current_time - self.last_voice_press_time

            if time_since_last_press < self.hold_debounce_ms:
                if self.logger:
                    self.logger.debug(f"Voice release debounced ({time_since_last_press:.0f}ms since press)")
                return

            if self.logger:
                self.logger.info("Global hotkey released: Voice Mode Release (PTT)")

            # Only stop if we started via this hotkey
            if self.is_voice_held:
                self.is_voice_held = False
                self.last_voice_release_time = current_time
                self.app.after(0, self._handle_voice_stop)

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error in voice mode release hotkey: {e}")

    def _handle_voice_start(self):
        """Start voice listening on the main UI thread (PTT mode)."""
        try:
            if hasattr(self.app, 'on_voice_hotkey_press'):
                self.app.on_voice_hotkey_press()

                if self.logger:
                    self.logger.info("Voice mode listening started via global hotkey (PTT)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error starting voice mode: {e}")

    def _handle_voice_stop(self):
        """Stop voice listening on the main UI thread (PTT mode)."""
        try:
            if hasattr(self.app, 'on_voice_hotkey_release'):
                self.app.on_voice_hotkey_release()

                if self.logger:
                    self.logger.info("Voice mode listening stopped via global hotkey (PTT)")

        except Exception as e:
            if self.logger:
                self.logger.error(f"Error stopping voice mode: {e}")
