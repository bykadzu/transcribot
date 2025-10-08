"""
Theme Manager Module
Handles theme customization and color schemes for the application
"""

import customtkinter as ctk


class ThemeManager:
    """
    Manages application themes including dark/light mode and custom color schemes.
    Provides methods to switch themes and apply color schemes dynamically.
    """
    
    # Define available themes
    THEMES = {
        "dark": "dark",
        "light": "light",
        "system": "system"
    }
    
    # Define color schemes
    COLOR_SCHEMES = {
        "purple": {
            "name": "Purple (Default)",
            "primary": ("#8b5cf6", "#7c3aed"),
            "primary_hover": ("#7c3aed", "#6d28d9"),
            "success": "#4ade80",
            "warning": "#fbbf24",
            "error": "#ef4444",
            "ctk_theme": "blue"  # CustomTkinter base theme
        },
        "blue": {
            "name": "Ocean Blue",
            "primary": ("#3b82f6", "#2563eb"),
            "primary_hover": ("#2563eb", "#1d4ed8"),
            "success": "#10b981",
            "warning": "#f59e0b",
            "error": "#ef4444",
            "ctk_theme": "blue"
        },
        "green": {
            "name": "Forest Green",
            "primary": ("#10b981", "#059669"),
            "primary_hover": ("#059669", "#047857"),
            "success": "#4ade80",
            "warning": "#fbbf24",
            "error": "#ef4444",
            "ctk_theme": "green"
        },
        "dark-blue": {
            "name": "Dark Blue",
            "primary": ("#1e40af", "#1e3a8a"),
            "primary_hover": ("#1e3a8a", "#1e3a8a"),
            "success": "#10b981",
            "warning": "#f59e0b",
            "error": "#ef4444",
            "ctk_theme": "dark-blue"
        }
    }
    
    def __init__(self, settings_manager):
        """
        Initialize the theme manager.
        
        Args:
            settings_manager: SettingsManager instance for persisting theme preferences
        """
        self.settings_manager = settings_manager
        self.current_theme = self.settings_manager.get_setting("appearance_mode", "dark")
        self.current_color_scheme = self.settings_manager.get_setting("color_scheme", "purple")
        
        # Apply saved theme on initialization
        self.apply_theme(self.current_theme)
        self.apply_color_scheme(self.current_color_scheme)
    
    def apply_theme(self, theme_name):
        """
        Apply a theme (dark/light/system mode).
        
        Args:
            theme_name: Name of the theme to apply ("dark", "light", or "system")
        """
        if theme_name in self.THEMES:
            ctk.set_appearance_mode(self.THEMES[theme_name])
            self.current_theme = theme_name
            self.settings_manager.set_setting("appearance_mode", theme_name)
            return True
        return False
    
    def apply_color_scheme(self, scheme_name):
        """
        Apply a color scheme.
        
        Args:
            scheme_name: Name of the color scheme to apply
        """
        if scheme_name in self.COLOR_SCHEMES:
            scheme = self.COLOR_SCHEMES[scheme_name]
            # Set CustomTkinter default color theme
            ctk.set_default_color_theme(scheme["ctk_theme"])
            self.current_color_scheme = scheme_name
            self.settings_manager.set_setting("color_scheme", scheme_name)
            return True
        return False
    
    def get_current_theme(self):
        """Get the current theme name."""
        return self.current_theme
    
    def get_current_color_scheme(self):
        """Get the current color scheme name."""
        return self.current_color_scheme
    
    def get_color_scheme_colors(self, scheme_name=None):
        """
        Get colors for a specific color scheme.
        
        Args:
            scheme_name: Name of the color scheme (uses current if None)
            
        Returns:
            Dictionary of colors for the scheme
        """
        if scheme_name is None:
            scheme_name = self.current_color_scheme
        
        return self.COLOR_SCHEMES.get(scheme_name, self.COLOR_SCHEMES["purple"])
    
    def get_available_themes(self):
        """Get list of available theme names."""
        return list(self.THEMES.keys())
    
    def get_available_color_schemes(self):
        """Get list of available color scheme names with display names."""
        return [(key, value["name"]) for key, value in self.COLOR_SCHEMES.items()]
