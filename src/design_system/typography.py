"""
Typography Manager for WisperFlow Design System

Provides modern typography system with font hierarchy and platform-specific font detection.
"""

import platform
import logging
from typing import Tuple, Optional
from customtkinter import CTkFont

logger = logging.getLogger(__name__)


class TypographyManager:
    """Manages modern typography system with platform-specific fonts"""
    
    # Font hierarchy definitions
    FONT_HIERARCHY = {
        'display': {'size': 28, 'weight': 'bold'},
        'heading': {'size': 20, 'weight': 'bold'},
        'subheading': {'size': 16, 'weight': 'bold'},
        'body': {'size': 13, 'weight': 'normal'},
        'body-medium': {'size': 13, 'weight': '600'},
        'caption': {'size': 11, 'weight': 'normal'},
        'mono': {'size': 13, 'weight': 'normal'}
    }
    
    # Platform-specific font families
    PLATFORM_FONTS = {
        'Windows': ['Segoe UI', 'Arial', 'Helvetica'],
        'Darwin': ['SF Pro Display', 'SF Pro Text', 'Helvetica Neue', 'Helvetica'],
        'Linux': ['Inter', 'Ubuntu', 'Roboto', 'DejaVu Sans', 'Helvetica']
    }
    
    # Monospace fonts by platform
    MONO_FONTS = {
        'Windows': ['Consolas', 'Courier New'],
        'Darwin': ['SF Mono', 'Monaco', 'Menlo'],
        'Linux': ['Fira Code', 'Ubuntu Mono', 'DejaVu Sans Mono', 'Courier']
    }
    
    # Font weight mapping
    WEIGHT_MAP = {
        '400': 'normal',
        '500': 'normal',  # CTkFont doesn't support 500, use normal
        '600': 'bold',    # CTkFont doesn't support 600, use bold
        '700': 'bold',
        'normal': 'normal',
        'bold': 'bold'
    }
    
    def __init__(self):
        """Initialize typography manager with platform detection"""
        self.system = platform.system()
        self.default_font_family = self._detect_font_family()
        self.mono_font_family = self._detect_mono_font()
        self._font_cache = {}
        
        logger.info(f"Typography initialized - System: {self.system}, "
                   f"Font: {self.default_font_family}, Mono: {self.mono_font_family}")
    
    def _detect_font_family(self) -> str:
        """Detect best available font family for the platform"""
        fonts = self.PLATFORM_FONTS.get(self.system, self.PLATFORM_FONTS['Linux'])
        
        # For now, return the first font in the list
        # In a production app, you'd check font availability
        selected_font = fonts[0]
        logger.debug(f"Selected font family: {selected_font}")
        return selected_font
    
    def _detect_mono_font(self) -> str:
        """Detect best available monospace font for the platform"""
        fonts = self.MONO_FONTS.get(self.system, self.MONO_FONTS['Linux'])
        selected_font = fonts[0]
        logger.debug(f"Selected mono font: {selected_font}")
        return selected_font
    
    def _normalize_weight(self, weight: str) -> str:
        """Normalize font weight to CTkFont compatible value"""
        return self.WEIGHT_MAP.get(str(weight), 'normal')
    
    def get_font(self, style: str, size: Optional[int] = None, 
                 weight: Optional[str] = None) -> CTkFont:
        """
        Get a configured CTkFont for a style
        
        Args:
            style: Font style from FONT_HIERARCHY ('display', 'heading', etc.)
            size: Optional size override
            weight: Optional weight override ('400', '500', '600', '700', 'normal', 'bold')
            
        Returns:
            CTkFont object configured for the style
        """
        if style not in self.FONT_HIERARCHY:
            logger.warning(f"Unknown font style '{style}', using 'body'")
            style = 'body'
        
        config = self.FONT_HIERARCHY[style]
        font_size = size if size is not None else config['size']
        font_weight = weight if weight is not None else config['weight']
        font_weight = self._normalize_weight(font_weight)
        
        # Use mono font for 'mono' style
        font_family = self.mono_font_family if style == 'mono' else self.default_font_family
        
        # Create cache key
        cache_key = f"{font_family}_{font_size}_{font_weight}"
        
        # Return cached font if available
        if cache_key in self._font_cache:
            return self._font_cache[cache_key]
        
        # Create new font
        try:
            font = CTkFont(family=font_family, size=font_size, weight=font_weight)
            self._font_cache[cache_key] = font
            logger.debug(f"Created font: {font_family} {font_size} {font_weight}")
            return font
        except Exception as e:
            logger.error(f"Error creating font: {e}")
            # Fallback to default font
            return CTkFont(family="Arial", size=font_size, weight=font_weight)
    
    def create_outlined_text(self, canvas, text: str, x: int, y: int,
                           font_tuple: Tuple[str, int, str],
                           fill_color: str = "#ffffff",
                           outline_color: str = "#000000",
                           outline_width: int = 2) -> list:
        """
        Create text with outline effect on a canvas
        
        Args:
            canvas: tkinter Canvas widget
            text: Text to display
            x: X coordinate
            y: Y coordinate
            font_tuple: Font tuple (family, size, weight)
            fill_color: Text fill color
            outline_color: Outline color
            outline_width: Outline width in pixels
            
        Returns:
            List of canvas text item IDs
        """
        items = []
        
        try:
            # Create outline by drawing text multiple times with offset
            for offset_x in range(-outline_width, outline_width + 1):
                for offset_y in range(-outline_width, outline_width + 1):
                    if offset_x != 0 or offset_y != 0:
                        item = canvas.create_text(
                            x + offset_x, y + offset_y,
                            text=text,
                            font=font_tuple,
                            fill=outline_color,
                            anchor="center"
                        )
                        items.append(item)
            
            # Create main text on top
            main_item = canvas.create_text(
                x, y,
                text=text,
                font=font_tuple,
                fill=fill_color,
                anchor="center"
            )
            items.append(main_item)
            
            logger.debug(f"Created outlined text: '{text}' at ({x}, {y})")
            return items
            
        except Exception as e:
            logger.error(f"Error creating outlined text: {e}")
            # Fallback to simple text without outline
            item = canvas.create_text(x, y, text=text, font=font_tuple, 
                                     fill=fill_color, anchor="center")
            return [item]
    
    def get_font_tuple(self, style: str, size: Optional[int] = None,
                      weight: Optional[str] = None) -> Tuple[str, int, str]:
        """
        Get font as tuple for canvas operations
        
        Args:
            style: Font style from FONT_HIERARCHY
            size: Optional size override
            weight: Optional weight override
            
        Returns:
            Tuple of (family, size, weight)
        """
        if style not in self.FONT_HIERARCHY:
            style = 'body'
        
        config = self.FONT_HIERARCHY[style]
        font_size = size if size is not None else config['size']
        font_weight = weight if weight is not None else config['weight']
        font_weight = self._normalize_weight(font_weight)
        
        font_family = self.mono_font_family if style == 'mono' else self.default_font_family
        
        return (font_family, font_size, font_weight)
