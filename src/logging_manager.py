"""
WisperFlow Local - Logging Manager
Provides comprehensive logging with file rotation and in-app viewer
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path


class LoggingManager:
    """Manages application logging with file rotation and viewer support"""
    
    def __init__(self, log_dir="logs", max_bytes=10*1024*1024, backup_count=5):
        """
        Initialize logging manager
        
        Args:
            log_dir: Directory to store log files
            max_bytes: Maximum size of each log file (default 10MB)
            backup_count: Number of backup files to keep (default 5)
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        self.max_bytes = max_bytes
        self.backup_count = backup_count
        
        # Create logger
        self.logger = logging.getLogger("WisperFlow")
        self.logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Create formatters
        self.detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        self.simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Setup file handler with rotation
        self.setup_file_handler()
        
        # Setup console handler for development
        self.setup_console_handler()
        
        # Log startup
        self.logger.info("=" * 80)
        self.logger.info("WisperFlow Local started")
        self.logger.info(f"Log directory: {self.log_dir.absolute()}")
        self.logger.info("=" * 80)
    
    def setup_file_handler(self):
        """Setup rotating file handler"""
        log_file = self.log_dir / "wisperflow.log"
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=self.max_bytes,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(self.detailed_formatter)
        
        self.logger.addHandler(file_handler)
        self.file_handler = file_handler
    
    def setup_console_handler(self):
        """Setup console handler for development"""
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(self.simple_formatter)
        
        self.logger.addHandler(console_handler)
        self.console_handler = console_handler
    
    def get_logger(self):
        """Get the application logger"""
        return self.logger
    
    def set_level(self, level):
        """
        Set logging level
        
        Args:
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        
        if isinstance(level, str):
            level = level_map.get(level.upper(), logging.INFO)
        
        self.logger.setLevel(level)
        self.file_handler.setLevel(level)
    
    def get_log_files(self):
        """Get list of all log files sorted by modification time"""
        log_files = list(self.log_dir.glob("wisperflow.log*"))
        log_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return log_files
    
    def read_log_file(self, filename=None, max_lines=1000):
        """
        Read log file contents
        
        Args:
            filename: Log file to read (default: current log)
            max_lines: Maximum number of lines to read (default: 1000)
        
        Returns:
            List of log lines
        """
        if filename is None:
            filename = self.log_dir / "wisperflow.log"
        else:
            filename = self.log_dir / filename
        
        if not filename.exists():
            return []
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # Return last max_lines
                return lines[-max_lines:] if len(lines) > max_lines else lines
        except Exception as e:
            return [f"Error reading log file: {str(e)}"]
    
    def clear_old_logs(self, days=30):
        """
        Clear log files older than specified days
        
        Args:
            days: Number of days to keep logs
        """
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        
        deleted_count = 0
        for log_file in self.get_log_files():
            if log_file.stat().st_mtime < cutoff_time:
                try:
                    log_file.unlink()
                    deleted_count += 1
                except Exception as e:
                    self.logger.error(f"Failed to delete old log file {log_file}: {e}")
        
        if deleted_count > 0:
            self.logger.info(f"Cleared {deleted_count} old log files")
    
    def get_log_stats(self):
        """Get statistics about log files"""
        log_files = self.get_log_files()
        
        total_size = sum(f.stat().st_size for f in log_files)
        
        return {
            'file_count': len(log_files),
            'total_size': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'current_log': log_files[0].name if log_files else None,
            'oldest_log': log_files[-1].name if log_files else None
        }
    
    def shutdown(self):
        """Shutdown logging system"""
        self.logger.info("=" * 80)
        self.logger.info("WisperFlow Local shutting down")
        self.logger.info("=" * 80)
        
        # Close handlers
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)


# Global logging manager instance
_logging_manager = None


def get_logging_manager():
    """Get or create global logging manager instance"""
    global _logging_manager
    if _logging_manager is None:
        _logging_manager = LoggingManager()
    return _logging_manager


def get_logger(name=None):
    """
    Get a logger instance
    
    Args:
        name: Logger name (default: WisperFlow)
    
    Returns:
        Logger instance
    """
    manager = get_logging_manager()
    if name:
        return logging.getLogger(f"WisperFlow.{name}")
    return manager.get_logger()
