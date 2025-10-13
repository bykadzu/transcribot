"""
Color Palette and Utilities for WisperFlow Design System

Provides modern purple-glass color palette with utility functions for color manipulation
and WCAG contrast validation.
"""

import logging
from typing import Tuple, Dict
import math

logger = logging.getLogger(__name__)


class ColorPalette:
    """Modern purple-glass color palette with light and dark mode support"""
    
    # Primary purple colors
    PRIMARY = {
        '50': '#faf5ff',
        '100': '#f3e8ff',
        '200': '#e9d5ff',
        '300': '#d8b4fe',
        '400': '#c084fc',
        '500': '#a855f7',
        '600': '#9333ea',
        '700': '#7e22ce',
        '800': '#6b21a8',
        '900': '#581c87',
    }
    
    # Neutral colors for dark mode
    NEUTRAL = {
        '50': '#fafafa',
        '100': '#f5f5f5',
        '200': '#e5e5e5',
        '300': '#d4d4d4',
        '400': '#a3a3a3',
        '500': '#737373',
        '600': '#525252',
        '700': '#404040',
        '800': '#262626',
        '900': '#171717',
    }
    
    # Semantic colors
    SEMANTIC = {
        'success': '#10b981',
        'success_hover': '#059669',
        'warning': '#fbbf24',
        'warning_hover': '#f59e0b',
        'error': '#ef4444',
        'error_hover': '#dc2626',
        'info': '#3b82f6',
        'info_hover': '#2563eb',
    }
    
    # Dark mode theme colors
    DARK_MODE = {
        'background': '#1a1a2e',
        'surface': '#16213e',
        'surface_hover': '#0f3460',
        'text_primary': '#ffffff',
        'text_secondary': '#e0e0e0',
        'text_tertiary': '#a3a3a3',
        'border': '#404040',
        'accent': '#a78bfa',
        'accent_hover': '#8b5cf6',
    }
    
    # Light mode theme colors
    LIGHT_MODE = {
        'background': '#ffffff',
        'surface': '#f5f5f5',
        'surface_hover': '#e5e5e5',
        'text_primary': '#171717',
        'text_secondary': '#404040',
        'text_tertiary': '#737373',
        'border': '#d4d4d4',
        'accent': '#9333ea',
        'accent_hover': '#7e22ce',
    }
    
    # Glassmorphism transparency levels
    TRANSPARENCY = {
        'light': 0.9,    # 90% opaque
        'medium': 0.7,   # 70% opaque
        'heavy': 0.5,    # 50% opaque
    }
    
    @classmethod
    def get_primary(cls, shade: str = '500') -> str:
        """Get primary color by shade"""
        return cls.PRIMARY.get(shade, cls.PRIMARY['500'])
    
    @classmethod
    def get_neutral(cls, shade: str = '500') -> str:
        """Get neutral color by shade"""
        return cls.NEUTRAL.get(shade, cls.NEUTRAL['500'])
    
    @classmethod
    def get_semantic(cls, color_type: str) -> str:
        """Get semantic color (success, warning, error, info)"""
        return cls.SEMANTIC.get(color_type, cls.SEMANTIC['info'])
    
    @classmethod
    def get_theme_color(cls, color_name: str, mode: str = 'dark') -> str:
        """
        Get theme color for specified mode
        
        Args:
            color_name: Color name (e.g., 'background', 'text_primary')
            mode: 'dark' or 'light'
            
        Returns:
            Hex color string
        """
        theme = cls.DARK_MODE if mode == 'dark' else cls.LIGHT_MODE
        return theme.get(color_name, theme['background'])


