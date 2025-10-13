"""
Platform Compatibility Module for WisperFlow Design System

Handles platform-specific adjustments for Windows, macOS, and Linux.
"""

import logging
import platform
import sys
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)


class PlatformInfo:
    """Platform information and detection"""
    
    def __init__(self):
        """Initialize platform detection"""
        self.system = platform.system()
        self.release = platform.release()
        self.version = platform.version()
        self.machine = platform.machine()
        
        # Detect specific platforms
        self.is_windows = self.system == 'Windows'
        self.is_macos = self.system == 'Darwin'
        self.is_linux = self.system == 'Linux'
        
        # Detect Windows version
        if self.is_windows:
            self.windows_version = self._detect_windows_version()
        else:
            self.windows_version = None
        
        # Detect DPI scaling
        self.dpi_scale = self._detect_dpi_scale()
        
        logger.info(f"Platform detected: {self.system} {self.release}")
        logger.info(f"DPI scale: {self.dpi_scale}")
    
    def _detect_windows_version(self) -> Optional[str]:
        """Detect Windows version"""
        try:
            version = sys.getwindowsversion()
            if version.major == 10:
                return "Windows 10/11"
            elif version.major == 6:
                if version.minor == 3:
                    return "Windows 8.1"
                elif version.minor == 2:
                    return "Windows 8"
                elif version.minor == 1:
                    return "Windows 7"
            return f"Windows {version.major}.{version.minor}"
        except:
            return "Unknown"
    
    def _detect_dpi_scale(self) -> float:
        """Detect DPI scaling factor"""
        try:
            if self.is_windows:
                import ctypes
                # Get DPI awareness
                try:
                    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
                except:
                    pass
                
                # Get DPI
                try:
                    hdc = ctypes.windll.user32.GetDC(0)
                    dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
                    ctypes.windll.user32.ReleaseDC(0, hdc)
                    return dpi / 96.0  # 96 DPI is 100% scaling
                except:
                    return 1.0
            else:
                # For macOS and Linux, assume 1.0 (handled by system)
                return 1.0
        except Exception as e:
            logger.warning(f"Could not detect DPI scale: {e}")
            return 1.0
    
    def get_info(self) -> Dict[str, any]:
        """Get platform information dictionary"""
        return {
            'system': self.system,
            'release': self.release,
            'version': self.version,
            'machine': self.machine,
            'is_windows': self.is_windows,
            'is_macos': self.is_macos,
            'is_linux': self.is_linux,
            'windows_version': self.windows_version,
            'dpi_scale': self.dpi_scale
        }


class PlatformCompatibility:
    """Handles platform-specific compatibility adjustments"""
    
    def __init__(self):
        """Initialize platform compatibility"""
        self.platform_info = PlatformInfo()
        logger.info("PlatformCompatibility initialized")
    
    def get_font_family(self, preferred: str = 'Segoe UI') -> str:
        """
        Get appropriate font family for platform
        
        Args:
            preferred: Preferred font family
            
        Returns:
            Font family name appropriate for platform
        """
        if self.platform_info.is_windows:
            # Windows: Segoe UI is standard
            return 'Segoe UI'
        elif self.platform_info.is_macos:
            # macOS: SF Pro or Helvetica Neue
            return 'SF Pro Text'
        elif self.platform_info.is_linux:
            # Linux: Ubuntu, Roboto, or fallback to sans-serif
            return 'Ubuntu'
        else:
            return preferred
    
    def get_monospace_font(self) -> str:
        """Get appropriate monospace font for platform"""
        if self.platform_info.is_windows:
            return 'Consolas'
        elif self.platform_info.is_macos:
            return 'SF Mono'
        elif self.platform_info.is_linux:
            return 'Ubuntu Mono'
        else:
            return 'Courier New'
    
    def supports_transparency(self) -> bool:
        """
        Check if platform supports window transparency
        
        Returns:
            True if transparency is supported
        """
        if self.platform_info.is_windows:
            # Windows 10+ supports transparency well
            return True
        elif self.platform_info.is_macos:
            # macOS supports transparency
            return True
        elif self.platform_info.is_linux:
            # Linux support varies by window manager
            # Assume supported but may need testing
            return True
        return False
    
    def supports_blur(self) -> bool:
        """
        Check if platform supports backdrop blur
        
        Returns:
            True if blur is supported
        """
        if self.platform_info.is_windows:
            # Windows 10+ with Acrylic/Mica effects
            return True
        elif self.platform_info.is_macos:
            # macOS supports blur effects
            return True
        elif self.platform_info.is_linux:
            # Limited support on Linux
            return False
        return False
    
    def get_adjusted_size(self, size: int) -> int:
        """
        Adjust size for DPI scaling
        
        Args:
            size: Original size in pixels
            
        Returns:
            Adjusted size for current DPI
        """
        return int(size * self.platform_info.dpi_scale)
    
    def get_adjusted_font_size(self, size: int) -> int:
        """
        Adjust font size for platform
        
        Args:
            size: Original font size
            
        Returns:
            Adjusted font size
        """
        # On macOS, fonts may need slight adjustment
        if self.platform_info.is_macos:
            return size - 1
        return size
    
    def get_shadow_support(self) -> str:
        """
        Get shadow support level
        
        Returns:
            'full', 'limited', or 'none'
        """
        if self.platform_info.is_windows:
            return 'full'
        elif self.platform_info.is_macos:
            return 'full'
        elif self.platform_info.is_linux:
            return 'limited'
        return 'none'
    
    def get_animation_performance(self) -> str:
        """
        Get expected animation performance
        
        Returns:
            'high', 'medium', or 'low'
        """
        # This is a rough estimate
        if self.platform_info.is_windows:
            return 'high'
        elif self.platform_info.is_macos:
            return 'high'
        elif self.platform_info.is_linux:
            return 'medium'
        return 'medium'
    
    def apply_platform_adjustments(self, config: Dict[str, any]) -> Dict[str, any]:
        """
        Apply platform-specific adjustments to configuration
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Adjusted configuration
        """
        adjusted = config.copy()
        
        # Adjust font
        if 'font_family' in adjusted:
            adjusted['font_family'] = self.get_font_family(adjusted['font_family'])
        
        # Adjust sizes for DPI
        if 'size' in adjusted:
            adjusted['size'] = self.get_adjusted_size(adjusted['size'])
        
        if 'font_size' in adjusted:
            adjusted['font_size'] = self.get_adjusted_font_size(adjusted['font_size'])
        
        # Disable effects if not supported
        if not self.supports_transparency():
            adjusted['transparency'] = False
        
        if not self.supports_blur():
            adjusted['blur'] = False
        
        return adjusted
    
    def log_platform_report(self):
        """Log platform compatibility report"""
        info = self.platform_info.get_info()
        logger.info("Platform Compatibility Report:")
        logger.info(f"  System: {info['system']} {info['release']}")
        logger.info(f"  DPI Scale: {info['dpi_scale']}")
        logger.info(f"  Font: {self.get_font_family()}")
        logger.info(f"  Transparency: {self.supports_transparency()}")
        logger.info(f"  Blur: {self.supports_blur()}")
        logger.info(f"  Shadow Support: {self.get_shadow_support()}")
        logger.info(f"  Animation Performance: {self.get_animation_performance()}")


# Global platform compatibility instance
_platform_compat: Optional[PlatformCompatibility] = None


def get_platform_compatibility() -> PlatformCompatibility:
    """
    Get global platform compatibility instance
    
    Returns:
        PlatformCompatibility instance
    """
    global _platform_compat
    if _platform_compat is None:
        _platform_compat = PlatformCompatibility()
    return _platform_compat
