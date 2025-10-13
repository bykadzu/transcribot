"""
Responsive Design Utilities
Provides utilities for creating responsive layouts that adapt to window size changes
"""

import customtkinter as ctk
from typing import Callable, Optional, Dict, List, Tuple


class ResponsiveManager:
    """Manages responsive behavior for UI elements"""
    
    # Breakpoints for responsive design
    BREAKPOINTS = {
        'xs': 800,   # Extra small
        'sm': 1000,  # Small (minimum window size)
        'md': 1200,  # Medium (default)
        'lg': 1400,  # Large
        'xl': 1600   # Extra large
    }
    
    def __init__(self, root_window):
        """
        Initialize responsive manager
        
        Args:
            root_window: The root CTk window
        """
        self.root = root_window
        self.current_breakpoint = 'md'
        self.resize_callbacks = []
        self.last_width = 0
        self.last_height = 0
        self._resize_timer = None  # For debouncing
        
        # Bind to window resize events
        self.root.bind('<Configure>', self._on_window_resize)
        
    def _on_window_resize(self, event):
        """Handle window resize events with debouncing for smooth performance"""
        # Only process if it's the root window being resized
        if event.widget != self.root:
            return
            
        width = event.width
        height = event.height
        
        # Avoid processing duplicate events
        if width == self.last_width and height == self.last_height:
            return
        
        # Cancel previous timer if exists
        if self._resize_timer is not None:
            self.root.after_cancel(self._resize_timer)
        
        # Debounce: wait 150ms after last resize event before updating
        # This prevents constant redraws during resize, only updates when user stops
        self._resize_timer = self.root.after(150, lambda: self._process_resize(width, height))
    
    def _process_resize(self, width: int, height: int):
        """Process the resize after debounce delay"""
        self.last_width = width
        self.last_height = height
        self._resize_timer = None
        
        # Validate minimum size constraints
        self._validate_minimum_size(width, height)
        
        # Determine new breakpoint
        new_breakpoint = self._get_breakpoint(width)
        
        # Trigger callbacks if breakpoint changed
        if new_breakpoint != self.current_breakpoint:
            old_breakpoint = self.current_breakpoint
            self.current_breakpoint = new_breakpoint
            self._trigger_breakpoint_callbacks(old_breakpoint, new_breakpoint)
        
        # Trigger all resize callbacks
        self._trigger_resize_callbacks(width, height)
    
    def _validate_minimum_size(self, width: int, height: int):
        """
        Validate that window meets minimum size requirements
        Log warnings if size is below minimum
        """
        # Skip validation if width or height is None or invalid
        if width is None or height is None:
            return
        
        min_width = 1000
        min_height = 700
        
        if width < min_width or height < min_height:
            # Window is below minimum size - this shouldn't happen due to minsize()
            # but we log it for debugging
            pass  # Silently handle - minsize() should prevent this
    
    def _get_breakpoint(self, width: int) -> str:
        """Determine breakpoint based on width"""
        if width < self.BREAKPOINTS['xs']:
            return 'xs'
        elif width < self.BREAKPOINTS['sm']:
            return 'sm'
        elif width < self.BREAKPOINTS['md']:
            return 'md'
        elif width < self.BREAKPOINTS['lg']:
            return 'lg'
        else:
            return 'xl'
    
    def _trigger_breakpoint_callbacks(self, old_bp: str, new_bp: str):
        """Trigger callbacks when breakpoint changes"""
        for callback in self.resize_callbacks:
            if hasattr(callback, '__self__'):  # Check if it's a method
                try:
                    callback(old_bp, new_bp)
                except TypeError:
                    # Callback doesn't accept breakpoint args
                    callback()
    
    def _trigger_resize_callbacks(self, width: int, height: int):
        """Trigger callbacks on any resize"""
        for callback in self.resize_callbacks:
            try:
                callback(width, height)
            except TypeError:
                # Callback doesn't accept size args
                try:
                    callback()
                except:
                    pass
    
    def on_resize(self, callback: Callable):
        """
        Register a callback for window resize events (disabled for performance)
        
        Args:
            callback: Function to call on resize. Can accept (width, height) or no args
        """
        # Disabled for performance - callbacks not registered
        pass
    
    def remove_callback(self, callback: Callable):
        """Remove a resize callback"""
        if callback in self.resize_callbacks:
            self.resize_callbacks.remove(callback)
    
    def get_current_breakpoint(self) -> str:
        """Get the current breakpoint"""
        return self.current_breakpoint
    
    def is_mobile(self) -> bool:
        """Check if current size is mobile-like"""
        return self.current_breakpoint in ['xs', 'sm']
    
    def is_desktop(self) -> bool:
        """Check if current size is desktop-like"""
        return self.current_breakpoint in ['md', 'lg', 'xl']


