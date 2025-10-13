"""
Performance Monitor for WisperFlow Design System

Monitors animation frame times and provides performance metrics.
"""

import logging
import time
from typing import Dict, List, Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """Performance metrics data"""
    frame_times: List[float] = field(default_factory=list)
    animation_count: int = 0
    slow_frames: int = 0
    average_frame_time: float = 0.0
    max_frame_time: float = 0.0
    performance_mode_enabled: bool = False


class PerformanceMonitor:
    """Monitors UI performance and animation frame times"""
    
    # Performance thresholds (aggressive for better responsiveness)
    TARGET_FRAME_TIME = 16.67  # 60 FPS target (milliseconds)
    SLOW_FRAME_THRESHOLD = 33.0  # Consider frame slow if > 33ms (30 FPS)
    SLOW_FRAME_LIMIT = 5  # Enable performance mode after this many slow frames
    
    def __init__(self):
        """Initialize performance monitor"""
        self._metrics = PerformanceMetrics()
        self._frame_start_time: Optional[float] = None
        self._monitoring_enabled = True
        self._performance_callback: Optional[callable] = None
        logger.info("PerformanceMonitor initialized")
    
    def start_frame(self):
        """Mark the start of a frame/animation step"""
        if not self._monitoring_enabled:
            return
        
        self._frame_start_time = time.time() * 1000  # Convert to milliseconds
    
    def end_frame(self):
        """Mark the end of a frame/animation step and record metrics"""
        if not self._monitoring_enabled or self._frame_start_time is None:
            return
        
        # Calculate frame time
        frame_time = (time.time() * 1000) - self._frame_start_time
        
        # Record metrics
        self._metrics.frame_times.append(frame_time)
        self._metrics.animation_count += 1
        
        # Keep only last 100 frames
        if len(self._metrics.frame_times) > 100:
            self._metrics.frame_times.pop(0)
        
        # Check if frame was slow
        if frame_time > self.SLOW_FRAME_THRESHOLD:
            self._metrics.slow_frames += 1
            logger.warning(f"Slow frame detected: {frame_time:.2f}ms")
            
            # Enable performance mode if too many slow frames
            if self._metrics.slow_frames >= self.SLOW_FRAME_LIMIT:
                self._enable_performance_mode()
        
        # Update statistics
        self._update_statistics()
        
        # Reset frame start time
        self._frame_start_time = None
    
    def _update_statistics(self):
        """Update performance statistics"""
        if not self._metrics.frame_times:
            return
        
        self._metrics.average_frame_time = sum(self._metrics.frame_times) / len(self._metrics.frame_times)
        self._metrics.max_frame_time = max(self._metrics.frame_times)
    
    def _enable_performance_mode(self):
        """Enable performance mode to disable animations"""
        if self._metrics.performance_mode_enabled:
            return
        
        self._metrics.performance_mode_enabled = True
        logger.warning(
            f"Performance mode enabled after {self._metrics.slow_frames} slow frames. "
            f"Average frame time: {self._metrics.average_frame_time:.2f}ms"
        )
        
        # Call callback if registered
        if self._performance_callback:
            self._performance_callback(True)
    
    def disable_performance_mode(self):
        """Manually disable performance mode"""
        self._metrics.performance_mode_enabled = False
        self._metrics.slow_frames = 0
        logger.info("Performance mode manually disabled")
        
        if self._performance_callback:
            self._performance_callback(False)
    
    def is_performance_mode_enabled(self) -> bool:
        """Check if performance mode is enabled"""
        return self._metrics.performance_mode_enabled
    
    def get_metrics(self) -> PerformanceMetrics:
        """Get current performance metrics"""
        return self._metrics
    
    def get_fps(self) -> float:
        """
        Get current FPS based on average frame time
        
        Returns:
            Frames per second
        """
        if self._metrics.average_frame_time > 0:
            return 1000.0 / self._metrics.average_frame_time
        return 0.0
    
    def get_performance_report(self) -> Dict[str, any]:
        """
        Get detailed performance report
        
        Returns:
            Dictionary with performance metrics
        """
        return {
            'average_frame_time_ms': round(self._metrics.average_frame_time, 2),
            'max_frame_time_ms': round(self._metrics.max_frame_time, 2),
            'fps': round(self.get_fps(), 1),
            'total_animations': self._metrics.animation_count,
            'slow_frames': self._metrics.slow_frames,
            'performance_mode': self._metrics.performance_mode_enabled,
            'frame_budget_utilization': round(
                (self._metrics.average_frame_time / self.TARGET_FRAME_TIME) * 100, 1
            )
        }
    
    def log_performance_report(self):
        """Log performance report to logger"""
        report = self.get_performance_report()
        logger.info("Performance Report:")
        for key, value in report.items():
            logger.info(f"  {key}: {value}")
    
    def set_performance_callback(self, callback: callable):
        """
        Set callback to be called when performance mode changes
        
        Args:
            callback: Function to call with boolean parameter (enabled/disabled)
        """
        self._performance_callback = callback
    
    def enable_monitoring(self):
        """Enable performance monitoring"""
        self._monitoring_enabled = True
        logger.info("Performance monitoring enabled")
    
    def disable_monitoring(self):
        """Disable performance monitoring"""
        self._monitoring_enabled = False
        logger.info("Performance monitoring disabled")
    
    def reset_metrics(self):
        """Reset all performance metrics"""
        self._metrics = PerformanceMetrics()
        logger.info("Performance metrics reset")


# Global performance monitor instance
_performance_monitor: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """
    Get global performance monitor instance
    
    Returns:
        PerformanceMonitor instance
    """
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor
