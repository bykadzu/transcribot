"""
Animation Manager for WisperFlow Design System

Provides smooth animations and transitions with easing functions.
"""

import logging
from typing import Callable, Optional, Dict, Any
import math

logger = logging.getLogger(__name__)

# Import performance monitor
try:
    from .performance import get_performance_monitor
    _performance_monitor = get_performance_monitor()
    
    # Set callback to sync performance mode
    def _on_performance_mode_change(enabled: bool):
        """Callback when performance mode changes"""
        AnimationManager.set_performance_mode(enabled)
    
    _performance_monitor.set_performance_callback(_on_performance_mode_change)
except ImportError:
    _performance_monitor = None
    logger.warning("Performance monitor not available")


class AnimationManager:
    """Manages UI animations and transitions"""
    
    # Optimized animation durations (in milliseconds)
    DURATION_INSTANT = 100      # Very quick feedback
    DURATION_FAST = 150         # Quick transitions
    DURATION_NORMAL = 200       # Standard transitions
    DURATION_SLOW = 300         # Deliberate animations
    DURATION_PULSE = 1500       # Breathing/pulse effects
    
    # Animation state tracking to prevent conflicts
    _active_animations: Dict[int, bool] = {}
    _performance_mode: bool = True  # Start in performance mode for better responsiveness
    
    @staticmethod
    def _get_widget_id(widget) -> int:
        """Get unique ID for widget"""
        return id(widget)
    
    @staticmethod
    def _is_animating(widget) -> bool:
        """Check if widget is currently animating"""
        widget_id = AnimationManager._get_widget_id(widget)
        return AnimationManager._active_animations.get(widget_id, False)
    
    @staticmethod
    def _set_animating(widget, state: bool):
        """Set animation state for widget"""
        widget_id = AnimationManager._get_widget_id(widget)
        AnimationManager._active_animations[widget_id] = state
    
    @staticmethod
    def set_performance_mode(enabled: bool):
        """
        Enable/disable performance mode
        When enabled, animations are disabled for better performance
        
        Args:
            enabled: True to disable animations, False to enable
        """
        AnimationManager._performance_mode = enabled
        logger.info(f"Performance mode {'enabled' if enabled else 'disabled'}")
    
    @staticmethod
    def is_performance_mode() -> bool:
        """Check if performance mode is enabled"""
        return AnimationManager._performance_mode
    
    @staticmethod
    def ease_linear(t: float) -> float:
        """Linear easing function"""
        return t
    
    @staticmethod
    def ease_in_quad(t: float) -> float:
        """Quadratic ease-in"""
        return t * t
    
    @staticmethod
    def ease_out_quad(t: float) -> float:
        """Quadratic ease-out"""
        return t * (2 - t)
    
    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """Quadratic ease-in-out"""
        if t < 0.5:
            return 2 * t * t
        return -1 + (4 - 2 * t) * t
    
    @staticmethod
    def ease_in_cubic(t: float) -> float:
        """Cubic ease-in"""
        return t * t * t
    
    @staticmethod
    def ease_out_cubic(t: float) -> float:
        """Cubic ease-out"""
        t -= 1
        return t * t * t + 1
    
    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """Cubic ease-in-out"""
        if t < 0.5:
            return 4 * t * t * t
        t = 2 * t - 2
        return (t * t * t + 2) / 2
    
    @staticmethod
    def ease_out_elastic(t: float) -> float:
        """Elastic ease-out (bouncy)"""
        if t == 0 or t == 1:
            return t
        p = 0.3
        return math.pow(2, -10 * t) * math.sin((t - p / 4) * (2 * math.pi) / p) + 1
    
    @staticmethod
    def get_easing_function(easing: str) -> Callable[[float], float]:
        """
        Get easing function by name
        
        Args:
            easing: Easing function name
            
        Returns:
            Easing function
        """
        easing_map = {
            'linear': AnimationManager.ease_linear,
            'ease-in': AnimationManager.ease_in_quad,
            'ease-out': AnimationManager.ease_out_quad,
            'ease-in-out': AnimationManager.ease_in_out_quad,
            'ease-in-cubic': AnimationManager.ease_in_cubic,
            'ease-out-cubic': AnimationManager.ease_out_cubic,
            'ease-in-out-cubic': AnimationManager.ease_in_out_cubic,
            'ease-out-elastic': AnimationManager.ease_out_elastic,
        }
        return easing_map.get(easing, AnimationManager.ease_in_out_quad)
    
    @staticmethod
    def fade_in(widget, duration: int = None, easing: str = 'ease-out',
                callback: Optional[Callable] = None):
        """
        Fade in animation (opacity 0 to 1)
        
        Note: CustomTkinter doesn't support direct opacity changes,
        so this simulates fade by adjusting widget visibility and colors
        
        Args:
            widget: Widget to animate
            duration: Animation duration in milliseconds (default: DURATION_NORMAL)
            easing: Easing function name
            callback: Optional callback when animation completes
        """
        if duration is None:
            duration = AnimationManager.DURATION_NORMAL
        
        # Skip animation in performance mode
        if AnimationManager._performance_mode:
            # Just call callback if provided
            if callback:
                callback()
            return
        
        if AnimationManager._is_animating(widget):
            logger.debug(f"Widget already animating, skipping fade_in")
            return
        
        AnimationManager._set_animating(widget, True)
        
        try:
            # CustomTkinter doesn't support alpha/opacity animations
            # Widget should already be visible from parent layout
            # Just mark animation complete
            AnimationManager._set_animating(widget, False)
            
            if callback:
                widget.after(duration, callback)
                
            logger.debug(f"Fade in animation completed for {type(widget).__name__}")
            
        except Exception as e:
            logger.error(f"Error in fade_in animation: {e}")
            AnimationManager._set_animating(widget, False)
    
    @staticmethod
    def scale_on_hover(widget, scale_factor: float = 1.05, duration: int = None):
        """
        Scale animation on hover
        
        Note: CustomTkinter doesn't support transforms, so this is a placeholder
        for future implementation or can be simulated with size changes
        
        Args:
            widget: Widget to animate
            scale_factor: Scale multiplier
            duration: Animation duration in milliseconds (default: DURATION_FAST)
        """
        if duration is None:
            duration = AnimationManager.DURATION_FAST
        
        # Skip in performance mode
        if AnimationManager._performance_mode:
            return
        try:
            original_width = widget.cget("width") if hasattr(widget, 'cget') else None
            original_height = widget.cget("height") if hasattr(widget, 'cget') else None
            
            def on_enter(event):
                if original_width and original_height:
                    try:
                        new_width = int(original_width * scale_factor)
                        new_height = int(original_height * scale_factor)
                        widget.configure(width=new_width, height=new_height)
                    except:
                        pass
            
            def on_leave(event):
                if original_width and original_height:
                    try:
                        widget.configure(width=original_width, height=original_height)
                    except:
                        pass
            
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            
            logger.debug(f"Scale on hover bound to {type(widget).__name__}")
            
        except Exception as e:
            logger.error(f"Error in scale_on_hover: {e}")
    
    @staticmethod
    def pulse_effect(widget, duration: int = None, color_start: str = '#fbbf24',
                    color_end: str = '#f59e0b'):
        """
        Pulsing glow effect for recording button
        
        Args:
            widget: Widget to animate
            duration: Pulse cycle duration in milliseconds (default: DURATION_PULSE)
            color_start: Starting color
            color_end: Ending color
        """
        if duration is None:
            duration = AnimationManager.DURATION_PULSE
        
        # Skip in performance mode
        if AnimationManager._performance_mode:
            return
        
        if not hasattr(widget, 'configure'):
            return
        
        steps = 30
        step_duration = duration // steps
        
        def animate_step(step: int, direction: int = 1):
            if step < 0 or step > steps:
                direction *= -1
                step = max(0, min(steps, step))
            
            try:
                # Start performance monitoring
                if _performance_monitor:
                    _performance_monitor.start_frame()
                
                # Calculate progress with easing
                progress = step / steps
                eased = AnimationManager.ease_in_out_quad(progress)
                
                # Interpolate color
                color = AnimationManager._interpolate_color(
                    color_start, color_end, eased
                )
                
                # Apply color
                widget.configure(fg_color=color)
                
                # End performance monitoring
                if _performance_monitor:
                    _performance_monitor.end_frame()
                
                # Schedule next step
                next_step = step + direction
                widget.after(step_duration, lambda: animate_step(next_step, direction))
                
            except Exception as e:
                logger.error(f"Error in pulse_effect step: {e}")
        
        try:
            animate_step(0, 1)
            logger.debug(f"Pulse effect started on {type(widget).__name__}")
        except Exception as e:
            logger.error(f"Error starting pulse_effect: {e}")
    
    @staticmethod
    def slide_in(widget, direction: str = 'left', duration: int = None,
                easing: str = 'ease-out', callback: Optional[Callable] = None):
        """
        Slide in animation
        
        Note: Limited by CustomTkinter's capabilities, shows widget immediately
        
        Args:
            widget: Widget to animate
            direction: Slide direction ('left', 'right', 'top', 'bottom')
            duration: Animation duration in milliseconds (default: DURATION_SLOW)
            easing: Easing function name
            callback: Optional callback when animation completes
        """
        if duration is None:
            duration = AnimationManager.DURATION_SLOW
        
        # Skip in performance mode
        if AnimationManager._performance_mode:
            if hasattr(widget, 'grid'):
                widget.grid()
            elif hasattr(widget, 'pack'):
                widget.pack()
            if callback:
                callback()
            return
        try:
            # Show widget (CustomTkinter limitation)
            if hasattr(widget, 'grid'):
                widget.grid()
            elif hasattr(widget, 'pack'):
                widget.pack()
            
            if callback:
                widget.after(duration, callback)
            
            logger.debug(f"Slide in animation from {direction} for {type(widget).__name__}")
            
        except Exception as e:
            logger.error(f"Error in slide_in animation: {e}")
    
    @staticmethod
    def smooth_color_transition(widget, from_color: str, to_color: str,
                               duration: int = None, easing: str = 'ease-in-out',
                               property_name: str = 'fg_color',
                               callback: Optional[Callable] = None):
        """
        Smooth color transition animation
        
        Args:
            widget: Widget to animate
            from_color: Starting color (hex)
            to_color: Ending color (hex)
            duration: Animation duration in milliseconds (default: DURATION_NORMAL)
            easing: Easing function name
            property_name: Widget property to animate ('fg_color', 'text_color', etc.)
            callback: Optional callback when animation completes
        """
        if duration is None:
            duration = AnimationManager.DURATION_NORMAL
        
        # Skip in performance mode - apply final color immediately
        if AnimationManager._performance_mode:
            if hasattr(widget, 'configure'):
                try:
                    widget.configure(**{property_name: to_color})
                except:
                    pass
            if callback:
                callback()
            return
        
        if not hasattr(widget, 'configure'):
            return
        
        if AnimationManager._is_animating(widget):
            logger.debug(f"Widget already animating, skipping color transition")
            return
        
        AnimationManager._set_animating(widget, True)
        
        steps = 20
        step_duration = duration // steps
        easing_func = AnimationManager.get_easing_function(easing)
        
        def animate_step(step: int):
            if step > steps:
                AnimationManager._set_animating(widget, False)
                if callback:
                    callback()
                return
            
            try:
                # Start performance monitoring
                if _performance_monitor:
                    _performance_monitor.start_frame()
                
                # Calculate progress with easing
                progress = step / steps
                eased = easing_func(progress)
                
                # Interpolate color
                color = AnimationManager._interpolate_color(from_color, to_color, eased)
                
                # Apply color
                widget.configure(**{property_name: color})
                
                # End performance monitoring
                if _performance_monitor:
                    _performance_monitor.end_frame()
                
                # Schedule next step
                widget.after(step_duration, lambda: animate_step(step + 1))
                
            except Exception as e:
                logger.error(f"Error in color transition step: {e}")
                AnimationManager._set_animating(widget, False)
        
        try:
            animate_step(0)
            logger.debug(f"Color transition started on {type(widget).__name__}")
        except Exception as e:
            logger.error(f"Error starting color transition: {e}")
            AnimationManager._set_animating(widget, False)
    
    @staticmethod
    def _interpolate_color(color1: str, color2: str, t: float) -> str:
        """
        Interpolate between two hex colors
        
        Args:
            color1: Starting color (hex or 'transparent')
            color2: Ending color (hex or 'transparent')
            t: Progress (0.0 to 1.0)
            
        Returns:
            Interpolated color (hex)
        """
        # Handle transparent colors
        if color1 == 'transparent' or color2 == 'transparent':
            # If transitioning from/to transparent, just return the target color
            if t < 0.5:
                return color1 if color1 != 'transparent' else color2
            else:
                return color2 if color2 != 'transparent' else color1
        
        # Remove # prefix
        c1 = color1.lstrip('#')
        c2 = color2.lstrip('#')
        
        # Validate hex colors
        if len(c1) != 6 or len(c2) != 6:
            logger.warning(f"Invalid color format: {color1} or {color2}")
            return color2  # Return target color
        
        try:
            # Convert to RGB
            r1, g1, b1 = int(c1[0:2], 16), int(c1[2:4], 16), int(c1[4:6], 16)
            r2, g2, b2 = int(c2[0:2], 16), int(c2[2:4], 16), int(c2[4:6], 16)
            
            # Interpolate
            r = int(r1 + (r2 - r1) * t)
            g = int(g1 + (g2 - g1) * t)
            b = int(b1 + (b2 - b1) * t)
            
            # Convert back to hex
            return f"#{r:02x}{g:02x}{b:02x}"
        except ValueError as e:
            logger.error(f"Error parsing colors: {e}")
            return color2  # Return target color as fallback
    
    @staticmethod
    def stop_all_animations():
        """Stop all active animations"""
        AnimationManager._active_animations.clear()
        logger.info("All animations stopped")
    
    @staticmethod
    def get_performance_stats() -> Dict[str, any]:
        """
        Get performance statistics
        
        Returns:
            Dictionary with performance metrics or None if monitoring unavailable
        """
        if _performance_monitor:
            return _performance_monitor.get_performance_report()
        return None
    
    @staticmethod
    def log_performance_report():
        """Log performance report"""
        if _performance_monitor:
            _performance_monitor.log_performance_report()
        else:
            logger.warning("Performance monitoring not available")
    
    @staticmethod
    def create_hover_effect(widget, normal_color: str, hover_color: str,
                          property_name: str = 'fg_color', duration: int = None):
        """
        Create hover effect with color transition
        
        Args:
            widget: Widget to add hover effect to
            normal_color: Normal state color
            hover_color: Hover state color
            property_name: Property to animate
            duration: Transition duration in milliseconds (default: DURATION_FAST)
        """
        if duration is None:
            duration = AnimationManager.DURATION_FAST
        try:
            def on_enter(event):
                AnimationManager.smooth_color_transition(
                    widget, normal_color, hover_color, duration, 
                    property_name=property_name
                )
            
            def on_leave(event):
                AnimationManager.smooth_color_transition(
                    widget, hover_color, normal_color, duration,
                    property_name=property_name
                )
            
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            
            logger.debug(f"Hover effect created for {type(widget).__name__}")
            
        except Exception as e:
            logger.error(f"Error creating hover effect: {e}")
