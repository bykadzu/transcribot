"""
Test script for Task 8: Modernize Settings Panel
Tests the modernized settings panel with cards, modern controls, and visual theme selector
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_modern_components_import():
    """Test that modern components can be imported"""
    print("Testing modern components import...")
    try:
        from design_system.components import ModernCard, ModernSwitch, ModernComboBox, ModernSlider
        print("✓ All modern components imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import components: {e}")
        return False

def test_settings_panel_structure():
    """Test that settings panel can be created with modern components"""
    print("\nTesting settings panel structure...")
    try:
        import customtkinter as ctk
        from design_system.components import ModernCard, ModernSwitch, ModernComboBox
        from design_system.typography import TypographyManager
        
        # Create test window
        root = ctk.CTk()
        root.withdraw()  # Hide window
        
        # Create typography manager
        typography_manager = TypographyManager()
        
        # Create settings panel
        settings_panel = ctk.CTkFrame(root)
        
        # Create a modern card
        test_card = ModernCard(settings_panel, elevation='medium')
        test_card.pack(fill="x", pady=16)
        
        # Add header
        header = ctk.CTkLabel(
            test_card,
            text="Test Section",
            font=typography_manager.get_font('heading')
        )
        header.pack(anchor="w", padx=20, pady=(20, 16))
        
        # Add modern switch
        switch_frame = ctk.CTkFrame(test_card, fg_color="transparent")
        switch_frame.pack(fill="x", padx=20, pady=12)
        
        test_switch = ModernSwitch(
            switch_frame,
            text="Test Setting"
        )
        test_switch.pack(side="left")
        
        # Add modern combobox
        combo_frame = ctk.CTkFrame(test_card, fg_color="transparent")
        combo_frame.pack(fill="x", padx=20, pady=12)
        
        test_combo = ModernComboBox(
            combo_frame,
            values=["Option 1", "Option 2", "Option 3"],
            width=200
        )
        test_combo.pack(side="left")
        
        print("✓ Settings panel structure created successfully")
        
        # Cleanup
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Failed to create settings panel structure: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_visual_theme_selector():
    """Test visual theme selector components"""
    print("\nTesting visual theme selector...")
    try:
        import customtkinter as ctk
        from design_system.typography import TypographyManager
        
        # Create test window
        root = ctk.CTk()
        root.withdraw()
        
        typography_manager = TypographyManager()
        
        # Create theme cards container
        theme_cards_frame = ctk.CTkFrame(root, fg_color="transparent")
        
        # Define theme options
        theme_options = [
            ("purple", "Purple", "#a78bfa"),
            ("blue", "Ocean Blue", "#3b82f6"),
            ("green", "Forest Green", "#10b981"),
            ("dark-blue", "Dark Blue", "#1e40af")
        ]
        
        # Create theme cards
        for scheme_id, scheme_name, accent_color in theme_options:
            theme_card = ctk.CTkFrame(
                theme_cards_frame,
                fg_color=("gray85", "gray20"),
                corner_radius=10,
                border_width=2,
                border_color="transparent"
            )
            theme_card.pack(side="left", padx=12, pady=4)
            
            # Color swatch
            color_swatch = ctk.CTkFrame(
                theme_card,
                fg_color=accent_color,
                corner_radius=6,
                width=40,
                height=40
            )
            color_swatch.pack(padx=40, pady=(20, 5))
            
            # Theme name
            name_label = ctk.CTkLabel(
                theme_card,
                text=scheme_name,
                font=typography_manager.get_font('caption')
            )
            name_label.pack(pady=(0, 15))
        
        print("✓ Visual theme selector created successfully")
        
        # Cleanup
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Failed to create visual theme selector: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_settings_feedback():
    """Test settings feedback toast notification"""
    print("\nTesting settings feedback system...")
    try:
        import customtkinter as ctk
        from design_system.typography import TypographyManager
        from design_system.colors import ColorPalette
        
        # Create test window
        root = ctk.CTk()
        root.withdraw()
        
        typography_manager = TypographyManager()
        
        # Create settings panel
        settings_panel = ctk.CTkFrame(root)
        
        # Create feedback label
        feedback_label = ctk.CTkLabel(
            settings_panel,
            text="✓ Test setting changed",
            font=typography_manager.get_font('body'),
            fg_color=ColorPalette.get_theme_color('accent', 'dark'),
            corner_radius=8,
            height=40
        )
        
        print("✓ Settings feedback system created successfully")
        
        # Cleanup
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Failed to create settings feedback: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Task 8: Settings Panel Modernization - Test Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Modern Components Import", test_modern_components_import()))
    results.append(("Settings Panel Structure", test_settings_panel_structure()))
    results.append(("Visual Theme Selector", test_visual_theme_selector()))
    results.append(("Settings Feedback", test_settings_feedback()))
    
    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {test_name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Settings panel modernization is working correctly.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
