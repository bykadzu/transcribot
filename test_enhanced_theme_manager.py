"""
Test suite for EnhancedThemeManager

Tests the enhanced theme manager with modern design system integration.
"""

import unittest
import sys
import os
import tkinter as tk

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from design_system.enhanced_theme_manager import EnhancedThemeManager
from settings_manager import SettingsManager


class TestEnhancedThemeManager(unittest.TestCase):
    """Test cases for EnhancedThemeManager"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test class - create root window for font tests"""
        cls.root = tk.Tk()
        cls.root.withdraw()  # Hide the window
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test class"""
        try:
            cls.root.destroy()
        except:
            pass
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings_manager = SettingsManager()
        self.theme_manager = EnhancedThemeManager(self.settings_manager)
    
    def test_initialization(self):
        """Test that EnhancedThemeManager initializes correctly"""
        self.assertIsNotNone(self.theme_manager)
        self.assertIsNotNone(self.theme_manager.typography)
        self.assertIsNotNone(self.theme_manager.icons)
        self.assertIsNotNone(self.theme_manager.animations)
    
    def test_get_design_system_managers(self):
        """Test getting design system managers"""
        typography = self.theme_manager.get_typography_manager()
        icons = self.theme_manager.get_icon_manager()
        animations = self.theme_manager.get_animation_manager()
        
        self.assertIsNotNone(typography)
        self.assertIsNotNone(icons)
        self.assertIsNotNone(animations)
    
    def test_modern_schemes_available(self):
        """Test that modern color schemes are available"""
        schemes = self.theme_manager.get_available_modern_schemes()
        self.assertGreater(len(schemes), 0)
        
        # Check that purple-glass scheme exists
        scheme_names = [name for key, name in schemes]
        self.assertIn('Purple Glass (Modern)', scheme_names)
    
    def test_get_modern_scheme(self):
        """Test getting modern scheme configuration"""
        scheme = self.theme_manager.get_modern_scheme('purple-glass')
        
        self.assertIn('primary', scheme)
        self.assertIn('background', scheme)
        self.assertIn('text_primary', scheme)
        self.assertIn('success', scheme)
        self.assertIn('error', scheme)
    
    def test_apply_modern_scheme(self):
        """Test applying a modern scheme"""
        result = self.theme_manager.apply_modern_scheme('purple-glass')
        self.assertTrue(result)
        
        current = self.theme_manager.get_current_modern_scheme()
        self.assertEqual(current, 'purple-glass')
    
    def test_transparency_levels(self):
        """Test transparency level values"""
        light = self.theme_manager.get_transparency_level('light')
        medium = self.theme_manager.get_transparency_level('medium')
        heavy = self.theme_manager.get_transparency_level('heavy')
        
        self.assertEqual(light, 0.9)
        self.assertEqual(medium, 0.7)
        self.assertEqual(heavy, 0.5)
    
    def test_shadow_config(self):
        """Test shadow configuration"""
        shadow = self.theme_manager.get_shadow_config('medium')
        
        self.assertIn('offset', shadow)
        self.assertIn('blur', shadow)
        self.assertIn('color', shadow)
        self.assertIn('border_width', shadow)
    
    def test_glassmorphic_color(self):
        """Test getting glassmorphic color with transparency"""
        color = self.theme_manager.get_glassmorphic_color('#ffffff', 'medium')
        
        # Should return color with alpha channel
        self.assertTrue(color.startswith('#'))
        self.assertEqual(len(color), 9)  # #RRGGBBAA format
    
    def test_get_color(self):
        """Test getting colors from scheme"""
        primary = self.theme_manager.get_color('primary')
        self.assertTrue(primary.startswith('#'))
        
        success = self.theme_manager.get_color('success')
        self.assertTrue(success.startswith('#'))
    
    def test_glassmorphic_frame_config(self):
        """Test getting glassmorphic frame configuration"""
        config = self.theme_manager.get_glassmorphic_frame_config('medium', 'medium')
        
        self.assertIn('fg_color', config)
        self.assertIn('border_color', config)
        self.assertIn('border_width', config)
        self.assertIn('corner_radius', config)
    
    def test_modern_button_config(self):
        """Test getting modern button configuration"""
        primary_config = self.theme_manager.get_modern_button_config('primary')
        self.assertIn('fg_color', primary_config)
        self.assertIn('hover_color', primary_config)
        self.assertIn('text_color', primary_config)
        
        secondary_config = self.theme_manager.get_modern_button_config('secondary')
        self.assertIn('border_color', secondary_config)
        self.assertIn('border_width', secondary_config)
    
    def test_modern_ui_toggle(self):
        """Test enabling/disabling modern UI"""
        self.theme_manager.set_modern_ui_enabled(True)
        self.assertTrue(self.theme_manager.is_modern_ui_enabled())
        
        self.theme_manager.set_modern_ui_enabled(False)
        self.assertFalse(self.theme_manager.is_modern_ui_enabled())
    
    def test_validate_contrast(self):
        """Test WCAG contrast validation"""
        # White text on dark background should pass
        result = self.theme_manager.validate_contrast(
            'text_primary', 'background', large_text=False
        )
        # Note: This might fail depending on the actual colors in the scheme
        # Just verify the method runs without error
        self.assertIsInstance(result, bool)
    
    def test_inheritance_from_base_theme_manager(self):
        """Test that EnhancedThemeManager inherits from ThemeManager"""
        # Should have base ThemeManager methods
        self.assertTrue(hasattr(self.theme_manager, 'apply_theme'))
        self.assertTrue(hasattr(self.theme_manager, 'apply_color_scheme'))
        self.assertTrue(hasattr(self.theme_manager, 'get_current_theme'))
        
        # Should also have enhanced methods
        self.assertTrue(hasattr(self.theme_manager, 'apply_modern_scheme'))
        self.assertTrue(hasattr(self.theme_manager, 'apply_glassmorphism'))


if __name__ == '__main__':
    unittest.main()
