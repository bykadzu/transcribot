"""
Enhanced Theme Manager for WisperFlow Design System

Extends the base ThemeManager with modern capabilities including glassmorphism support,
design system integration, and advanced color schemes.
"""

import logging
from typing import Dict, Any, Optional, Tuple
import customtkinter as ctk
from theme_manager import ThemeManager
from design_system.typography import TypographyManager
from design_system.icons import IconManager
from design_system.animations import AnimationManager
from design_system.colors import ColorPalette, ColorUtils, DesignConstants
from design_system.accessibility import get_accessibility_checker

logger = logging.getLogger(__name__)


class EnhancedThemeManager(ThemeManager):
    """
    Enhanced theme manager with modern design system capabilities.
    Extends base ThemeManager with glassmorphism, modern color schemes,
    and integrated design system managers.
    """
    
    # Modern color schemes with glassmorphism support
    MODERN_SCHEMES = {
        'purple-glass': {
            'name': 'Purple Glass (Modern)',
            'primary': '#a78bfa',
            'primary_hover': '#8b5cf6',
            'background': '#1a1a2e',
            'surface': '#16213e',
            'surface_alpha': 0.7,  # For glassmorphism
            'surface_hover': '#0f3460',
            'text_primary': '#ffffff',
            'text_secondary': '#e0e0e0',
            'text_tertiary': '#a3a3a3',
            'accent': '#a78bfa',
            'accent_hover': '#8b5cf6',
            'success': '#10b981',
            'success_hover': '#059669',
            'warning': '#fbbf24',
            'warning_hover': '#f59e0b',
            'error': '#ef4444',
            'error_hover': '#dc2626',
            'border': '#404040',
            'ctk_theme': 'blue'
        },
        'ocean-glass': {
            'name': 'Ocean Glass',
            'primary': '#3b82f6',
            'primary_hover': '#2563eb',
            'background': '#0f172a',
            'surface': '#1e293b',
            'surface_alpha': 0.7,
            'surface_hover': '#334155',
            'text_primary': '#ffffff',
            'text_secondary': '#e2e8f0',
            'text_tertiary': '#94a3b8',
            'accent': '#3b82f6',
            'accent_hover': '#2563eb',
            'success': '#10b981',
            'success_hover': '#059669',
            'warning': '#f59e0b',
            'warning_hover': '#d97706',
            'error': '#ef4444',
            'error_hover': '#dc2626',
            'border': '#475569',
            'ctk_theme': 'blue'
        },
        'emerald-glass': {
            'name': 'Emerald Glass',
            'primary': '#10b981',
            'primary_hover': '#059669',
            'background': '#022c22',
            'surface': '#064e3b',
            'surface_alpha': 0.7,
            'surface_hover': '#065f46',
            'text_primary': '#ffffff',
            'text_secondary': '#d1fae5',
            'text_tertiary': '#6ee7b7',
            'accent': '#10b981',
            'accent_hover': '#059669',
            'success': '#34d399',
            'success_hover': '#10b981',
            'warning': '#fbbf24',
            'warning_hover': '#f59e0b',
            'error': '#ef4444',
            'error_hover': '#dc2626',
            'border': '#047857',
            'ctk_theme': 'green'
        },
        'rose-glass': {
            'name': 'Rose Glass',
            'primary': '#f43f5e',
            'primary_hover': '#e11d48',
            'background': '#1f1721',
            'surface': '#3f1f2e',
            'surface_alpha': 0.7,
            'surface_hover': '#4c1d3a',
            'text_primary': '#ffffff',
            'text_secondary': '#fecdd3',
            'text_tertiary': '#fda4af',
            'accent': '#f43f5e',
            'accent_hover': '#e11d48',
            'success': '#10b981',
            'success_hover': '#059669',
            'warning': '#fbbf24',
            'warning_hover': '#f59e0b',
            'error': '#ef4444',
            'error_hover': '#dc2626',
            'border': '#881337',
            'ctk_theme': 'blue'
        }
    }
    
    # Transparency levels for glassmorphism
    TRANSPARENCY_LEVELS = {
        'light': 0.9,    # 90% opaque - subtle transparency
        'medium': 0.7,   # 70% opaque - moderate transparency
        'heavy': 0.5,    # 50% opaque - strong transparency
    }
    
    # Shadow depth configurations
    SHADOW_DEPTHS = {
        'subtle': {
            'offset': (0, 1),
            'blur': 2,
            'color': '#00000020',
            'border_width': 1
        },
        'medium': {
            'offset': (0, 4),
            'blur': 6,
            'color': '#00000030',
            'border_width': 1
        },
        'prominent': {
            'offset': (0, 10),
            'blur': 15,
            'color': '#00000040',
            'border_width': 2
        },
        'elevated': {
            'offset': (0, 20),
            'blur': 25,
            'color': '#00000050',
            'border_width': 2
        }
    }
    
    def __init__(self, settings_manager):
        """
        Initialize enhanced theme manager with design system integration
        
        Args:
            settings_manager: SettingsManager instance for persisting preferences
        """
        # Initialize base ThemeManager
        super().__init__(settings_manager)
        
        # Initialize design system managers
        self.typography = TypographyManager()
        self.icons = IconManager()
        self.animations = AnimationManager()
        
        # Track current modern scheme
        self.current_modern_scheme = self.settings_manager.get_setting(
            "modern_color_scheme", "purple-glass"
        )
        
        # Check if modern UI is enabled
        self.modern_ui_enabled = self.settings_manager.get_setting(
            "use_modern_ui", True
        )
        
        # Check if high contrast mode is enabled
        self.high_contrast_mode = self.settings_manager.get_setting(
            "high_contrast_mode", False
        )
        
        logger.info(f"EnhancedThemeManager initialized - Modern UI: {self.modern_ui_enabled}, "
                   f"Scheme: {self.current_modern_scheme}, High Contrast: {self.high_contrast_mode}")
    
    def get_typography_manager(self) -> TypographyManager:
        """Get the typography manager instance"""
        return self.typography
    
    def get_icon_manager(self) -> IconManager:
        """Get the icon manager instance"""
        return self.icons
    
    def get_animation_manager(self) -> AnimationManager:
        """Get the animation manager instance"""
        return self.animations
    
    def is_modern_ui_enabled(self) -> bool:
        """Check if modern UI is enabled"""
        return self.modern_ui_enabled
    
    def set_modern_ui_enabled(self, enabled: bool):
        """
        Enable or disable modern UI
        
        Args:
            enabled: True to enable modern UI, False to use classic UI
        """
        self.modern_ui_enabled = enabled
        self.settings_manager.set_setting("use_modern_ui", enabled)
        logger.info(f"Modern UI {'enabled' if enabled else 'disabled'}")
    
    def is_high_contrast_mode(self) -> bool:
        """Check if high contrast mode is enabled"""
        return self.high_contrast_mode
    
    def set_high_contrast_mode(self, enabled: bool):
        """
        Enable or disable high contrast mode
        
        When enabled:
        - Reduces transparency effects
        - Increases contrast ratios
        - Makes UI more readable
        
        Args:
            enabled: True to enable high contrast mode
        """
        self.high_contrast_mode = enabled
        self.settings_manager.set_setting("high_contrast_mode", enabled)
        logger.info(f"High contrast mode {'enabled' if enabled else 'disabled'}")
        
        # If enabled, adjust transparency levels
        if enabled:
            # Reduce transparency in all schemes
            for scheme_name, scheme in self.MODERN_SCHEMES.items():
                if 'surface_alpha' in scheme:
                    scheme['surface_alpha'] = min(0.95, scheme['surface_alpha'] + 0.2)
            
            # Reduce transparency levels
            self.TRANSPARENCY_LEVELS['light'] = 0.98
            self.TRANSPARENCY_LEVELS['medium'] = 0.95
            self.TRANSPARENCY_LEVELS['heavy'] = 0.90
        else:
            # Restore original transparency
            self.TRANSPARENCY_LEVELS['light'] = 0.9
            self.TRANSPARENCY_LEVELS['medium'] = 0.7
            self.TRANSPARENCY_LEVELS['heavy'] = 0.5
    
    def apply_modern_scheme(self, scheme_name: str) -> bool:
        """
        Apply a modern color scheme
        
        Args:
            scheme_name: Name of the modern scheme to apply
            
        Returns:
            True if successful, False otherwise
        """
        if scheme_name not in self.MODERN_SCHEMES:
            logger.warning(f"Unknown modern scheme: {scheme_name}")
            return False
        
        try:
            scheme = self.MODERN_SCHEMES[scheme_name]
            
            # Verify accessibility before applying
            accessibility_checker = get_accessibility_checker()
            accessibility_checker.log_theme_accessibility(scheme_name, scheme)
            
            # Set CustomTkinter base theme
            ctk.set_default_color_theme(scheme['ctk_theme'])
            
            # Update current scheme
            self.current_modern_scheme = scheme_name
            self.settings_manager.set_setting("modern_color_scheme", scheme_name)
            
            logger.info(f"Applied modern scheme: {scheme_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error applying modern scheme: {e}")
            return False
    
    def get_modern_scheme(self, scheme_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get modern color scheme configuration
        
        Args:
            scheme_name: Name of scheme (uses current if None)
            
        Returns:
            Dictionary of scheme colors and settings
        """
        if scheme_name is None:
            scheme_name = self.current_modern_scheme
        
        return self.MODERN_SCHEMES.get(
            scheme_name, 
            self.MODERN_SCHEMES['purple-glass']
        )
    
    def get_current_modern_scheme(self) -> str:
        """Get the current modern scheme name"""
        return self.current_modern_scheme
    
    def get_available_modern_schemes(self) -> list:
        """
        Get list of available modern schemes
        
        Returns:
            List of tuples (scheme_key, scheme_name)
        """
        return [(key, value['name']) for key, value in self.MODERN_SCHEMES.items()]
    
    def get_transparency_level(self, level: str = 'medium') -> float:
        """
        Get transparency alpha value for glassmorphism
        
        Args:
            level: Transparency level ('light', 'medium', 'heavy')
            
        Returns:
            Alpha value (0.0 to 1.0)
        """
        return self.TRANSPARENCY_LEVELS.get(level, self.TRANSPARENCY_LEVELS['medium'])
    
    def get_shadow_config(self, depth: str = 'medium') -> Dict[str, Any]:
        """
        Get shadow configuration for depth effect
        
        Args:
            depth: Shadow depth ('subtle', 'medium', 'prominent', 'elevated')
            
        Returns:
            Dictionary with shadow configuration
        """
        return self.SHADOW_DEPTHS.get(depth, self.SHADOW_DEPTHS['medium'])
    
    def get_glassmorphic_color(self, base_color: str, 
                              transparency: str = 'medium') -> str:
        """
        Get color with transparency for glassmorphism
        
        Args:
            base_color: Base hex color
            transparency: Transparency level ('light', 'medium', 'heavy')
            
        Returns:
            Color with alpha channel
        """
        alpha = self.get_transparency_level(transparency)
        return ColorUtils.add_alpha(base_color, alpha)
    
    def apply_glassmorphism(self, widget, level: str = 'medium',
                          shadow_depth: str = 'medium') -> bool:
        """
        Apply glassmorphism styling to a widget
        
        Args:
            widget: CustomTkinter widget to style
            level: Transparency level ('light', 'medium', 'heavy')
            shadow_depth: Shadow depth ('subtle', 'medium', 'prominent', 'elevated')
            
        Returns:
            True if successful, False otherwise
        """
        if not self.modern_ui_enabled:
            logger.debug("Modern UI disabled, skipping glassmorphism")
            return False
        
        try:
            scheme = self.get_modern_scheme()
            
            # Adjust transparency for high contrast mode
            if self.high_contrast_mode:
                alpha = min(0.95, self.get_transparency_level(level) + 0.2)
            else:
                alpha = self.get_transparency_level(level)
            
            shadow = self.get_shadow_config(shadow_depth)
            
            # Apply semi-transparent background
            surface_color = scheme['surface']
            transparent_color = ColorUtils.add_alpha(surface_color, alpha)
            
            # Configure widget with glassmorphic styling
            config = {}
            
            # Background color with transparency
            if hasattr(widget, 'configure'):
                if 'fg_color' in widget.keys():
                    config['fg_color'] = transparent_color
                
                # Border for glass effect
                if 'border_color' in widget.keys():
                    config['border_color'] = scheme.get('border', '#404040')
                    config['border_width'] = shadow['border_width']
                
                # Corner radius for modern look
                if 'corner_radius' in widget.keys():
                    config['corner_radius'] = DesignConstants.get_radius('lg')
                
                # Apply configuration
                widget.configure(**config)
                
                logger.debug(f"Applied glassmorphism to {type(widget).__name__}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error applying glassmorphism: {e}")
            return False
    
    def apply_modern_button_style(self, button, variant: str = 'primary') -> bool:
        """
        Apply modern styling to a button
        
        Args:
            button: CTkButton to style
            variant: Button variant ('primary', 'secondary', 'ghost', 'danger')
            
        Returns:
            True if successful, False otherwise
        """
        if not self.modern_ui_enabled:
            return False
        
        try:
            scheme = self.get_modern_scheme()
            
            config = {
                'corner_radius': DesignConstants.get_radius('md'),
                'font': self.typography.get_font('body-medium'),
            }
            
            if variant == 'primary':
                config['fg_color'] = scheme['primary']
                config['hover_color'] = scheme['primary_hover']
                config['text_color'] = scheme['text_primary']
            elif variant == 'secondary':
                config['fg_color'] = scheme['surface']
                config['hover_color'] = scheme['surface_hover']
                config['text_color'] = scheme['text_primary']
                config['border_color'] = scheme['border']
                config['border_width'] = 1
            elif variant == 'ghost':
                config['fg_color'] = 'transparent'
                config['hover_color'] = scheme['surface']
                config['text_color'] = scheme['text_secondary']
            elif variant == 'danger':
                config['fg_color'] = scheme['error']
                config['hover_color'] = scheme['error_hover']
                config['text_color'] = scheme['text_primary']
            
            button.configure(**config)
            logger.debug(f"Applied {variant} button style")
            return True
            
        except Exception as e:
            logger.error(f"Error applying button style: {e}")
            return False
    
    def get_color(self, color_key: str, scheme_name: Optional[str] = None) -> str:
        """
        Get a color from the current or specified modern scheme
        
        Args:
            color_key: Color key (e.g., 'primary', 'text_primary', 'success')
            scheme_name: Optional scheme name (uses current if None)
            
        Returns:
            Hex color string
        """
        scheme = self.get_modern_scheme(scheme_name)
        return scheme.get(color_key, scheme.get('primary', '#a78bfa'))
    
    def create_smooth_transition(self, widget, from_scheme: str, 
                                to_scheme: str, duration: int = 300):
        """
        Create smooth transition between color schemes
        
        Args:
            widget: Widget to transition
            from_scheme: Starting scheme name
            to_scheme: Target scheme name
            duration: Transition duration in milliseconds
        """
        if not self.modern_ui_enabled:
            return
        
        try:
            from_colors = self.get_modern_scheme(from_scheme)
            to_colors = self.get_modern_scheme(to_scheme)
            
            # Transition primary color if widget supports it
            if hasattr(widget, 'configure') and 'fg_color' in widget.keys():
                self.animations.smooth_color_transition(
                    widget,
                    from_colors['primary'],
                    to_colors['primary'],
                    duration=duration,
                    property_name='fg_color'
                )
            
            logger.debug(f"Created theme transition: {from_scheme} -> {to_scheme}")
            
        except Exception as e:
            logger.error(f"Error creating theme transition: {e}")
    
    def apply_modern_styling_to_widget(self, widget, widget_type: str = 'frame',
                                      **style_options) -> bool:
        """
        Apply modern styling to existing widgets
        
        Args:
            widget: Widget to style
            widget_type: Type of widget ('frame', 'button', 'entry', 'label')
            **style_options: Additional style options
            
        Returns:
            True if successful, False otherwise
        """
        if not self.modern_ui_enabled:
            return False
        
        try:
            scheme = self.get_modern_scheme()
            
            if widget_type == 'frame':
                # Apply glassmorphic frame styling
                transparency = style_options.get('transparency', 'medium')
                shadow = style_options.get('shadow', 'medium')
                return self.apply_glassmorphism(widget, transparency, shadow)
            
            elif widget_type == 'button':
                # Apply modern button styling
                variant = style_options.get('variant', 'primary')
                return self.apply_modern_button_style(widget, variant)
            
            elif widget_type == 'entry':
                # Apply modern input styling
                config = {
                    'corner_radius': DesignConstants.get_radius('md'),
                    'border_width': 1,
                    'border_color': scheme['border'],
                    'fg_color': scheme['surface'],
                    'text_color': scheme['text_primary'],
                    'font': self.typography.get_font('body')
                }
                widget.configure(**config)
                return True
            
            elif widget_type == 'label':
                # Apply modern label styling
                font_style = style_options.get('font_style', 'body')
                config = {
                    'text_color': scheme['text_primary'],
                    'font': self.typography.get_font(font_style)
                }
                widget.configure(**config)
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error applying modern styling: {e}")
            return False
    
    def get_glassmorphic_frame_config(self, transparency: str = 'medium',
                                     shadow_depth: str = 'medium') -> Dict[str, Any]:
        """
        Get configuration dictionary for glassmorphic frame
        
        Args:
            transparency: Transparency level ('light', 'medium', 'heavy')
            shadow_depth: Shadow depth ('subtle', 'medium', 'prominent', 'elevated')
            
        Returns:
            Dictionary of widget configuration options
        """
        scheme = self.get_modern_scheme()
        alpha = self.get_transparency_level(transparency)
        shadow = self.get_shadow_config(shadow_depth)
        
        surface_color = scheme['surface']
        transparent_color = ColorUtils.add_alpha(surface_color, alpha)
        
        return {
            'fg_color': transparent_color,
            'border_color': scheme.get('border', '#404040'),
            'border_width': shadow['border_width'],
            'corner_radius': DesignConstants.get_radius('lg')
        }
    
    def get_modern_button_config(self, variant: str = 'primary') -> Dict[str, Any]:
        """
        Get configuration dictionary for modern button
        
        Args:
            variant: Button variant ('primary', 'secondary', 'ghost', 'danger')
            
        Returns:
            Dictionary of button configuration options
        """
        scheme = self.get_modern_scheme()
        
        config = {
            'corner_radius': DesignConstants.get_radius('md'),
            'font': self.typography.get_font('body-medium'),
        }
        
        if variant == 'primary':
            config.update({
                'fg_color': scheme['primary'],
                'hover_color': scheme['primary_hover'],
                'text_color': scheme['text_primary']
            })
        elif variant == 'secondary':
            config.update({
                'fg_color': scheme['surface'],
                'hover_color': scheme['surface_hover'],
                'text_color': scheme['text_primary'],
                'border_color': scheme['border'],
                'border_width': 1
            })
        elif variant == 'ghost':
            config.update({
                'fg_color': 'transparent',
                'hover_color': scheme['surface'],
                'text_color': scheme['text_secondary']
            })
        elif variant == 'danger':
            config.update({
                'fg_color': scheme['error'],
                'hover_color': scheme['error_hover'],
                'text_color': scheme['text_primary']
            })
        
        return config
    
    def apply_hover_effect(self, widget, normal_color: Optional[str] = None,
                          hover_color: Optional[str] = None):
        """
        Apply hover effect to a widget
        
        Args:
            widget: Widget to add hover effect to
            normal_color: Normal state color (uses scheme primary if None)
            hover_color: Hover state color (uses scheme primary_hover if None)
        """
        if not self.modern_ui_enabled:
            return
        
        scheme = self.get_modern_scheme()
        normal = normal_color or scheme['primary']
        hover = hover_color or scheme['primary_hover']
        
        self.animations.create_hover_effect(
            widget, normal, hover, 
            property_name='fg_color', 
            duration=200
        )
    
    def validate_contrast(self, foreground_key: str, background_key: str,
                         large_text: bool = False) -> bool:
        """
        Validate color contrast meets WCAG AA standards
        
        Args:
            foreground_key: Foreground color key in scheme
            background_key: Background color key in scheme
            large_text: True if text is large (18pt+ or 14pt+ bold)
            
        Returns:
            True if contrast meets WCAG AA standards
        """
        scheme = self.get_modern_scheme()
        foreground = scheme.get(foreground_key, '#ffffff')
        background = scheme.get(background_key, '#000000')
        
        return ColorUtils.meets_wcag_aa(foreground, background, large_text)
