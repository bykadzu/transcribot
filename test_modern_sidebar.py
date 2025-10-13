"""
Test script for ModernSidebar component
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import customtkinter as ctk
from design_system.components import ModernSidebar
from design_system.icons import IconManager
from design_system.enhanced_theme_manager import EnhancedThemeManager
from settings_manager import SettingsManager


def test_modern_sidebar():
    """Test ModernSidebar component"""
    print("Testing ModernSidebar component...")
    
    # Create test window
    root = ctk.CTk()
    root.title("ModernSidebar Test")
    root.geometry("800x600")
    
    # Initialize managers
    settings_manager = SettingsManager()
    theme_manager = EnhancedThemeManager(settings_manager)
    icon_manager = theme_manager.get_icon_manager()
    
    # Create ModernSidebar
    sidebar = ModernSidebar(
        root,
        icon_manager=icon_manager,
        width=250
    )
    sidebar.pack(side="left", fill="both")
    
    # Add title
    title = ctk.CTkLabel(
        sidebar,
        text="WisperFlow Local",
        font=ctk.CTkFont(size=20, weight="bold")
    )
    title.grid(row=0, column=0, padx=20, pady=(20, 30))
    
    # Add navigation items
    nav_items = [
        ("record", "Record", "microphone", 1),
        ("history", "History", "history", 2),
        ("dictionary", "Dictionary", "dictionary", 3),
        ("edit", "Edit", "edit", 4),
        ("settings", "Settings", "settings", 5),
        ("help", "Help", "help", 6)
    ]
    
    def on_nav_click(key):
        print(f"Navigation clicked: {key}")
        sidebar.set_active(key)
    
    for key, label, icon, row in nav_items:
        sidebar.add_nav_item(
            key=key,
            label=label,
            icon=icon,
            command=lambda k=key: on_nav_click(k),
            row=row
        )
    
    # Set initial active item
    sidebar.set_active("record")
    
    # Add content area
    content = ctk.CTkFrame(root)
    content.pack(side="right", fill="both", expand=True, padx=20, pady=20)
    
    content_label = ctk.CTkLabel(
        content,
        text="ModernSidebar Test\n\nClick navigation items to test active state animations",
        font=ctk.CTkFont(size=16)
    )
    content_label.pack(expand=True)
    
    print("✓ ModernSidebar created successfully")
    print("✓ Navigation items added")
    print("✓ Active state set")
    print("\nTest window opened. Close window to complete test.")
    
    # Run the app
    root.mainloop()
    
    print("\n✓ All tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_modern_sidebar()
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
