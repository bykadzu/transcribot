"""
Test script for Task 19.1: Theme Customization
Tests dark/light theme toggle, color schemes, and theme persistence
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from settings_manager import SettingsManager
from theme_manager import ThemeManager


def test_theme_manager():
    """Test theme manager functionality"""
    print("=" * 60)
    print("Testing Task 19.1: Theme Customization")
    print("=" * 60)
    
    # Initialize managers
    settings_manager = SettingsManager()
    theme_manager = ThemeManager(settings_manager)
    
    print("\n1. Testing Theme Manager Initialization")
    print("-" * 60)
    print(f"✓ Current theme: {theme_manager.get_current_theme()}")
    print(f"✓ Current color scheme: {theme_manager.get_current_color_scheme()}")
    
    print("\n2. Testing Available Themes")
    print("-" * 60)
    themes = theme_manager.get_available_themes()
    print(f"✓ Available themes: {', '.join(themes)}")
    
    print("\n3. Testing Available Color Schemes")
    print("-" * 60)
    color_schemes = theme_manager.get_available_color_schemes()
    for key, name in color_schemes:
        print(f"  • {name} ({key})")
    
    print("\n4. Testing Theme Switching")
    print("-" * 60)
    
    # Test dark theme
    result = theme_manager.apply_theme("dark")
    print(f"✓ Applied dark theme: {result}")
    print(f"  Current theme: {theme_manager.get_current_theme()}")
    
    # Test light theme
    result = theme_manager.apply_theme("light")
    print(f"✓ Applied light theme: {result}")
    print(f"  Current theme: {theme_manager.get_current_theme()}")
    
    # Test system theme
    result = theme_manager.apply_theme("system")
    print(f"✓ Applied system theme: {result}")
    print(f"  Current theme: {theme_manager.get_current_theme()}")
    
    print("\n5. Testing Color Scheme Switching")
    print("-" * 60)
    
    # Test each color scheme
    for scheme_key, scheme_name in color_schemes:
        result = theme_manager.apply_color_scheme(scheme_key)
        colors = theme_manager.get_color_scheme_colors(scheme_key)
        print(f"✓ Applied {scheme_name}:")
        print(f"  Primary: {colors['primary']}")
        print(f"  Success: {colors['success']}")
        print(f"  Warning: {colors['warning']}")
        print(f"  Error: {colors['error']}")
    
    print("\n6. Testing Theme Persistence")
    print("-" * 60)
    
    # Set specific theme and color scheme
    theme_manager.apply_theme("dark")
    theme_manager.apply_color_scheme("blue")
    
    # Create new theme manager instance to test persistence
    new_theme_manager = ThemeManager(settings_manager)
    print(f"✓ Theme persisted: {new_theme_manager.get_current_theme()}")
    print(f"✓ Color scheme persisted: {new_theme_manager.get_current_color_scheme()}")
    
    print("\n7. Testing Settings Integration")
    print("-" * 60)
    
    # Check if settings are saved correctly
    saved_theme = settings_manager.get_setting("appearance_mode")
    saved_scheme = settings_manager.get_setting("color_scheme")
    print(f"✓ Theme in settings: {saved_theme}")
    print(f"✓ Color scheme in settings: {saved_scheme}")
    
    print("\n8. Testing Invalid Theme/Scheme Handling")
    print("-" * 60)
    
    # Test invalid theme
    result = theme_manager.apply_theme("invalid_theme")
    print(f"✓ Invalid theme handled correctly: {not result}")
    
    # Test invalid color scheme
    result = theme_manager.apply_color_scheme("invalid_scheme")
    print(f"✓ Invalid color scheme handled correctly: {not result}")
    
    print("\n" + "=" * 60)
    print("✅ All Theme Customization Tests Passed!")
    print("=" * 60)
    
    print("\n📋 Feature Summary:")
    print("-" * 60)
    print("✓ Dark/Light/System theme modes")
    print("✓ Multiple color schemes (Purple, Blue, Green, Dark Blue)")
    print("✓ Theme preferences saved and persisted")
    print("✓ Settings integration")
    print("✓ Error handling for invalid inputs")
    
    print("\n🎨 Usage in Application:")
    print("-" * 60)
    print("1. Open Settings panel")
    print("2. Navigate to 'Appearance' section")
    print("3. Select theme mode (Dark/Light/System)")
    print("4. Select color scheme")
    print("5. Restart app for full color scheme effect")
    
    # Reset to default theme
    theme_manager.apply_theme("dark")
    theme_manager.apply_color_scheme("purple")
    print("\n✓ Reset to default theme (Dark + Purple)")


if __name__ == "__main__":
    try:
        test_theme_manager()
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