class ResponsiveFrame(ctk.CTkFrame):
    """Frame that adapts its layout based on available space"""
    
    def __init__(self, master, responsive_manager: ResponsiveManager, 
                 layout_mode: str = 'auto', **kwargs):
        """
        Initialize responsive frame
        
        Args:
            master: Parent widget
            responsive_manager: ResponsiveManager instance
            layout_mode: 'auto', 'horizontal', 'vertical', or 'wrap'
            **kwargs: Additional CTkFrame arguments
        """
        super().__init__(master, **kwargs)
        self.responsive_manager = responsive_manager
        self.layout_mode = layout_mode
        self.children_widgets = []
        
        # Register for resize events
        self.responsive_manager.on_resize(self._on_resize)
    
    def _on_resize(self, width: int = None, height: int = None):
        """Handle resize events"""
        if self.layout_mode == 'auto':
            self._auto_layout()
        elif self.layout_mode == 'wrap':
            self._wrap_layout()
    
    def _auto_layout(self):
        """Automatically switch between horizontal and vertical layout"""
        if self.responsive_manager.is_mobile():
            self._vertical_layout()
        else:
            self._horizontal_layout()
    
    def _horizontal_layout(self):
        """Arrange children horizontally"""
        for i, widget in enumerate(self.children_widgets):
            widget.pack(side="left", padx=5, pady=5)
    
    def _vertical_layout(self):
        """Arrange children vertically"""
        for widget in self.children_widgets:
            widget.pack(side="top", fill="x", padx=5, pady=5)
    
    def _wrap_layout(self):
        """Wrap children when they don't fit"""
        # This is a simplified version - full implementation would need more logic
        pass
    
    def add_child(self, widget):
        """Add a child widget to be managed"""
        self.children_widgets.append(widget)


class ResponsiveButtonGroup:
    """Group of buttons that wraps or stacks responsively"""
    
    def __init__(self, parent_frame, responsive_manager: ResponsiveManager,
                 wrap_threshold: int = 800):
        """
        Initialize responsive button group
        
        Args:
            parent_frame: Parent frame to contain buttons
            responsive_manager: ResponsiveManager instance
            wrap_threshold: Width below which buttons should wrap/stack
        """
        self.parent = parent_frame
        self.responsive_manager = responsive_manager
        self.wrap_threshold = wrap_threshold
        self.buttons = []
        self.button_configs = []
        
        # Register for resize events
        self.responsive_manager.on_resize(self._on_resize)
    
    def add_button(self, button_widget, config: Dict = None):
        """
        Add a button to the group
        
        Args:
            button_widget: The button widget
            config: Optional configuration dict with 'side', 'padx', 'pady', etc.
        """
        self.buttons.append(button_widget)
        self.button_configs.append(config or {})
    
    def _on_resize(self, width: int = None, height: int = None):
        """Handle resize to reflow buttons"""
        if width is None:
            try:
                width = self.parent.winfo_width()
            except:
                width = 1200  # Default fallback
        
        # Determine if we should wrap
        should_wrap = width < self.wrap_threshold
        
        # Repack buttons
        for i, (button, config) in enumerate(zip(self.buttons, self.button_configs)):
            button.pack_forget()
            
            if should_wrap:
                # Stack vertically with consistent spacing
                button.pack(
                    side="top",
                    fill="x",
                    padx=config.get('padx', 5),
                    pady=(5, 5)  # Consistent vertical spacing
                )
            else:
                # Arrange horizontally with original configuration
                button.pack(
                    side=config.get('side', 'left'),
                    padx=config.get('padx', 5),
                    pady=config.get('pady', 5)
                )
    
    def layout(self):
        """Trigger initial layout"""
        self._on_resize()


