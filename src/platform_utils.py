"""
Platform Utilities for WisperFlow Local
Handles platform-specific functionality and compatibility
"""

import sys
import os
import platform


def get_platform():
    """
    Get the current platform.
    
    Returns:
        str: 'windows', 'macos', or 'linux'
    """
    system = platform.system().lower()
    if system == 'darwin':
        return 'macos'
    elif system == 'windows':
        return 'windows'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'


def is_macos():
    """Check if running on macOS."""
    return get_platform() == 'macos'


def is_windows():
    """Check if running on Windows."""
    return get_platform() == 'windows'


def is_linux():
    """Check if running on Linux."""
    return get_platform() == 'linux'


def get_app_data_dir():
    """
    Get the appropriate application data directory for the platform.
    
    Returns:
        str: Path to application data directory
    """
    platform_name = get_platform()
    
    if platform_name == 'macos':
        # macOS: ~/Library/Application Support/WisperFlow
        home = os.path.expanduser('~')
        return os.path.join(home, 'Library', 'Application Support', 'WisperFlow')
    elif platform_name == 'windows':
        # Windows: %APPDATA%/WisperFlow
        appdata = os.environ.get('APPDATA', os.path.expanduser('~'))
        return os.path.join(appdata, 'WisperFlow')
    else:
        # Linux: ~/.config/wisperflow
        home = os.path.expanduser('~')
        return os.path.join(home, '.config', 'wisperflow')


def get_temp_dir():
    """
    Get the appropriate temporary directory for the platform.
    
    Returns:
        str: Path to temporary directory
    """
    import tempfile
    return tempfile.gettempdir()


def get_default_audio_device():
    """
    Get the default audio device name for the platform.
    
    Returns:
        str: Default device name
    """
    platform_name = get_platform()
    
    if platform_name == 'macos':
        return 'Built-in Microphone'
    elif platform_name == 'windows':
        return 'Default'
    else:
        return 'default'


def requires_admin_for_hotkeys():
    """
    Check if the platform requires administrator privileges for global hotkeys.
    
    Returns:
        bool: True if admin privileges are required
    """
    # Windows typically requires admin for global hotkeys
    # macOS requires accessibility permissions
    # Linux varies by distribution
    return is_windows()


def get_hotkey_permission_message():
    """
    Get platform-specific message about hotkey permissions.
    
    Returns:
        str: Permission message for the platform
    """
    platform_name = get_platform()
    
    if platform_name == 'macos':
        return (
            "Global hotkeys require accessibility permissions.\n"
            "Go to System Preferences → Security & Privacy → Privacy → Accessibility\n"
            "and add WisperFlow to the list of allowed applications."
        )
    elif platform_name == 'windows':
        return (
            "Global hotkeys may require administrator privileges.\n"
            "Try running WisperFlow as administrator if hotkeys don't work."
        )
    else:
        return (
            "Global hotkeys may require special permissions on your system.\n"
            "Check your distribution's documentation for input event access."
        )


def get_notification_support():
    """
    Check if the platform supports system notifications.
    
    Returns:
        bool: True if notifications are supported
    """
    # Most modern platforms support notifications
    return True


def get_tray_icon_size():
    """
    Get the recommended tray icon size for the platform.
    
    Returns:
        tuple: (width, height) in pixels
    """
    platform_name = get_platform()
    
    if platform_name == 'macos':
        # macOS menu bar icons are typically 22x22 at 1x scale
        return (22, 22)
    elif platform_name == 'windows':
        # Windows system tray icons are typically 16x16 or 32x32
        return (32, 32)
    else:
        # Linux varies, but 24x24 is common
        return (24, 24)


def get_file_associations():
    """
    Get platform-specific file associations for audio files.
    
    Returns:
        dict: File type associations
    """
    platform_name = get_platform()
    
    base_types = {
        '.wav': 'audio/wav',
        '.mp3': 'audio/mpeg',
        '.m4a': 'audio/mp4',
        '.flac': 'audio/flac',
        '.ogg': 'audio/ogg',
        '.aac': 'audio/aac'
    }
    
    if platform_name == 'macos':
        # macOS uses UTI (Uniform Type Identifiers)
        base_types.update({
            '.wav': 'com.microsoft.waveform-audio',
            '.mp3': 'public.mp3',
            '.m4a': 'com.apple.m4a-audio',
            '.flac': 'org.xiph.flac',
            '.ogg': 'org.xiph.ogg-audio'
        })
    
    return base_types


def setup_macos_permissions():
    """
    Setup macOS-specific permissions and configurations.
    This function should be called during app initialization on macOS.
    """
    if not is_macos():
        return
    
    # Check for microphone permissions
    try:
        import subprocess
        
        # Check microphone access (this will trigger permission dialog if needed)
        result = subprocess.run([
            'osascript', '-e',
            'tell application "System Events" to get microphone access'
        ], capture_output=True, text=True, timeout=5)
        
        print("macOS microphone permission check completed")
        
    except Exception as e:
        print(f"Could not check macOS microphone permissions: {e}")


def get_platform_specific_settings():
    """
    Get platform-specific default settings.
    
    Returns:
        dict: Platform-specific settings
    """
    platform_name = get_platform()
    
    settings = {}
    
    if platform_name == 'macos':
        settings.update({
            'audio_device': 'Built-in Microphone',
            'sample_rate': 44100,  # macOS prefers 44.1kHz
            'global_hotkey': 'cmd+shift+r',  # Use Cmd instead of Ctrl on macOS
            'minimize_to_tray': False,  # macOS apps typically don't minimize to tray
            'start_minimized': False,
        })
    elif platform_name == 'windows':
        settings.update({
            'audio_device': 'Default',
            'sample_rate': 16000,
            'global_hotkey': 'ctrl+shift+r',
            'minimize_to_tray': True,
            'start_minimized': False,
        })
    else:  # Linux
        settings.update({
            'audio_device': 'default',
            'sample_rate': 16000,
            'global_hotkey': 'ctrl+shift+r',
            'minimize_to_tray': True,
            'start_minimized': False,
        })
    
    return settings


def get_build_info():
    """
    Get platform-specific build information.
    
    Returns:
        dict: Build information
    """
    return {
        'platform': get_platform(),
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version(),
    }


def print_platform_info():
    """Print platform information for debugging."""
    info = get_build_info()
    print("Platform Information:")
    for key, value in info.items():
        print(f"  {key}: {value}")