"""
WisperFlow Design System

Modern UI design system with glassmorphism, typography, icons, and animations.
"""

__version__ = "1.0.0"

from .typography import TypographyManager
from .colors import ColorPalette, ColorUtils
from .icons import IconManager
from .animations import AnimationManager

__all__ = [
    'TypographyManager',
    'ColorPalette',
    'ColorUtils',
    'IconManager',
    'AnimationManager'
]