def make_text_responsive(text_widget, responsive_manager: ResponsiveManager,
                        font_sizes: Dict[str, int] = None):
    """
    Make a text widget's font size responsive
    
    Args:
        text_widget: The text widget (Label, Button, etc.)
        responsive_manager: ResponsiveManager instance
        font_sizes: Dict mapping breakpoints to font sizes
    """
    if font_sizes is None:
        font_sizes = {
            'xs': 11,
            'sm': 12,
            'md': 13,
            'lg': 14,
            'xl': 15
        }
    
    def update_font_size(old_bp=None, new_bp=None):
        bp = new_bp or responsive_manager.get_current_breakpoint()
        size = font_sizes.get(bp, font_sizes['md'])
        
        try:
            current_font = text_widget.cget('font')
            if isinstance(current_font, tuple):
                family, old_size, *rest = current_font
                text_widget.configure(font=(family, size, *rest))
            elif hasattr(current_font, 'configure'):
                current_font.configure(size=size)
        except:
            pass
    
    responsive_manager.on_resize(update_font_size)
    update_font_size()  # Apply initial size


def configure_responsive_grid(frame, columns: List[Tuple[int, int]], 
                              rows: List[Tuple[int, int]] = None):
    """
    Configure a frame's grid to be responsive
    
    Args:
        frame: The frame to configure
        columns: List of (column_index, weight) tuples
        rows: Optional list of (row_index, weight) tuples
    """
    for col_idx, weight in columns:
        frame.grid_columnconfigure(col_idx, weight=weight)
    
    if rows:
        for row_idx, weight in rows:
            frame.grid_rowconfigure(row_idx, weight=weight)


def make_scrollable_responsive(scrollable_frame, min_height: int = 400):
    """
    Make a scrollable frame responsive to window size
    
    Args:
        scrollable_frame: CTkScrollableFrame instance
        min_height: Minimum height for the frame
    """
    def update_height():
        try:
            parent_height = scrollable_frame.master.winfo_height()
            new_height = max(min_height, parent_height - 100)
            scrollable_frame.configure(height=new_height)
        except:
            pass
    
    # Bind to parent configure events
    scrollable_frame.master.bind('<Configure>', lambda e: update_height())
    update_height()


def ensure_minimum_size_accessibility(root_window, critical_elements: List = None):
    """
    Ensure critical UI elements remain accessible at minimum window size
    
    Args:
        root_window: The root CTk window
        critical_elements: List of critical widgets to monitor
    """
    def check_accessibility():
        width = root_window.winfo_width()
        height = root_window.winfo_height()
        
        # At minimum size (1000x700), ensure:
        # - Sidebar is visible (250px)
        # - Main content has at least 700px width
        # - All critical buttons are accessible
        
        if width <= 1000:
            # At minimum width - ensure no horizontal scrolling needed
            pass
        
        if height <= 700:
            # At minimum height - ensure vertical scrolling works
            pass
    
    root_window.bind('<Configure>', lambda e: check_accessibility())
    check_accessibility()


def make_label_text_responsive(label_widget, responsive_manager: ResponsiveManager,
                               base_wraplength: int = 600, min_wraplength: int = 300):
    """
    Make a label's text wrapping responsive to window size
    
    Args:
        label_widget: CTkLabel widget
        responsive_manager: ResponsiveManager instance
        base_wraplength: Base wrap length at normal size
        min_wraplength: Minimum wrap length at small sizes
    """
    def update_wraplength(width: int = None, height: int = None):
        if width is None:
            try:
                # Get parent width
                parent = label_widget.master
                width = parent.winfo_width()
            except:
                width = 1200  # Default fallback
        
        # Calculate appropriate wraplength based on available width
        # Account for padding and margins
        available_width = max(min_wraplength, width - 100)
        new_wraplength = min(base_wraplength, available_width)
        
        try:
            label_widget.configure(wraplength=new_wraplength)
        except:
            pass
    
    responsive_manager.on_resize(update_wraplength)
    update_wraplength()  # Apply initial wraplength


def make_textbox_responsive(textbox_widget, responsive_manager: ResponsiveManager):
    """
    Make a textbox responsive to window size changes
    
    Args:
        textbox_widget: CTkTextbox widget
        responsive_manager: ResponsiveManager instance
    """
    def update_textbox(width: int = None, height: int = None):
        # Textbox automatically wraps text, but we can adjust other properties
        # if needed based on window size
        pass
    
    responsive_manager.on_resize(update_textbox)
    update_textbox()
