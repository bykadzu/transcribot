"""
Modern UI Components for WisperFlow Design System

Provides glassmorphic and modern styled components including GlassFrame, ModernButton,
ModernCard, ModernInput, and ModernSwitch.
"""

import logging
from typing import Optional, Callable, Literal
from customtkinter import (
    CTkFrame, CTkButton, CTkEntry, CTkSwitch, CTkLabel, CTkComboBox, CTkSlider
)
from .colors import ColorPalette, DesignConstants
from .animations import AnimationManager

logger = logging.getLogger(__name__)


class GlassFrame(CTkFrame):
    """Frame with glassmorphism effect"""
    
    # Elevation configurations (solid colors for performance)
    ELEVATIONS = {
        'low': {
            'transparency': 1.0,  # Solid for performance
            'border_width': 1,
            'shadow_color': '#00000020',
        },
        'medium': {
            'transparency': 1.0,  # Solid for performance
            'border_width': 1,
            'shadow_color': '#00000030',
        },
        'high': {
            'transparency': 1.0,  # Solid for performance
            'border_width': 2,
            'shadow_color': '#00000040',
        },
    }
    
    def __init__(
        self,
        master,
        blur_strength: int = 10,
        transparency: float = 0.7,
        elevation: Literal['low', 'medium', 'high'] = 'medium',
        corner_radius: Optional[int] = None,
        border_color: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize GlassFrame with glassmorphism styling
        
        Args:
            master: Parent widget
            blur_strength: Blur strength (not directly supported in CTk, for future use)
            transparency: Transparency level (0.0 to 1.0)
            elevation: Elevation level ('low', 'medium', 'high')
            corner_radius: Corner radius in pixels
            border_color: Border color (hex)
            **kwargs: Additional CTkFrame arguments
        """
        self.blur_strength = blur_strength
        self.elevation_level = elevation
        
        # Get elevation config
        elevation_config = self.ELEVATIONS.get(elevation, self.ELEVATIONS['medium'])
        
        # Override transparency if provided
        if transparency != 0.7:
            elevation_config = elevation_config.copy()
            elevation_config['transparency'] = transparency
        
        self.transparency = elevation_config['transparency']
        
        # Set default corner radius
        if corner_radius is None:
            corner_radius = DesignConstants.get_radius('lg')
        
        # Get base surface color and apply transparency
        base_color = ColorPalette.get_theme_color('surface', 'dark')
        fg_color = self._apply_transparency(base_color, self.transparency)
        
        # Set border color with subtle gradient effect
        if border_color is None:
            border_color = ColorPalette.get_theme_color('border', 'dark')
        
        # Initialize parent with glassmorphic styling
        super().__init__(
            master,
            fg_color=fg_color,
            corner_radius=corner_radius,
            border_width=elevation_config['border_width'],
            border_color=border_color,
            **kwargs
        )
        
        logger.debug(f"GlassFrame created with elevation '{elevation}', "
                    f"transparency {self.transparency}")
    
    def _apply_transparency(self, hex_color: str, alpha: float) -> str:
        """
        Apply transparency to hex color
        
        Args:
            hex_color: Base color (hex)
            alpha: Alpha value (0.0 to 1.0)
            
        Returns:
            Color tuple (for CustomTkinter compatibility) or hex string
        """
        # Remove # if present
        hex_color = hex_color.lstrip('#')
        
        # Convert hex to RGB
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        
        # Return as tuple for CustomTkinter (it handles transparency internally)
        # For now, just return the base color without alpha since CTk doesn't fully support it
        return f"#{hex_color}"
    
    def set_elevation(self, elevation: Literal['low', 'medium', 'high']):
        """
        Change elevation level
        
        Args:
            elevation: New elevation level
        """
        if elevation not in self.ELEVATIONS:
            logger.warning(f"Invalid elevation '{elevation}', using 'medium'")
            elevation = 'medium'
        
        self.elevation_level = elevation
        config = self.ELEVATIONS[elevation]
        
        # Update transparency
        self.transparency = config['transparency']
        base_color = ColorPalette.get_theme_color('surface', 'dark')
        fg_color = self._apply_transparency(base_color, self.transparency)
        
        # Update frame styling
        self.configure(
            fg_color=fg_color,
            border_width=config['border_width']
        )
        
        logger.debug(f"Elevation changed to '{elevation}'")



class ModernButton(CTkButton):
    """Modern button with animations and variants"""
    
    # Button variant configurations
    VARIANTS = {
        'primary': {
            'fg_color': ColorPalette.get_theme_color('accent', 'dark'),
            'hover_color': ColorPalette.get_theme_color('accent_hover', 'dark'),
            'text_color': '#ffffff',
            'border_width': 0,
        },
        'secondary': {
            'fg_color': ColorPalette.get_theme_color('surface', 'dark'),
            'hover_color': ColorPalette.get_theme_color('surface_hover', 'dark'),
            'text_color': ColorPalette.get_theme_color('text_primary', 'dark'),
            'border_width': 1,
            'border_color': ColorPalette.get_theme_color('border', 'dark'),
        },
        'ghost': {
            'fg_color': 'transparent',
            'hover_color': ColorPalette.get_theme_color('surface', 'dark'),
            'text_color': ColorPalette.get_theme_color('text_primary', 'dark'),
            'border_width': 0,
        },
        'danger': {
            'fg_color': ColorPalette.get_semantic('error'),
            'hover_color': ColorPalette.get_semantic('error_hover'),
            'text_color': '#ffffff',
            'border_width': 0,
        },
    }
    
    def __init__(
        self,
        master,
        variant: Literal['primary', 'secondary', 'ghost', 'danger'] = 'primary',
        icon: Optional[any] = None,
        icon_spacing: int = 8,
        animate_hover: bool = True,
        animate_press: bool = True,
        **kwargs
    ):
        """
        Initialize ModernButton with variant styling
        
        Args:
            master: Parent widget
            variant: Button variant ('primary', 'secondary', 'ghost', 'danger')
            icon: Optional icon (PhotoImage)
            icon_spacing: Spacing between icon and text
            animate_hover: Enable hover animation
            animate_press: Enable press animation
            **kwargs: Additional CTkButton arguments
        """
        self.variant = variant
        self.animate_hover = animate_hover
        self.animate_press = animate_press
        self._is_pressed = False
        
        # Get variant config
        variant_config = self.VARIANTS.get(variant, self.VARIANTS['primary'])
        
        # Set default padding
        if 'width' not in kwargs:
            kwargs['width'] = 120
        if 'height' not in kwargs:
            kwargs['height'] = 40
        
        # Set corner radius
        if 'corner_radius' not in kwargs:
            kwargs['corner_radius'] = DesignConstants.get_radius('md')
        
        # Apply variant styling
        button_kwargs = {
            'fg_color': variant_config['fg_color'],
            'hover_color': variant_config['hover_color'],
            'text_color': variant_config['text_color'],
            'border_width': variant_config.get('border_width', 0),
        }
        
        if 'border_color' in variant_config:
            button_kwargs['border_color'] = variant_config['border_color']
        
        # Add icon if provided
        if icon:
            button_kwargs['image'] = icon
            button_kwargs['compound'] = 'left'
        
        # Merge with user kwargs
        button_kwargs.update(kwargs)
        
        # Initialize parent
        super().__init__(master, **button_kwargs)
        
        # Setup animations
        if animate_hover or animate_press:
            self._setup_animations()
        
        logger.debug(f"ModernButton created with variant '{variant}'")
    
    def _setup_animations(self):
        """Setup hover and press animations"""
        try:
            # Store original colors
            self._normal_color = self.cget('fg_color')
            self._hover_color = self.cget('hover_color')
            
            if self.animate_hover:
                # Hover animation is handled by CTkButton's built-in hover_color
                pass
            
            if self.animate_press:
                # Bind press animation
                self.bind('<ButtonPress-1>', self._on_press)
                self.bind('<ButtonRelease-1>', self._on_release)
            
            logger.debug("Button animations setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up button animations: {e}")
    
    def _on_press(self, event):
        """Handle button press animation"""
        if self._is_pressed:
            return
        
        self._is_pressed = True
        
        try:
            # Scale down effect (simulated with slight color darkening)
            # CustomTkinter doesn't support transforms, so we darken the color
            from .colors import ColorUtils
            current_color = self.cget('fg_color')
            if isinstance(current_color, str) and current_color != 'transparent':
                pressed_color = ColorUtils.darken(current_color, 0.1)
                self.configure(fg_color=pressed_color)
        except Exception as e:
            logger.error(f"Error in press animation: {e}")
    
    def _on_release(self, event):
        """Handle button release animation"""
        if not self._is_pressed:
            return
        
        self._is_pressed = False
        
        try:
            # Restore normal color
            self.configure(fg_color=self._normal_color)
        except Exception as e:
            logger.error(f"Error in release animation: {e}")
    
    def set_variant(self, variant: Literal['primary', 'secondary', 'ghost', 'danger']):
        """
        Change button variant
        
        Args:
            variant: New variant
        """
        if variant not in self.VARIANTS:
            logger.warning(f"Invalid variant '{variant}', using 'primary'")
            variant = 'primary'
        
        self.variant = variant
        config = self.VARIANTS[variant]
        
        # Update button styling
        update_kwargs = {
            'fg_color': config['fg_color'],
            'hover_color': config['hover_color'],
            'text_color': config['text_color'],
            'border_width': config.get('border_width', 0),
        }
        
        if 'border_color' in config:
            update_kwargs['border_color'] = config['border_color']
        
        self.configure(**update_kwargs)
        
        # Update stored colors
        self._normal_color = config['fg_color']
        self._hover_color = config['hover_color']
        
        logger.debug(f"Button variant changed to '{variant}'")
    
    def configure(self, **kwargs):
        """Override configure to handle state changes"""
        # Handle disabled state
        if 'state' in kwargs:
            state = kwargs['state']
            if state == 'disabled':
                # Reduce opacity for disabled state
                # Store original color if not already stored
                if not hasattr(self, '_original_fg_color'):
                    self._original_fg_color = self.cget('fg_color')
                
                # Apply disabled styling (reduced opacity simulation)
                from .colors import ColorUtils
                if isinstance(self._original_fg_color, str) and self._original_fg_color != 'transparent':
                    disabled_color = ColorUtils.blend_colors(
                        self._original_fg_color,
                        ColorPalette.get_theme_color('surface', 'dark'),
                        0.6
                    )
                    kwargs['fg_color'] = disabled_color
            elif state == 'normal' and hasattr(self, '_original_fg_color'):
                # Restore original color
                kwargs['fg_color'] = self._original_fg_color
        
        super().configure(**kwargs)



class ModernCard(GlassFrame):
    """Card component with glassmorphic styling and hover effects"""
    
    def __init__(
        self,
        master,
        elevation: Literal['low', 'medium', 'high'] = 'medium',
        hover_effect: bool = True,
        padding: Optional[int] = None,
        **kwargs
    ):
        """
        Initialize ModernCard with card-specific styling
        
        Args:
            master: Parent widget
            elevation: Elevation level ('low', 'medium', 'high')
            hover_effect: Enable hover lift effect
            padding: Internal padding (uses design system spacing if None)
            **kwargs: Additional GlassFrame arguments
        """
        self.hover_effect_enabled = hover_effect
        self._is_hovering = False
        self._original_elevation = elevation
        
        # Set default padding
        if padding is None:
            padding = DesignConstants.get_spacing('lg')
        
        # Initialize parent GlassFrame
        super().__init__(
            master,
            elevation=elevation,
            **kwargs
        )
        
        # Apply padding using grid configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Setup hover effects
        if hover_effect:
            self._setup_hover_effects()
        
        logger.debug(f"ModernCard created with elevation '{elevation}'")
    
    def _setup_hover_effects(self):
        """Setup hover lift and shadow effects"""
        try:
            # Bind hover events
            self.bind('<Enter>', self._on_hover_enter)
            self.bind('<Leave>', self._on_hover_leave)
            
            # Also bind to all children
            self._bind_hover_to_children(self)
            
            logger.debug("Card hover effects setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up card hover effects: {e}")
    
    def _bind_hover_to_children(self, widget):
        """Recursively bind hover events to all children"""
        try:
            for child in widget.winfo_children():
                child.bind('<Enter>', self._on_hover_enter)
                child.bind('<Leave>', self._on_hover_leave)
                self._bind_hover_to_children(child)
        except Exception as e:
            logger.debug(f"Could not bind hover to child: {e}")
    
    def _on_hover_enter(self, event):
        """Handle hover enter - subtle lift effect"""
        if self._is_hovering:
            return
        
        self._is_hovering = True
        
        try:
            # Increase elevation for lift effect
            if self._original_elevation == 'low':
                new_elevation = 'medium'
            elif self._original_elevation == 'medium':
                new_elevation = 'high'
            else:
                new_elevation = 'high'
            
            self.set_elevation(new_elevation)
            
            # Subtle color transition
            from .colors import ColorUtils
            current_color = ColorPalette.get_theme_color('surface', 'dark')
            hover_color = ColorUtils.lighten(current_color, 0.05)
            
            AnimationManager.smooth_color_transition(
                self,
                self.cget('fg_color'),
                self._apply_transparency(hover_color, self.transparency),
                duration=200,
                property_name='fg_color'
            )
            
        except Exception as e:
            logger.error(f"Error in hover enter: {e}")
    
    def _on_hover_leave(self, event):
        """Handle hover leave - return to normal"""
        if not self._is_hovering:
            return
        
        # Check if mouse is actually leaving the card (not just entering a child)
        try:
            x, y = event.x_root, event.y_root
            widget_x = self.winfo_rootx()
            widget_y = self.winfo_rooty()
            widget_width = self.winfo_width()
            widget_height = self.winfo_height()
            
            # If mouse is still within card bounds, don't trigger leave
            if (widget_x <= x <= widget_x + widget_width and
                widget_y <= y <= widget_y + widget_height):
                return
        except:
            pass
        
        self._is_hovering = False
        
        try:
            # Restore original elevation
            self.set_elevation(self._original_elevation)
            
            # Restore original color
            original_color = ColorPalette.get_theme_color('surface', 'dark')
            
            AnimationManager.smooth_color_transition(
                self,
                self.cget('fg_color'),
                self._apply_transparency(original_color, self.transparency),
                duration=200,
                property_name='fg_color'
            )
            
        except Exception as e:
            logger.error(f"Error in hover leave: {e}")
    
    def set_hover_effect(self, enabled: bool):
        """
        Enable or disable hover effect
        
        Args:
            enabled: True to enable, False to disable
        """
        self.hover_effect_enabled = enabled
        
        if not enabled:
            # Unbind hover events
            self.unbind('<Enter>')
            self.unbind('<Leave>')
            
            # Restore original elevation if currently hovering
            if self._is_hovering:
                self._is_hovering = False
                self.set_elevation(self._original_elevation)
        else:
            # Re-setup hover effects
            self._setup_hover_effects()
        
        logger.debug(f"Card hover effect {'enabled' if enabled else 'disabled'}")



class ModernInput(CTkEntry):
    """Modern input field with focus effects and optional icon"""
    
    def __init__(
        self,
        master,
        icon: Optional[any] = None,
        icon_position: Literal['left', 'right'] = 'left',
        animate_focus: bool = True,
        **kwargs
    ):
        """
        Initialize ModernInput with modern styling
        
        Args:
            master: Parent widget
            icon: Optional icon (PhotoImage) - Note: CTkEntry doesn't natively support icons
            icon_position: Icon position ('left' or 'right')
            animate_focus: Enable focus animation
            **kwargs: Additional CTkEntry arguments
        """
        self.icon = icon
        self.icon_position = icon_position
        self.animate_focus = animate_focus
        self._is_focused = False
        
        # Set default styling
        if 'height' not in kwargs:
            kwargs['height'] = 40
        
        if 'corner_radius' not in kwargs:
            kwargs['corner_radius'] = DesignConstants.get_radius('md')
        
        if 'border_width' not in kwargs:
            kwargs['border_width'] = 1
        
        if 'border_color' not in kwargs:
            kwargs['border_color'] = ColorPalette.get_theme_color('border', 'dark')
        
        if 'fg_color' not in kwargs:
            kwargs['fg_color'] = ColorPalette.get_theme_color('surface', 'dark')
        
        if 'text_color' not in kwargs:
            kwargs['text_color'] = ColorPalette.get_theme_color('text_primary', 'dark')
        
        # Initialize parent
        super().__init__(master, **kwargs)
        
        # Store original border color
        self._normal_border_color = self.cget('border_color')
        self._focus_border_color = ColorPalette.get_theme_color('accent', 'dark')
        
        # Setup focus animations
        if animate_focus:
            self._setup_focus_animations()
        
        logger.debug("ModernInput created")
    
    def _setup_focus_animations(self):
        """Setup focus animation with accent color"""
        try:
            # Bind focus events
            self.bind('<FocusIn>', self._on_focus_in)
            self.bind('<FocusOut>', self._on_focus_out)
            
            logger.debug("Input focus animations setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up input focus animations: {e}")
    
    def _on_focus_in(self, event):
        """Handle focus in - animate border to accent color"""
        if self._is_focused:
            return
        
        self._is_focused = True
        
        try:
            # Animate border color to accent
            AnimationManager.smooth_color_transition(
                self,
                self._normal_border_color,
                self._focus_border_color,
                duration=200,
                property_name='border_color'
            )
            
            # Increase border width slightly
            self.configure(border_width=2)
            
        except Exception as e:
            logger.error(f"Error in focus in animation: {e}")
    
    def _on_focus_out(self, event):
        """Handle focus out - return to normal border"""
        if not self._is_focused:
            return
        
        self._is_focused = False
        
        try:
            # Animate border color back to normal
            AnimationManager.smooth_color_transition(
                self,
                self._focus_border_color,
                self._normal_border_color,
                duration=200,
                property_name='border_color'
            )
            
            # Restore normal border width
            self.configure(border_width=1)
            
        except Exception as e:
            logger.error(f"Error in focus out animation: {e}")
    
    def set_icon(self, icon: any):
        """
        Set or update icon (Note: CTkEntry doesn't natively support icons)
        
        Args:
            icon: PhotoImage icon
        """
        self.icon = icon
        logger.debug("Input icon updated (display not implemented in CTkEntry)")



class ModernSwitch(CTkSwitch):
    """Modern toggle switch with smooth animation"""
    
    def __init__(
        self,
        master,
        animate_toggle: bool = True,
        **kwargs
    ):
        """
        Initialize ModernSwitch with modern styling
        
        Args:
            master: Parent widget
            animate_toggle: Enable smooth toggle animation
            **kwargs: Additional CTkSwitch arguments
        """
        self.animate_toggle = animate_toggle
        
        # Set default styling
        if 'progress_color' not in kwargs:
            kwargs['progress_color'] = ColorPalette.get_theme_color('accent', 'dark')
        
        if 'button_color' not in kwargs:
            kwargs['button_color'] = '#ffffff'
        
        if 'button_hover_color' not in kwargs:
            kwargs['button_hover_color'] = '#f0f0f0'
        
        if 'fg_color' not in kwargs:
            kwargs['fg_color'] = ColorPalette.get_theme_color('surface_hover', 'dark')
        
        # Initialize parent
        super().__init__(master, **kwargs)
        
        # Setup toggle animation
        if animate_toggle:
            self._setup_toggle_animation()
        
        logger.debug("ModernSwitch created")
    
    def _setup_toggle_animation(self):
        """Setup smooth toggle animation"""
        try:
            # Store original command
            self._original_command = self.cget('command')
            
            # Wrap command with animation
            def animated_toggle():
                # CTkSwitch handles its own animation internally
                # We can add additional effects here if needed
                
                # Call original command if it exists
                if self._original_command:
                    self._original_command()
            
            # Note: We don't override the command as CTkSwitch handles animation internally
            
            logger.debug("Switch toggle animation setup complete")
            
        except Exception as e:
            logger.error(f"Error setting up switch toggle animation: {e}")
    
    def toggle(self, event=None):
        """Toggle switch state with animation"""
        try:
            # Toggle the switch
            if self.get() == 1:
                self.deselect()
            else:
                self.select()
            
            logger.debug(f"Switch toggled to {self.get()}")
            
        except Exception as e:
            logger.error(f"Error toggling switch: {e}")


class ModernComboBox(CTkComboBox):
    """Modern dropdown/combobox with enhanced styling"""
    
    def __init__(
        self,
        master,
        **kwargs
    ):
        """
        Initialize ModernComboBox with modern styling
        
        Args:
            master: Parent widget
            **kwargs: Additional CTkComboBox arguments
        """
        # Set default modern styling
        if 'fg_color' not in kwargs:
            kwargs['fg_color'] = ColorPalette.get_theme_color('surface', 'dark')
        
        if 'border_color' not in kwargs:
            kwargs['border_color'] = ColorPalette.get_theme_color('border', 'dark')
        
        if 'button_color' not in kwargs:
            kwargs['button_color'] = ColorPalette.get_theme_color('surface_hover', 'dark')
        
        if 'button_hover_color' not in kwargs:
            kwargs['button_hover_color'] = ColorPalette.get_theme_color('accent', 'dark')
        
        if 'dropdown_fg_color' not in kwargs:
            kwargs['dropdown_fg_color'] = ColorPalette.get_theme_color('surface', 'dark')
        
        if 'dropdown_hover_color' not in kwargs:
            kwargs['dropdown_hover_color'] = ColorPalette.get_theme_color('surface_hover', 'dark')
        
        if 'corner_radius' not in kwargs:
            kwargs['corner_radius'] = DesignConstants.get_radius('md')
        
        # Initialize parent
        super().__init__(master, **kwargs)
        
        logger.debug("ModernComboBox created")


class ModernSlider(CTkSlider):
    """Modern slider with enhanced styling"""
    
    def __init__(
        self,
        master,
        **kwargs
    ):
        """
        Initialize ModernSlider with modern styling
        
        Args:
            master: Parent widget
            **kwargs: Additional CTkSlider arguments
        """
        # Set default modern styling
        if 'fg_color' not in kwargs:
            kwargs['fg_color'] = ColorPalette.get_theme_color('surface_hover', 'dark')
        
        if 'progress_color' not in kwargs:
            kwargs['progress_color'] = ColorPalette.get_theme_color('accent', 'dark')
        
        if 'button_color' not in kwargs:
            kwargs['button_color'] = ColorPalette.get_theme_color('accent', 'dark')
        
        if 'button_hover_color' not in kwargs:
            kwargs['button_hover_color'] = ColorPalette.get_theme_color('accent_hover', 'dark')
        
        # Initialize parent
        super().__init__(master, **kwargs)
        
        logger.debug("ModernSlider created")


class ModernSidebar(GlassFrame):
    """Modern sidebar with icons, animations, and glassmorphic styling"""
    
    def __init__(
        self,
        master,
        icon_manager,
        width: int = 250,
        **kwargs
    ):
        """
        Initialize ModernSidebar with glassmorphic background
        
        Args:
            master: Parent widget
            icon_manager: IconManager instance for loading icons
            width: Sidebar width in pixels
            **kwargs: Additional GlassFrame arguments
        """
        self.icon_manager = icon_manager
        self.nav_items = {}
        self.active_item = None
        self._nav_buttons = {}
        
        # Set default glassmorphic styling
        if 'elevation' not in kwargs:
            kwargs['elevation'] = 'medium'
        
        if 'corner_radius' not in kwargs:
            kwargs['corner_radius'] = 0  # Sidebar typically has no corner radius
        
        # Initialize parent GlassFrame
        super().__init__(master, **kwargs)
        
        # Configure sidebar
        self.configure(width=width)
        self.grid_rowconfigure(100, weight=1)  # Spacer row for pushing footer to bottom
        
        logger.debug(f"ModernSidebar created with width {width}px")
    
    def add_nav_item(
        self,
        key: str,
        label: str,
        icon: str,
        command: Callable,
        row: int
    ):
        """
        Add navigation item with icon and text
        
        Args:
            key: Unique identifier for the nav item
            label: Display label text
            icon: Icon name from IconManager
            command: Callback function when clicked
            row: Grid row position
        """
        try:
            # Create navigation button
            button = self._create_nav_button(label, icon, command)
            button.grid(row=row, column=0, padx=20, pady=5, sticky="ew")
            
            # Store button reference
            self._nav_buttons[key] = button
            self.nav_items[key] = {
                'button': button,
                'label': label,
                'icon': icon,
                'command': command
            }
            
            logger.debug(f"Added nav item: {key} ({label})")
            
        except Exception as e:
            logger.error(f"Error adding nav item '{key}': {e}")
    
    def _create_nav_button(
        self,
        label: str,
        icon_name: str,
        command: Callable
    ) -> CTkButton:
        """
        Create styled navigation button with text only (clean, minimal design)
        
        Args:
            label: Button label text
            icon_name: Icon name (not used, kept for compatibility)
            command: Button command callback
            
        Returns:
            Configured CTkButton
        """
        try:
            # Create button with text only (no icons for cleaner look)
            button = CTkButton(
                self,
                text=label,
                image=None,
                compound='left',
                command=command,
                height=45,
                font=('Segoe UI', 14),
                fg_color='transparent',
                text_color=ColorPalette.get_theme_color('text_primary', 'dark'),
                hover_color=ColorPalette.get_theme_color('surface_hover', 'dark'),
                anchor='w',
                corner_radius=DesignConstants.get_radius('md')
            )
            
            # Add press animation
            self._setup_button_press_animation(button)
            
            logger.debug(f"Created nav button: {label}")
            return button
            
        except Exception as e:
            logger.error(f"Error creating nav button '{label}': {e}")
            # Fallback to simple button
            return CTkButton(
                self,
                text=label,
                command=command,
                height=45,
                fg_color='transparent',
                anchor='w'
            )
    
    def _setup_button_press_animation(self, button: CTkButton):
        """
        Setup press animation for navigation button (disabled for performance)
        
        Args:
            button: Button to add animation to
        """
        # Disabled for better performance
        pass
    
    def set_active(self, key: str):
        """
        Set active navigation item with animation
        
        Args:
            key: Key of the nav item to activate
        """
        if key not in self.nav_items:
            logger.warning(f"Nav item '{key}' not found")
            return
        
        try:
            # Deactivate previous active item
            if self.active_item and self.active_item in self._nav_buttons:
                prev_button = self._nav_buttons[self.active_item]
                prev_button.configure(
                    fg_color='transparent',
                    text_color=ColorPalette.get_theme_color('text_primary', 'dark')
                )
            
            # Activate new item
            button = self._nav_buttons[key]
            accent_color = ColorPalette.get_theme_color('accent', 'dark')
            
            # Animate to active state
            AnimationManager.smooth_color_transition(
                button,
                'transparent',
                accent_color,
                duration=200,
                property_name='fg_color'
            )
            
            # Update text color
            button.configure(text_color='#ffffff')
            
            # Update active item
            self.active_item = key
            
            logger.debug(f"Set active nav item: {key}")
            
        except Exception as e:
            logger.error(f"Error setting active nav item '{key}': {e}")
    
    def get_active(self) -> Optional[str]:
        """
        Get the currently active navigation item key
        
        Returns:
            Active item key or None
        """
        return self.active_item
    
    def update_nav_item_icon(self, key: str, new_icon: str):
        """
        Update icon for a navigation item
        
        Args:
            key: Nav item key
            new_icon: New icon name
        """
        if key not in self.nav_items:
            logger.warning(f"Nav item '{key}' not found")
            return
        
        try:
            button = self._nav_buttons[key]
            icon = self.icon_manager.get_icon(new_icon, size=20, color='#ffffff')
            
            if icon:
                button.configure(image=icon)
                self.nav_items[key]['icon'] = new_icon
                logger.debug(f"Updated icon for nav item '{key}'")
            else:
                # Use Unicode fallback
                fallback = self.icon_manager.get_unicode_fallback(new_icon)
                label = self.nav_items[key]['label']
                button.configure(text=f"{fallback}  {label}", image=None)
                
        except Exception as e:
            logger.error(f"Error updating nav item icon '{key}': {e}")
    
    def remove_nav_item(self, key: str):
        """
        Remove a navigation item
        
        Args:
            key: Nav item key to remove
        """
        if key not in self.nav_items:
            logger.warning(f"Nav item '{key}' not found")
            return
        
        try:
            # Destroy button
            button = self._nav_buttons[key]
            button.destroy()
            
            # Remove from tracking
            del self._nav_buttons[key]
            del self.nav_items[key]
            
            # Clear active if this was active
            if self.active_item == key:
                self.active_item = None
            
            logger.debug(f"Removed nav item: {key}")
            
        except Exception as e:
            logger.error(f"Error removing nav item '{key}': {e}")