class ColorUtils:
    """Utility functions for color manipulation and validation"""
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """
        Convert hex color to RGB tuple
        
        Args:
            hex_color: Hex color string (e.g., '#ffffff' or 'ffffff')
            
        Returns:
            Tuple of (r, g, b) values (0-255)
        """
        hex_color = hex_color.lstrip('#')
        
        try:
            if len(hex_color) == 6:
                return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            elif len(hex_color) == 3:
                return tuple(int(c*2, 16) for c in hex_color)
            else:
                logger.warning(f"Invalid hex color: {hex_color}, using white")
                return (255, 255, 255)
        except ValueError as e:
            logger.error(f"Error converting hex to RGB: {e}")
            return (255, 255, 255)
    
    @staticmethod
    def rgb_to_hex(r: int, g: int, b: int) -> str:
        """
        Convert RGB to hex color
        
        Args:
            r: Red value (0-255)
            g: Green value (0-255)
            b: Blue value (0-255)
            
        Returns:
            Hex color string with # prefix
        """
        return f"#{r:02x}{g:02x}{b:02x}"
    
    @staticmethod
    def add_alpha(hex_color: str, alpha: float) -> str:
        """
        Add alpha transparency to hex color
        
        Args:
            hex_color: Hex color string
            alpha: Alpha value (0.0 to 1.0)
            
        Returns:
            Hex color with alpha (8-digit hex)
        """
        hex_color = hex_color.lstrip('#')
        alpha_hex = format(int(alpha * 255), '02x')
        return f"#{hex_color}{alpha_hex}"
    
    @staticmethod
    def blend_colors(color1: str, color2: str, ratio: float = 0.5) -> str:
        """
        Blend two colors together
        
        Args:
            color1: First hex color
            color2: Second hex color
            ratio: Blend ratio (0.0 = all color1, 1.0 = all color2)
            
        Returns:
            Blended hex color
        """
        rgb1 = ColorUtils.hex_to_rgb(color1)
        rgb2 = ColorUtils.hex_to_rgb(color2)
        
        blended = tuple(
            int(rgb1[i] * (1 - ratio) + rgb2[i] * ratio)
            for i in range(3)
        )
        
        return ColorUtils.rgb_to_hex(*blended)
    
    @staticmethod
    def get_luminance(hex_color: str) -> float:
        """
        Calculate relative luminance of a color (WCAG formula)
        
        Args:
            hex_color: Hex color string
            
        Returns:
            Relative luminance (0.0 to 1.0)
        """
        rgb = ColorUtils.hex_to_rgb(hex_color)
        
        # Convert to 0-1 range and apply gamma correction
        rgb_linear = []
        for val in rgb:
            val = val / 255.0
            if val <= 0.03928:
                rgb_linear.append(val / 12.92)
            else:
                rgb_linear.append(((val + 0.055) / 1.055) ** 2.4)
        
        # Calculate luminance using WCAG formula
        luminance = 0.2126 * rgb_linear[0] + 0.7152 * rgb_linear[1] + 0.0722 * rgb_linear[2]
        return luminance
    
    @staticmethod
    def get_contrast_ratio(color1: str, color2: str) -> float:
        """
        Calculate contrast ratio between two colors (WCAG)
        
        Args:
            color1: First hex color
            color2: Second hex color
            
        Returns:
            Contrast ratio (1.0 to 21.0)
        """
        lum1 = ColorUtils.get_luminance(color1)
        lum2 = ColorUtils.get_luminance(color2)
        
        lighter = max(lum1, lum2)
        darker = min(lum1, lum2)
        
        contrast = (lighter + 0.05) / (darker + 0.05)
        return contrast
    
    @staticmethod
    def meets_wcag_aa(foreground: str, background: str, 
                     large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AA contrast requirements
        
        Args:
            foreground: Foreground hex color
            background: Background hex color
            large_text: True if text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AA standards
        """
        contrast = ColorUtils.get_contrast_ratio(foreground, background)
        required_contrast = 3.0 if large_text else 4.5
        
        meets_standard = contrast >= required_contrast
        
        if not meets_standard:
            logger.debug(f"Contrast {contrast:.2f} does not meet WCAG AA "
                        f"(required: {required_contrast})")
        
        return meets_standard
    
    @staticmethod
    def meets_wcag_aaa(foreground: str, background: str,
                      large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AAA contrast requirements
        
        Args:
            foreground: Foreground hex color
            background: Background hex color
            large_text: True if text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AAA standards
        """
        contrast = ColorUtils.get_contrast_ratio(foreground, background)
        required_contrast = 4.5 if large_text else 7.0
        
        return contrast >= required_contrast
    
    @staticmethod
    def lighten(hex_color: str, amount: float = 0.1) -> str:
        """
        Lighten a color by a percentage
        
        Args:
            hex_color: Hex color string
            amount: Amount to lighten (0.0 to 1.0)
            
        Returns:
            Lightened hex color
        """
        rgb = ColorUtils.hex_to_rgb(hex_color)
        lightened = tuple(
            min(255, int(val + (255 - val) * amount))
            for val in rgb
        )
        return ColorUtils.rgb_to_hex(*lightened)
    
    @staticmethod
    def darken(hex_color: str, amount: float = 0.1) -> str:
        """
        Darken a color by a percentage
        
        Args:
            hex_color: Hex color string
            amount: Amount to darken (0.0 to 1.0)
            
        Returns:
            Darkened hex color
        """
        rgb = ColorUtils.hex_to_rgb(hex_color)
        darkened = tuple(
            max(0, int(val * (1 - amount)))
            for val in rgb
        )
        return ColorUtils.rgb_to_hex(*darkened)


# Design constants for spacing, shadows, and borders
class DesignConstants:
    """Core design constants for the design system"""
    
    # Spacing scale (in pixels)
    SPACING = {
        'xs': 4,
        'sm': 8,
        'md': 12,
        'lg': 16,
        'xl': 20,
        'xxl': 24,
        'xxxl': 32,
    }
    
    # Border radius scale (in pixels)
    RADIUS = {
        'sm': 6,
        'md': 10,
        'lg': 14,
        'xl': 20,
        'full': 9999,
    }
    
    # Shadow definitions
    SHADOWS = {
        'sm': {'offset': (0, 1), 'blur': 2, 'color': '#00000020'},
        'md': {'offset': (0, 4), 'blur': 6, 'color': '#00000030'},
        'lg': {'offset': (0, 10), 'blur': 15, 'color': '#00000040'},
        'xl': {'offset': (0, 20), 'blur': 25, 'color': '#00000050'},
    }
    
    @classmethod
    def get_spacing(cls, size: str = 'md') -> int:
        """Get spacing value by size"""
        return cls.SPACING.get(size, cls.SPACING['md'])
    
    @classmethod
    def get_radius(cls, size: str = 'md') -> int:
        """Get border radius by size"""
        return cls.RADIUS.get(size, cls.RADIUS['md'])
    
    @classmethod
    def get_shadow(cls, depth: str = 'md') -> Dict:
        """Get shadow configuration by depth"""
        return cls.SHADOWS.get(depth, cls.SHADOWS['md'])
