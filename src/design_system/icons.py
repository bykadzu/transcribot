"""
Icon Manager for WisperFlow Design System

Provides icon loading, caching, and rendering with fallback to Unicode symbols.
"""

import logging
from typing import Optional, Dict
from tkinter import PhotoImage
from PIL import Image, ImageDraw, ImageTk
from customtkinter import CTkButton

logger = logging.getLogger(__name__)


class IconManager:
    """Manages icon loading, caching, and rendering"""
    
    # Icon mapping to Lucide icon names
    ICON_MAP = {
        # Navigation
        'microphone': 'mic',
        'history': 'clock',
        'dictionary': 'book-open',
        'edit': 'edit-3',
        'settings': 'settings',
        'help': 'help-circle',
        
        # Actions
        'copy': 'copy',
        'save': 'save',
        'delete': 'trash-2',
        'import': 'folder-open',
        'export': 'download',
        'folder': 'folder',
        
        # Media controls
        'play': 'play',
        'pause': 'pause',
        'stop': 'square',
        'record': 'circle',
        
        # UI elements
        'search': 'search',
        'filter': 'filter',
        'plus': 'plus',
        'minus': 'minus',
        'check': 'check',
        'x': 'x',
        'chevron-down': 'chevron-down',
        'chevron-up': 'chevron-up',
        'chevron-left': 'chevron-left',
        'chevron-right': 'chevron-right',
        
        # Status
        'info': 'info',
        'warning': 'alert-triangle',
        'error': 'alert-circle',
        'success': 'check-circle',
        
        # File types
        'file': 'file',
        'file-text': 'file-text',
        'image': 'image',
        'video': 'video',
        'audio': 'music',
    }
    
    # Unicode fallback symbols
    UNICODE_FALLBACK = {
        'microphone': '🎤',
        'history': '📜',
        'dictionary': '📖',
        'edit': '✏️',
        'settings': '⚙️',
        'help': '❓',
        'copy': '📋',
        'save': '💾',
        'delete': '🗑️',
        'import': '📁',
        'export': '📥',
        'folder': '📁',
        'play': '▶️',
        'pause': '⏸️',
        'stop': '⏹️',
        'record': '⏺️',
        'search': '🔍',
        'filter': '🔽',
        'plus': '➕',
        'minus': '➖',
        'check': '✓',
        'x': '✕',
        'chevron-down': '▼',
        'chevron-up': '▲',
        'chevron-left': '◀',
        'chevron-right': '▶',
        'info': 'ℹ️',
        'warning': '⚠️',
        'error': '❌',
        'success': '✅',
        'file': '📄',
        'file-text': '📝',
        'image': '🖼️',
        'video': '🎬',
        'audio': '🎵',
    }
    
    def __init__(self, max_cache_size: int = 100):
        """
        Initialize icon manager with empty cache
        
        Args:
            max_cache_size: Maximum number of icons to cache (default: 100)
        """
        self._icon_cache: Dict[str, PhotoImage] = {}
        self._cache_access_count: Dict[str, int] = {}  # Track access frequency
        self._max_cache_size = max_cache_size
        logger.info(f"IconManager initialized with max cache size: {max_cache_size}")
    
    def _create_simple_icon(self, icon_name: str, size: int, 
                           color: str) -> Optional[Image.Image]:
        """
        Create a simple geometric icon using PIL
        
        Args:
            icon_name: Name of the icon
            size: Icon size in pixels
            color: Icon color (hex)
            
        Returns:
            PIL Image or None
        """
        try:
            # Create transparent image
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Convert hex color to RGB
            color_rgb = tuple(int(color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
            
            # Draw simple shapes based on icon type
            padding = size // 6
            
            if icon_name in ['microphone', 'mic']:
                # Draw modern microphone shape
                center_x = size // 2
                # Microphone capsule (rounded rectangle)
                capsule_width = size // 3
                capsule_top = size // 5
                capsule_bottom = size // 2
                draw.rounded_rectangle(
                    [center_x - capsule_width//2, capsule_top, 
                     center_x + capsule_width//2, capsule_bottom],
                    radius=capsule_width//2,
                    fill=color_rgb
                )
                # Stand arc
                arc_width = size // 2
                draw.arc([center_x - arc_width//2, capsule_bottom - 4,
                         center_x + arc_width//2, capsule_bottom + arc_width//2],
                        start=180, end=0, fill=color_rgb, width=2)
                # Base line
                draw.line([center_x - arc_width//2, capsule_bottom + arc_width//2,
                          center_x + arc_width//2, capsule_bottom + arc_width//2],
                         fill=color_rgb, width=2)
                # Vertical stand
                draw.line([center_x, capsule_bottom, center_x, capsule_bottom + arc_width//2],
                         fill=color_rgb, width=2)
                
            elif icon_name in ['settings']:
                # Draw modern gear shape
                import math
                center = size // 2
                outer_radius = size // 2 - padding
                inner_radius = size // 4
                tooth_count = 8
                
                # Draw gear teeth
                points = []
                for i in range(tooth_count * 2):
                    angle = (i * 180 / tooth_count) * math.pi / 180
                    radius = outer_radius if i % 2 == 0 else inner_radius * 1.5
                    x = center + radius * math.cos(angle)
                    y = center + radius * math.sin(angle)
                    points.append((x, y))
                
                if len(points) > 2:
                    draw.polygon(points, outline=color_rgb, fill=None, width=2)
                
                # Draw center circle
                draw.ellipse([center-inner_radius, center-inner_radius, 
                             center+inner_radius, center+inner_radius],
                           outline=color_rgb, fill=color_rgb, width=2)
                    
            elif icon_name in ['copy']:
                # Draw two overlapping rectangles
                draw.rectangle([padding, padding+4, size-padding-4, size-padding],
                             outline=color_rgb, width=2)
                draw.rectangle([padding+4, padding, size-padding, size-padding-4],
                             outline=color_rgb, width=2)
                
            elif icon_name in ['save']:
                # Draw floppy disk shape
                draw.rectangle([padding, padding, size-padding, size-padding],
                             outline=color_rgb, width=2)
                draw.rectangle([padding+4, padding, size-padding-4, padding+size//3],
                             fill=color_rgb)
                
            elif icon_name in ['delete', 'trash-2']:
                # Draw trash can
                draw.rectangle([padding+4, padding+8, size-padding-4, size-padding],
                             outline=color_rgb, width=2)
                draw.line([padding, padding+8, size-padding, padding+8],
                         fill=color_rgb, width=2)
                draw.line([size//2-2, padding+4, size//2-2, padding+8],
                         fill=color_rgb, width=2)
                
            elif icon_name in ['search']:
                # Draw magnifying glass
                center = size // 2 - 2
                radius = size // 3
                draw.ellipse([center-radius, center-radius, center+radius, center+radius],
                           outline=color_rgb, width=2)
                draw.line([center+radius-2, center+radius-2, size-padding, size-padding],
                         fill=color_rgb, width=3)
                
            elif icon_name in ['check']:
                # Draw checkmark
                draw.line([padding, size//2, size//2-2, size-padding-4],
                         fill=color_rgb, width=3)
                draw.line([size//2-2, size-padding-4, size-padding, padding+4],
                         fill=color_rgb, width=3)
                
            elif icon_name in ['x']:
                # Draw X
                draw.line([padding, padding, size-padding, size-padding],
                         fill=color_rgb, width=3)
                draw.line([size-padding, padding, padding, size-padding],
                         fill=color_rgb, width=3)
                
            elif icon_name in ['plus']:
                # Draw plus
                draw.line([size//2, padding, size//2, size-padding],
                         fill=color_rgb, width=3)
                draw.line([padding, size//2, size-padding, size//2],
                         fill=color_rgb, width=3)
                
            elif icon_name in ['folder', 'folder-open']:
                # Draw folder
                tab_height = max(4, size // 6)
                draw.rectangle([padding, padding+tab_height, size-padding, size-padding],
                             outline=color_rgb, width=2)
                draw.rectangle([padding, padding, padding+size//3, padding+tab_height],
                             fill=color_rgb)
            
            elif icon_name in ['clock', 'history']:
                # Draw clock
                center = size // 2
                radius = size // 2 - padding
                draw.ellipse([center-radius, center-radius, center+radius, center+radius],
                           outline=color_rgb, width=2)
                # Clock hands
                draw.line([center, center, center, center-radius//2], 
                         fill=color_rgb, width=2)  # Hour hand
                draw.line([center, center, center+radius//2, center], 
                         fill=color_rgb, width=2)  # Minute hand
                # Center dot
                dot_size = 2
                draw.ellipse([center-dot_size, center-dot_size, 
                             center+dot_size, center+dot_size],
                           fill=color_rgb)
            
            elif icon_name in ['book-open', 'dictionary']:
                # Draw open book
                center = size // 2
                book_width = size - 2*padding
                book_height = size // 2
                # Left page
                draw.arc([padding, center-book_height//2, 
                         center, center+book_height//2],
                        start=90, end=270, fill=color_rgb, width=2)
                # Right page
                draw.arc([center, center-book_height//2, 
                         size-padding, center+book_height//2],
                        start=270, end=90, fill=color_rgb, width=2)
                # Spine
                draw.line([center, center-book_height//2, 
                          center, center+book_height//2],
                         fill=color_rgb, width=2)
            
            elif icon_name in ['edit', 'edit-3']:
                # Draw pencil/edit icon
                pencil_tip_x = padding + 2
                pencil_tip_y = size - padding - 2
                pencil_top_x = size - padding - 2
                pencil_top_y = padding + 2
                # Pencil body
                draw.line([pencil_tip_x, pencil_tip_y, pencil_top_x, pencil_top_y],
                         fill=color_rgb, width=3)
                # Pencil tip
                draw.polygon([(pencil_tip_x, pencil_tip_y),
                             (pencil_tip_x+4, pencil_tip_y-2),
                             (pencil_tip_x+2, pencil_tip_y-4)],
                            fill=color_rgb)
                # Edit line
                draw.line([padding, size-padding, padding+size//4, size-padding],
                         fill=color_rgb, width=2)
            
            elif icon_name in ['help', 'help-circle']:
                # Draw question mark in circle
                center = size // 2
                radius = size // 2 - padding
                draw.ellipse([center-radius, center-radius, center+radius, center+radius],
                           outline=color_rgb, width=2)
                # Question mark (simplified)
                # Top curve
                q_top = center - radius//2
                q_mid = center
                draw.arc([center-radius//3, q_top-radius//4,
                         center+radius//3, q_top+radius//3],
                        start=180, end=0, fill=color_rgb, width=2)
                # Vertical line
                draw.line([center, q_top+radius//6, center, q_mid],
                         fill=color_rgb, width=2)
                # Dot
                dot_y = q_mid + radius//4
                draw.ellipse([center-2, dot_y-2, center+2, dot_y+2],
                           fill=color_rgb)
                
            else:
                # Default: draw a circle
                center = size // 2
                radius = size // 3
                draw.ellipse([center-radius, center-radius, center+radius, center+radius],
                           outline=color_rgb, width=2)
            
            return img
            
        except Exception as e:
            logger.error(f"Error creating simple icon '{icon_name}': {e}")
            return None
    
    def _evict_least_used_icon(self):
        """Evict the least frequently used icon from cache"""
        if not self._cache_access_count:
            return
        
        # Find least used icon
        least_used_key = min(self._cache_access_count, 
                            key=self._cache_access_count.get)
        
        # Remove from cache
        if least_used_key in self._icon_cache:
            del self._icon_cache[least_used_key]
            del self._cache_access_count[least_used_key]
            logger.debug(f"Evicted icon from cache: {least_used_key}")
    
    def get_icon(self, name: str, size: int = 24, 
                 color: str = '#ffffff') -> Optional[PhotoImage]:
        """
        Get icon as PhotoImage for tkinter (with lazy loading)
        
        Args:
            name: Icon name from ICON_MAP
            size: Icon size in pixels
            color: Icon color (hex string)
            
        Returns:
            PhotoImage object or None if failed
        """
        # Create cache key
        cache_key = f"{name}_{size}_{color}"
        
        # Return cached icon if available and update access count
        if cache_key in self._icon_cache:
            self._cache_access_count[cache_key] = \
                self._cache_access_count.get(cache_key, 0) + 1
            return self._icon_cache[cache_key]
        
        # Get icon identifier
        icon_id = self.ICON_MAP.get(name, name)
        
        try:
            # Try to create simple icon
            img = self._create_simple_icon(icon_id, size, color)
            
            if img:
                # Check cache size and evict if necessary
                if len(self._icon_cache) >= self._max_cache_size:
                    self._evict_least_used_icon()
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(img)
                self._icon_cache[cache_key] = photo
                self._cache_access_count[cache_key] = 1
                logger.debug(f"Created and cached icon: {name} ({size}px, {color})")
                return photo
            else:
                logger.warning(f"Could not create icon '{name}', using fallback")
                return None
                
        except Exception as e:
            logger.error(f"Error loading icon '{name}': {e}")
            return None
    
    def get_unicode_fallback(self, name: str) -> str:
        """
        Get Unicode symbol fallback for an icon
        
        Args:
            name: Icon name
            
        Returns:
            Unicode symbol string
        """
        return self.UNICODE_FALLBACK.get(name, '•')
    
    def create_icon_button(self, parent, icon_name: str, command,
                          size: int = 24, color: str = '#ffffff',
                          **kwargs) -> CTkButton:
        """
        Create button with icon
        
        Args:
            parent: Parent widget
            icon_name: Icon name from ICON_MAP
            command: Button command callback
            size: Icon size in pixels
            color: Icon color
            **kwargs: Additional CTkButton arguments
            
        Returns:
            CTkButton with icon
        """
        try:
            icon = self.get_icon(icon_name, size, color)
            
            if icon:
                # Create button with icon
                button = CTkButton(
                    parent,
                    image=icon,
                    text="",
                    command=command,
                    width=size + 16,
                    height=size + 16,
                    **kwargs
                )
                logger.debug(f"Created icon button: {icon_name}")
                return button
            else:
                # Fallback to text button with Unicode symbol
                fallback_text = self.get_unicode_fallback(icon_name)
                button = CTkButton(
                    parent,
                    text=fallback_text,
                    command=command,
                    width=size + 16,
                    height=size + 16,
                    **kwargs
                )
                logger.debug(f"Created fallback button: {icon_name} -> {fallback_text}")
                return button
                
        except Exception as e:
            logger.error(f"Error creating icon button '{icon_name}': {e}")
            # Create simple text button as last resort
            return CTkButton(parent, text="•", command=command, **kwargs)
    
    def clear_cache(self):
        """Clear the icon cache"""
        self._icon_cache.clear()
        self._cache_access_count.clear()
        logger.info("Icon cache cleared")
    
    def get_cache_size(self) -> int:
        """Get number of cached icons"""
        return len(self._icon_cache)
    
    def get_cache_stats(self) -> Dict[str, any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache statistics
        """
        return {
            'size': len(self._icon_cache),
            'max_size': self._max_cache_size,
            'utilization': len(self._icon_cache) / self._max_cache_size * 100,
            'most_used': max(self._cache_access_count.items(), 
                           key=lambda x: x[1])[0] if self._cache_access_count else None,
            'total_accesses': sum(self._cache_access_count.values())
        }
    
    def preload_common_icons(self, size: int = 24, color: str = '#ffffff'):
        """
        Preload commonly used icons to improve initial performance
        
        Args:
            size: Icon size in pixels
            color: Icon color
        """
        common_icons = [
            'microphone', 'history', 'dictionary', 'settings',
            'copy', 'save', 'delete', 'search', 'check', 'x'
        ]
        
        logger.info(f"Preloading {len(common_icons)} common icons...")
        for icon_name in common_icons:
            self.get_icon(icon_name, size, color)
        
        logger.info(f"Preloaded {len(common_icons)} icons")
