"""
Test script for responsive design implementation
Tests window resizing, minimum size constraints, and button wrapping
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import customtkinter as ctk
from design_system.responsive import ResponsiveManager, ResponsiveButtonGroup, configure_responsive_grid
from design_system.components import ModernButton


class ResponsiveTestApp(ctk.CTk):
    """Test application for responsive design features"""
    
    def __init__(self):
        super().__init__()
        
        self.title("Responsive Design Test")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        
        # Initialize responsive manager
        self.responsive_manager = ResponsiveManager(self)
        
        # Configure grid
        self.grid_columnconfigure(0, weight=0, minsize=250)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_ui()
        
        # Display current size
        self.update_size_display()
        self.responsive_manager.on_resize(lambda w, h: self.update_size_display())
    
    def create_ui(self):
        """Create test UI"""
        # Sidebar
        sidebar = ctk.CTkFrame(self, width=250)
        sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(
            sidebar,
            text="Sidebar",
            font=("Arial", 20, "bold")
        ).pack(pady=20)
        
        ctk.CTkLabel(
            sidebar,
            text="Fixed width: 250px",
            font=("Arial", 12)
        ).pack(pady=10)
        
        # Main content
        main_content = ctk.CTkFrame(self)
        main_content.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        configure_responsive_grid(
            main_content,
            columns=[(0, 1)],
            rows=[(0, 1)]
        )
        
        # Test panel
        test_panel = ctk.CTkFrame(main_content)
        test_panel.grid(row=0, column=0, sticky="nsew")
        
        # Header
        header = ctk.CTkLabel(
            test_panel,
            text="Responsive Design Test",
            font=("Arial", 24, "bold")
        )
        header.pack(pady=20)
        
        # Size display
        self.size_label = ctk.CTkLabel(
            test_panel,
            text="",
            font=("Arial", 14)
        )
        self.size_label.pack(pady=10)
        
        self.breakpoint_label = ctk.CTkLabel(
            test_panel,
            text="",
            font=("Arial", 14)
        )
        self.breakpoint_label.pack(pady=10)
        
        # Test section 1: Button wrapping
        section1 = ctk.CTkFrame(test_panel)
        section1.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            section1,
            text="Test 1: Button Wrapping (wraps below 900px)",
            font=("Arial", 16, "bold")
        ).pack(pady=10)
        
        button_frame = ctk.CTkFrame(section1, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        # Create buttons
        btn1 = ModernButton(button_frame, text="Button 1", width=120, height=40)
        btn2 = ModernButton(button_frame, text="Button 2", width=120, height=40)
        btn3 = ModernButton(button_frame, text="Button 3", width=120, height=40)
        btn4 = ModernButton(button_frame, text="Button 4", width=120, height=40)
        
        # Create responsive button group
        button_group = ResponsiveButtonGroup(
            button_frame,
            self.responsive_manager,
            wrap_threshold=900
        )
        
        button_group.add_button(btn1, {'side': 'left', 'padx': 5})
        button_group.add_button(btn2, {'side': 'left', 'padx': 5})
        button_group.add_button(btn3, {'side': 'left', 'padx': 5})
        button_group.add_button(btn4, {'side': 'right', 'padx': 5})
        
        button_group.layout()
        
        # Test section 2: Text wrapping
        section2 = ctk.CTkFrame(test_panel)
        section2.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            section2,
            text="Test 2: Text Wrapping",
            font=("Arial", 16, "bold")
        ).pack(pady=10)
        
        long_text = (
            "This is a long text that should wrap appropriately when the window "
            "is resized. It should not overflow or get truncated. The text should "
            "remain readable at all window sizes, including the minimum size of 1000x700."
        )
        
        text_label = ctk.CTkLabel(
            section2,
            text=long_text,
            font=("Arial", 13),
            wraplength=800,
            justify="left"
        )
        text_label.pack(padx=20, pady=10, fill="x")
        
        # Update wraplength on resize
        def update_wraplength(width=None, height=None):
            if width:
                # Set wraplength to content width minus padding
                new_wraplength = max(300, width - 100)
                text_label.configure(wraplength=new_wraplength)
        
        self.responsive_manager.on_resize(update_wraplength)
        
        # Test section 3: Grid layout
        section3 = ctk.CTkFrame(test_panel)
        section3.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            section3,
            text="Test 3: Responsive Grid",
            font=("Arial", 16, "bold")
        ).pack(pady=10)
        
        grid_frame = ctk.CTkFrame(section3)
        grid_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        configure_responsive_grid(
            grid_frame,
            columns=[(0, 1), (1, 1)],
            rows=[(0, 1), (1, 1)]
        )
        
        # Add grid items
        for i in range(4):
            row = i // 2
            col = i % 2
            item = ctk.CTkFrame(grid_frame, fg_color=("gray80", "gray30"))
            item.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
            
            ctk.CTkLabel(
                item,
                text=f"Grid Item {i+1}",
                font=("Arial", 14)
            ).pack(expand=True)
        
        # Instructions
        instructions = ctk.CTkLabel(
            test_panel,
            text="Resize the window to test responsive behavior.\nMinimum size: 1000x700",
            font=("Arial", 12),
            text_color="gray"
        )
        instructions.pack(pady=20)
    
    def update_size_display(self):
        """Update the size display labels"""
        width = self.winfo_width()
        height = self.winfo_height()
        breakpoint = self.responsive_manager.get_current_breakpoint()
        
        self.size_label.configure(
            text=f"Window Size: {width}x{height}"
        )
        
        self.breakpoint_label.configure(
            text=f"Breakpoint: {breakpoint.upper()}"
        )
        
        # Check if at minimum size
        if width <= 1000 or height <= 700:
            self.size_label.configure(text_color="orange")
        else:
            self.size_label.configure(text_color="white")


def main():
    """Run the test application"""
    print("Starting Responsive Design Test...")
    print("=" * 50)
    print("Test Instructions:")
    print("1. Resize the window to different sizes")
    print("2. Try resizing below 1000x700 (minimum size)")
    print("3. Observe button wrapping at narrow widths")
    print("4. Check text wrapping behavior")
    print("5. Verify grid layout scales properly")
    print("=" * 50)
    
    app = ResponsiveTestApp()
    app.mainloop()


if __name__ == "__main__":
    main()
