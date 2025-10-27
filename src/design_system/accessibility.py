"""
Accessibility Utilities for WisperFlow Design System

Provides tools to verify and improve accessibility compliance.
"""

import logging
from typing import Tuple, Dict, List
import math

logger = logging.getLogger(__name__)


class AccessibilityChecker:
    """Checks accessibility compliance for UI elements"""
    
    # WCAG AA contrast ratio requirements
    WCAG_AA_NORMAL_TEXT = 4.5
    WCAG_AA_LARGE_TEXT = 3.0
    WCAG_AAA_NORMAL_TEXT = 7.0
    WCAG_AAA_LARGE_TEXT = 4.5
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """
        Convert hex color to RGB tuple
        
        Args:
            hex_color: Hex color string (e.g., '#ffffff')
            
        Returns:
            RGB tuple (r, g, b)
        """
        hex_color = hex_color.lstrip('#')
        
        # Handle 3-digit hex colors
        if len(hex_color) == 3:
            hex_color = ''.join([c*2 for c in hex_color])
        
        try:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        except ValueError:
            logger.error(f"Invalid hex color: {hex_color}")
            return (0, 0, 0)
    
    @staticmethod
    def rgb_to_relative_luminance(rgb: Tuple[int, int, int]) -> float:
        """
        Calculate relative luminance of RGB color
        
        Args:
            rgb: RGB tuple (r, g, b)
            
        Returns:
            Relative luminance (0.0 to 1.0)
        """
        # Convert to 0-1 range
        r, g, b = [x / 255.0 for x in rgb]
        
        # Apply gamma correction
        def gamma_correct(channel):
            if channel <= 0.03928:
                return channel / 12.92
            return math.pow((channel + 0.055) / 1.055, 2.4)
        
        r = gamma_correct(r)
        g = gamma_correct(g)
        b = gamma_correct(b)
        
        # Calculate luminance
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    
    @staticmethod
    def calculate_contrast_ratio(color1: str, color2: str) -> float:
        """
        Calculate contrast ratio between two colors
        
        Args:
            color1: First color (hex)
            color2: Second color (hex)
            
        Returns:
            Contrast ratio (1.0 to 21.0)
        """
        # Convert to RGB
        rgb1 = AccessibilityChecker.hex_to_rgb(color1)
        rgb2 = AccessibilityChecker.hex_to_rgb(color2)
        
        # Calculate luminance
        l1 = AccessibilityChecker.rgb_to_relative_luminance(rgb1)
        l2 = AccessibilityChecker.rgb_to_relative_luminance(rgb2)
        
        # Calculate contrast ratio
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    @staticmethod
    def meets_wcag_aa(foreground: str, background: str, 
                     large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AA standards
        
        Args:
            foreground: Foreground color (hex)
            background: Background color (hex)
            large_text: True if text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AA standards
        """
        ratio = AccessibilityChecker.calculate_contrast_ratio(foreground, background)
        threshold = (AccessibilityChecker.WCAG_AA_LARGE_TEXT if large_text 
                    else AccessibilityChecker.WCAG_AA_NORMAL_TEXT)
        
        return ratio >= threshold
    
    @staticmethod
    def meets_wcag_aaa(foreground: str, background: str,
                      large_text: bool = False) -> bool:
        """
        Check if color combination meets WCAG AAA standards
        
        Args:
            foreground: Foreground color (hex)
            background: Background color (hex)
            large_text: True if text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if meets WCAG AAA standards
        """
        ratio = AccessibilityChecker.calculate_contrast_ratio(foreground, background)
        threshold = (AccessibilityChecker.WCAG_AAA_LARGE_TEXT if large_text
                    else AccessibilityChecker.WCAG_AAA_NORMAL_TEXT)
        
        return ratio >= threshold
    
    @staticmethod
    def get_contrast_report(foreground: str, background: str) -> Dict[str, any]:
        """
        Get detailed contrast report for color combination
        
        Args:
            foreground: Foreground color (hex)
            background: Background color (hex)
            
        Returns:
            Dictionary with contrast information
        """
        ratio = AccessibilityChecker.calculate_contrast_ratio(foreground, background)
        
        return {
            'contrast_ratio': round(ratio, 2),
            'wcag_aa_normal': ratio >= AccessibilityChecker.WCAG_AA_NORMAL_TEXT,
            'wcag_aa_large': ratio >= AccessibilityChecker.WCAG_AA_LARGE_TEXT,
            'wcag_aaa_normal': ratio >= AccessibilityChecker.WCAG_AAA_NORMAL_TEXT,
            'wcag_aaa_large': ratio >= AccessibilityChecker.WCAG_AAA_LARGE_TEXT,
            'rating': AccessibilityChecker._get_rating(ratio)
        }
    
    @staticmethod
    def _get_rating(ratio: float) -> str:
        """Get human-readable rating for contrast ratio"""
        if ratio >= AccessibilityChecker.WCAG_AAA_NORMAL_TEXT:
            return "Excellent (AAA)"
        elif ratio >= AccessibilityChecker.WCAG_AA_NORMAL_TEXT:
            return "Good (AA)"
        elif ratio >= AccessibilityChecker.WCAG_AA_LARGE_TEXT:
            return "Fair (AA Large Text Only)"
        else:
            return "Poor (Fails WCAG)"
    
    @staticmethod
    def verify_theme_colors(theme_colors: Dict[str, str]) -> List[Dict[str, any]]:
        """
        Verify all color combinations in a theme
        
        Args:
            theme_colors: Dictionary of theme colors
            
        Returns:
            List of contrast reports for common combinations
        """
        reports = []
        
        # Common text/background combinations to check
        combinations = [
            ('text_primary', 'background', 'Primary text on background'),
            ('text_secondary', 'background', 'Secondary text on background'),
            ('text_primary', 'surface', 'Primary text on surface'),
            ('primary', 'background', 'Primary color on background'),
            ('accent', 'background', 'Accent color on background'),
        ]
        
        for fg_key, bg_key, description in combinations:
            if fg_key in theme_colors and bg_key in theme_colors:
                fg = theme_colors[fg_key]
                bg = theme_colors[bg_key]
                
                report = AccessibilityChecker.get_contrast_report(fg, bg)
                report['description'] = description
                report['foreground'] = fg
                report['background'] = bg
                reports.append(report)
        
        return reports
    
    @staticmethod
    def log_theme_accessibility(theme_name: str, theme_colors: Dict[str, str]):
        """
        Log accessibility report for a theme
        
        Args:
            theme_name: Name of the theme
            theme_colors: Dictionary of theme colors
        """
        logger.info(f"Accessibility Report for '{theme_name}' theme:")
        reports = AccessibilityChecker.verify_theme_colors(theme_colors)
        
        for report in reports:
            status = "✓" if report['wcag_aa_normal'] else "✗"
            logger.info(
                f"  {status} {report['description']}: "
                f"{report['contrast_ratio']}:1 ({report['rating']})"
            )
    
    @staticmethod
    def suggest_accessible_color(target_color: str, background: str,
                                 target_ratio: float = 4.5) -> str:
        """
        Suggest an accessible version of a color
        
        Args:
            target_color: Color to adjust (hex)
            background: Background color (hex)
            target_ratio: Target contrast ratio
            
        Returns:
            Adjusted color (hex) that meets target ratio
        """
        # This is a simplified implementation
        # A full implementation would use iterative adjustment
        
        current_ratio = AccessibilityChecker.calculate_contrast_ratio(
            target_color, background
        )
        
        if current_ratio >= target_ratio:
            return target_color
        
        # Convert to RGB
        rgb = list(AccessibilityChecker.hex_to_rgb(target_color))
        bg_rgb = AccessibilityChecker.hex_to_rgb(background)
        bg_luminance = AccessibilityChecker.rgb_to_relative_luminance(bg_rgb)
        
        # Determine if we need to lighten or darken
        if bg_luminance > 0.5:
            # Light background, darken the color
            adjustment = -10
        else:
            # Dark background, lighten the color
            adjustment = 10
        
        # Iteratively adjust until we meet the target
        max_iterations = 25
        for _ in range(max_iterations):
            # Adjust RGB values
            rgb = [max(0, min(255, c + adjustment)) for c in rgb]
            
            # Convert back to hex
            adjusted_hex = '#{:02x}{:02x}{:02x}'.format(*rgb)
            
            # Check ratio
            new_ratio = AccessibilityChecker.calculate_contrast_ratio(
                adjusted_hex, background
            )
            
            if new_ratio >= target_ratio:
                return adjusted_hex
        
        # Return best effort
        return '#{:02x}{:02x}{:02x}'.format(*rgb)


class KeyboardNavigationHelper:
    """Helper for keyboard navigation accessibility"""
    
    @staticmethod
    def setup_tab_order(widgets: List) -> None:
        """
        Setup tab order for widgets
        
        Args:
            widgets: List of widgets in desired tab order
        """
        for i, widget in enumerate(widgets):
            try:
                # Set tab order using lift (brings widget to front in stacking order)
                if hasattr(widget, 'lift'):
                    widget.lift()
            except Exception as e:
                logger.error(f"Error setting tab order for widget {i}: {e}")
    
    @staticmethod
    def add_keyboard_shortcuts(widget, shortcuts: Dict[str, callable]) -> None:
        """
        Add keyboard shortcuts to a widget
        
        Args:
            widget: Widget to add shortcuts to
            shortcuts: Dictionary mapping key sequences to callbacks
        """
        for key_sequence, callback in shortcuts.items():
            try:
                widget.bind(key_sequence, lambda e, cb=callback: cb())
            except Exception as e:
                logger.error(f"Error binding shortcut '{key_sequence}': {e}")
    
    @staticmethod
    def ensure_focus_visible(widget, focus_color: str = '#fbbf24',
                           focus_width: int = 2) -> None:
        """
        Ensure focus indicator is visible for a widget
        
        Args:
            widget: Widget to add focus indicator to
            focus_color: Color of focus indicator
            focus_width: Width of focus indicator
        """
        try:
            if hasattr(widget, 'configure'):
                # Try to set focus highlight
                widget.configure(
                    highlightthickness=focus_width,
                    highlightcolor=focus_color,
                    highlightbackground=focus_color
                )
        except Exception as e:
            logger.debug(f"Could not set focus indicator: {e}")


# Global accessibility checker instance
_accessibility_checker: AccessibilityChecker = None


def get_accessibility_checker() -> AccessibilityChecker:
    """
    Get global accessibility checker instance
    
    Returns:
        AccessibilityChecker instance
    """
    global _accessibility_checker
    if _accessibility_checker is None:
        _accessibility_checker = AccessibilityChecker()
    return _accessibility_checker
