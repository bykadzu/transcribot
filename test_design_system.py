"""
Test suite for the design system foundation
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from design_system.typography import TypographyManager
from design_system.colors import ColorPalette, ColorUtils, DesignConstants
from design_system.icons import IconManager
from design_system.animations import AnimationManager


class TestTypographyManager(unittest.TestCase):
    """Test typography manager"""
    
    def setUp(self):
        self.typography = TypographyManager()
    
    def test_initialization(self):
        """Test typography manager initializes correctly"""
        self.assertIsNotNone(self.typography.default_font_family)
        self.assertIsNotNone(self.typography.mono_font_family)
    
    def test_get_font_tuple(self):
        """Test getting font tuple for canvas"""
        font_tuple = self.typography.get_font_tuple('heading')
        self.assertEqual(len(font_tuple), 3)
        self.assertIsInstance(font_tuple[1], int)  # size
    
    def test_font_hierarchy(self):
        """Test font hierarchy definitions"""
        self.assertIn('display', TypographyManager.FONT_HIERARCHY)
        self.assertIn('body', TypographyManager.FONT_HIERARCHY)
        self.assertIn('mono', TypographyManager.FONT_HIERARCHY)
    
    def test_weight_normalization(self):
        """Test font weight normalization"""
        self.assertEqual(self.typography._normalize_weight('400'), 'normal')
        self.assertEqual(self.typography._normalize_weight('700'), 'bold')


class TestColorPalette(unittest.TestCase):
    """Test color palette"""
    
    def test_get_primary(self):
        """Test getting primary colors"""
        color = ColorPalette.get_primary('500')
        self.assertTrue(color.startswith('#'))
        self.assertEqual(len(color), 7)
    
    def test_get_semantic(self):
        """Test getting semantic colors"""
        success = ColorPalette.get_semantic('success')
        self.assertTrue(success.startswith('#'))
        
        error = ColorPalette.get_semantic('error')
        self.assertTrue(error.startswith('#'))
    
    def test_get_theme_color(self):
        """Test getting theme colors"""
        dark_bg = ColorPalette.get_theme_color('background', 'dark')
        self.assertTrue(dark_bg.startswith('#'))
        
        light_bg = ColorPalette.get_theme_color('background', 'light')
        self.assertTrue(light_bg.startswith('#'))


class TestColorUtils(unittest.TestCase):
    """Test color utilities"""
    
    def test_hex_to_rgb(self):
        """Test hex to RGB conversion"""
        rgb = ColorUtils.hex_to_rgb('#ffffff')
        self.assertEqual(rgb, (255, 255, 255))
        
        rgb = ColorUtils.hex_to_rgb('#000000')
        self.assertEqual(rgb, (0, 0, 0))
    
    def test_rgb_to_hex(self):
        """Test RGB to hex conversion"""
        hex_color = ColorUtils.rgb_to_hex(255, 255, 255)
        self.assertEqual(hex_color, '#ffffff')
        
        hex_color = ColorUtils.rgb_to_hex(0, 0, 0)
        self.assertEqual(hex_color, '#000000')
    
    def test_blend_colors(self):
        """Test color blending"""
        blended = ColorUtils.blend_colors('#ffffff', '#000000', 0.5)
        self.assertTrue(blended.startswith('#'))
    
    def test_get_luminance(self):
        """Test luminance calculation"""
        white_lum = ColorUtils.get_luminance('#ffffff')
        black_lum = ColorUtils.get_luminance('#000000')
        
        self.assertGreater(white_lum, black_lum)
        self.assertGreaterEqual(white_lum, 0.0)
        self.assertLessEqual(white_lum, 1.0)
    
    def test_get_contrast_ratio(self):
        """Test contrast ratio calculation"""
        contrast = ColorUtils.get_contrast_ratio('#ffffff', '#000000')
        self.assertGreater(contrast, 20.0)  # Should be 21:1
        
        contrast = ColorUtils.get_contrast_ratio('#ffffff', '#ffffff')
        self.assertEqual(contrast, 1.0)  # Same color = 1:1
    
    def test_meets_wcag_aa(self):
        """Test WCAG AA compliance"""
        # White on black should pass
        self.assertTrue(ColorUtils.meets_wcag_aa('#ffffff', '#000000'))
        
        # Light gray on white should fail
        self.assertFalse(ColorUtils.meets_wcag_aa('#e0e0e0', '#ffffff'))
    
    def test_lighten_darken(self):
        """Test lighten and darken functions"""
        color = '#808080'
        
        lighter = ColorUtils.lighten(color, 0.2)
        self.assertTrue(lighter.startswith('#'))
        
        darker = ColorUtils.darken(color, 0.2)
        self.assertTrue(darker.startswith('#'))


class TestDesignConstants(unittest.TestCase):
    """Test design constants"""
    
    def test_get_spacing(self):
        """Test spacing values"""
        spacing = DesignConstants.get_spacing('md')
        self.assertIsInstance(spacing, int)
        self.assertGreater(spacing, 0)
    
    def test_get_radius(self):
        """Test border radius values"""
        radius = DesignConstants.get_radius('lg')
        self.assertIsInstance(radius, int)
        self.assertGreater(radius, 0)
    
    def test_get_shadow(self):
        """Test shadow configurations"""
        shadow = DesignConstants.get_shadow('md')
        self.assertIsInstance(shadow, dict)
        self.assertIn('offset', shadow)
        self.assertIn('blur', shadow)
        self.assertIn('color', shadow)


class TestIconManager(unittest.TestCase):
    """Test icon manager"""
    
    def setUp(self):
        self.icon_manager = IconManager()
    
    def test_initialization(self):
        """Test icon manager initializes correctly"""
        self.assertEqual(self.icon_manager.get_cache_size(), 0)
    
    def test_get_unicode_fallback(self):
        """Test Unicode fallback"""
        fallback = self.icon_manager.get_unicode_fallback('microphone')
        self.assertIsInstance(fallback, str)
        self.assertGreater(len(fallback), 0)
    
    def test_icon_map(self):
        """Test icon map contains expected icons"""
        self.assertIn('microphone', IconManager.ICON_MAP)
        self.assertIn('settings', IconManager.ICON_MAP)
        self.assertIn('save', IconManager.ICON_MAP)
    
    def test_clear_cache(self):
        """Test cache clearing"""
        self.icon_manager.clear_cache()
        self.assertEqual(self.icon_manager.get_cache_size(), 0)


class TestAnimationManager(unittest.TestCase):
    """Test animation manager"""
    
    def test_easing_functions(self):
        """Test easing functions"""
        # Test at boundaries
        self.assertEqual(AnimationManager.ease_linear(0.0), 0.0)
        self.assertEqual(AnimationManager.ease_linear(1.0), 1.0)
        
        # Test ease-in-out at midpoint
        mid = AnimationManager.ease_in_out_quad(0.5)
        self.assertGreater(mid, 0.0)
        self.assertLess(mid, 1.0)
    
    def test_get_easing_function(self):
        """Test getting easing function by name"""
        func = AnimationManager.get_easing_function('ease-in')
        self.assertIsNotNone(func)
        self.assertIsInstance(func(0.5), float)
        
        # Test default fallback
        func = AnimationManager.get_easing_function('invalid')
        self.assertIsNotNone(func)
    
    def test_interpolate_color(self):
        """Test color interpolation"""
        # Interpolate between black and white
        mid = AnimationManager._interpolate_color('#000000', '#ffffff', 0.5)
        self.assertTrue(mid.startswith('#'))
        
        # At 0, should be first color
        start = AnimationManager._interpolate_color('#ff0000', '#00ff00', 0.0)
        self.assertEqual(start.lower(), '#ff0000')
        
        # At 1, should be second color
        end = AnimationManager._interpolate_color('#ff0000', '#00ff00', 1.0)
        self.assertEqual(end.lower(), '#00ff00')


if __name__ == '__main__':
    unittest.main()
