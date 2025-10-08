"""
WisperFlow Local - Log Viewer
In-app log viewer with filtering and search capabilities
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
from datetime import datetime


class LogViewerDialog(ctk.CTkToplevel):
    """Dialog window for viewing application logs"""
    
    def __init__(self, parent, logging_manager):
        super().__init__(parent)
        
        self.logging_manager = logging_manager
        self.current_filter = "ALL"
        self.auto_refresh = False
        self.refresh_thread = None
        
        # Configure window
        self.title("Log Viewer")
        self.geometry("1000x700")
        self.minsize(800, 600)
        
        # Make window modal
        self.transient(parent)
        self.grab_set()
        
        self.create_ui()
        self.load_logs()
        
        # Protocol for window close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_ui(self):
        """Create the log viewer UI"""
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Top toolbar
        self.create_toolbar()
        
        # Log display area
        self.create_log_display()
        
        # Bottom status bar
        self.create_status_bar()
    
    def create_toolbar(self):
        """Create toolbar with controls"""
        toolbar = ctk.CTkFrame(self)
        toolbar.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        
        # Refresh button
        self.refresh_btn = ctk.CTkButton(
            toolbar,
            text="🔄 Refresh",
            width=100,
            command=self.load_logs
        )
        self.refresh_btn.pack(side="left", padx=5)
        
        # Auto-refresh toggle
        self.auto_refresh_var = ctk.BooleanVar(value=False)
        self.auto_refresh_check = ctk.CTkCheckBox(
            toolbar,
            text="Auto-refresh",
            variable=self.auto_refresh_var,
            command=self.toggle_auto_refresh
        )
        self.auto_refresh_check.pack(side="left", padx=5)
        
        # Filter dropdown
        ctk.CTkLabel(toolbar, text="Filter:").pack(side="left", padx=(20, 5))
        self.filter_var = ctk.StringVar(value="ALL")
        self.filter_dropdown = ctk.CTkOptionMenu(
            toolbar,
            values=["ALL", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            variable=self.filter_var,
            command=self.apply_filter,
            width=120
        )
        self.filter_dropdown.pack(side="left", padx=5)
        
        # Search box
        ctk.CTkLabel(toolbar, text="Search:").pack(side="left", padx=(20, 5))
        self.search_var = ctk.StringVar()
        self.search_var.trace('w', lambda *args: self.apply_search())
        self.search_entry = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_var,
            placeholder_text="Search logs...",
            width=200
        )
        self.search_entry.pack(side="left", padx=5)
        
        # Clear search button
        self.clear_search_btn = ctk.CTkButton(
            toolbar,
            text="✕",
            width=30,
            command=self.clear_search
        )
        self.clear_search_btn.pack(side="left", padx=2)
        
        # Clear logs button
        self.clear_btn = ctk.CTkButton(
            toolbar,
            text="🗑️ Clear Old Logs",
            width=130,
            command=self.clear_old_logs,
            fg_color="darkred",
            hover_color="red"
        )
        self.clear_btn.pack(side="right", padx=5)
        
        # Export button
        self.export_btn = ctk.CTkButton(
            toolbar,
            text="💾 Export",
            width=100,
            command=self.export_logs
        )
        self.export_btn.pack(side="right", padx=5)
    
    def create_log_display(self):
        """Create log display text area"""
        display_frame = ctk.CTkFrame(self)
        display_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        display_frame.grid_columnconfigure(0, weight=1)
        display_frame.grid_rowconfigure(0, weight=1)
        
        # Text widget with scrollbar
        self.log_text = ctk.CTkTextbox(
            display_frame,
            wrap="none",
            font=("Consolas", 10)
        )
        self.log_text.grid(row=0, column=0, sticky="nsew")
        
        # Store original log lines for filtering
        self.original_logs = []
    
    def create_status_bar(self):
        """Create status bar"""
        status_frame = ctk.CTkFrame(self)
        status_frame.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="ew")
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready",
            anchor="w"
        )
        self.status_label.pack(side="left", padx=10, pady=5)
        
        self.stats_label = ctk.CTkLabel(
            status_frame,
            text="",
            anchor="e"
        )
        self.stats_label.pack(side="right", padx=10, pady=5)
    
    def load_logs(self):
        """Load and display logs"""
        try:
            # Read log file
            log_lines = self.logging_manager.read_log_file(max_lines=5000)
            self.original_logs = log_lines
            
            # Get log stats
            stats = self.logging_manager.get_log_stats()
            
            # Update display
            self.display_logs(log_lines)
            
            # Update status
            self.status_label.configure(
                text=f"Loaded {len(log_lines)} log entries"
            )
            
            self.stats_label.configure(
                text=f"Files: {stats['file_count']} | Size: {stats['total_size_mb']:.2f} MB"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load logs: {str(e)}")
    
    def display_logs(self, log_lines):
        """Display log lines in text widget"""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        
        for line in log_lines:
            # Color code by log level
            if " - ERROR - " in line or " - CRITICAL - " in line:
                self.log_text.insert("end", line, "error")
            elif " - WARNING - " in line:
                self.log_text.insert("end", line, "warning")
            elif " - DEBUG - " in line:
                self.log_text.insert("end", line, "debug")
            else:
                self.log_text.insert("end", line)
        
        # Configure tags for colors
        self.log_text.tag_config("error", foreground="red")
        self.log_text.tag_config("warning", foreground="orange")
        self.log_text.tag_config("debug", foreground="gray")
        
        # Scroll to bottom
        self.log_text.see("end")
        
        self.log_text.configure(state="disabled")
    
    def apply_filter(self, level):
        """Apply log level filter"""
        self.current_filter = level
        
        if level == "ALL":
            filtered_logs = self.original_logs
        else:
            filtered_logs = [
                line for line in self.original_logs
                if f" - {level} - " in line
            ]
        
        self.display_logs(filtered_logs)
        self.status_label.configure(
            text=f"Showing {len(filtered_logs)} of {len(self.original_logs)} entries (Filter: {level})"
        )
    
    def apply_search(self):
        """Apply search filter"""
        search_term = self.search_var.get().lower()
        
        if not search_term:
            # No search term, apply current filter
            self.apply_filter(self.current_filter)
            return
        
        # First apply level filter
        if self.current_filter == "ALL":
            filtered_logs = self.original_logs
        else:
            filtered_logs = [
                line for line in self.original_logs
                if f" - {self.current_filter} - " in line
            ]
        
        # Then apply search
        search_results = [
            line for line in filtered_logs
            if search_term in line.lower()
        ]
        
        self.display_logs(search_results)
        self.status_label.configure(
            text=f"Found {len(search_results)} matches for '{search_term}'"
        )
    
    def clear_search(self):
        """Clear search box"""
        self.search_var.set("")
        self.apply_filter(self.current_filter)
    
    def toggle_auto_refresh(self):
        """Toggle auto-refresh"""
        self.auto_refresh = self.auto_refresh_var.get()
        
        if self.auto_refresh:
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Start auto-refresh thread"""
        def refresh_loop():
            while self.auto_refresh:
                self.after(0, self.load_logs)
                threading.Event().wait(2)  # Refresh every 2 seconds
        
        self.refresh_thread = threading.Thread(target=refresh_loop, daemon=True)
        self.refresh_thread.start()
    
    def stop_auto_refresh(self):
        """Stop auto-refresh"""
        self.auto_refresh = False
    
    def clear_old_logs(self):
        """Clear old log files"""
        result = messagebox.askyesno(
            "Clear Old Logs",
            "Delete log files older than 30 days?\n\nThis cannot be undone.",
            parent=self
        )
        
        if result:
            try:
                self.logging_manager.clear_old_logs(days=30)
                self.load_logs()
                messagebox.showinfo(
                    "Success",
                    "Old log files cleared successfully.",
                    parent=self
                )
            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"Failed to clear old logs: {str(e)}",
                    parent=self
                )
    
    def export_logs(self):
        """Export current logs to file"""
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            parent=self,
            title="Export Logs",
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ],
            initialfile=f"wisperflow_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.writelines(self.original_logs)
                
                messagebox.showinfo(
                    "Success",
                    f"Logs exported to:\n{filename}",
                    parent=self
                )
            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"Failed to export logs: {str(e)}",
                    parent=self
                )
    
    def on_closing(self):
        """Handle window close"""
        self.stop_auto_refresh()
        self.destroy()
