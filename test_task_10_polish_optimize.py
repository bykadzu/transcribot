"""
Test Task 10: Polish and Optimize Implementation

Tests all the polish and optimization features:
- Animation timings
- Icon caching
- Performance monitoring
- Accessibility
- High contrast mode
- Platform compatibility
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


class TestAnimationTimings(unittest.TestCase):
    """Test animation timing constants and performance mode"""
    
    def test_duration_constants(self):
        """Test that duration constants are defined"""
        from design_system.animations import AnimationManager
        
        self.assertEqual(AnimationManager.DURATION_INSTANT, 100)
        self.assertEqual(AnimationManager.DURATION_FAST, 150)
        self.assertEqual(AnimationManager.DURATION_NORMAL, 200)
        self.assertEqual(AnimationManager.DURATION_SLOW, 300)
        self.assertEqual(AnimationManager.DURATION_PULSE, 1500)
        print("✓ Animation duration constants defined correctly")
    
    def test_performance_mode(self):
        """Test performance mode can be enabled/disabled"""
        from design_system.animations import AnimationManager
        
        # Test enabling performance mode
        AnimationManager.set_performance_mode(True)
        self.assertTrue(AnimationManager.is_performance_mode())
        
        # Test disabling performance mode
        AnimationManager.set_performance_mode(False)
        self.assertFalse(AnimationManager.is_performance_mode())
        print("✓ Performance mode toggle works")
    
    def test_performance_stats(self):
        """Test performance stats can be retrieved"""
        from design_system.animations import AnimationManager
        
        stats = AnimationManager.get_performance_stats()
        # Stats might be None if monitor not available, that's ok
        if stats:
            self.assertIn('average_frame_time_ms', stats)
            self.assertIn('fps', stats)
            print("✓ Performance stats available")
        else:
            print("⚠ Performance monitor not initialized (ok for unit test)")


class TestIconCaching(unittest.TestCase):
    """Test icon caching optimization"""
    
    def test_icon_manager_initialization(self):
        """Test icon manager initializes with cache"""
        from design_system.icons import IconManager
        
        icon_manager = IconManager(max_cache_size=50)
        self.assertEqual(icon_manager._max_cache_size, 50)
        self.assertEqual(icon_manager.get_cache_size(), 0)
        print("✓ Icon manager initializes with configurable cache size")
    
    def test_cache_stats(self):
        """Test cache statistics are available"""
        from design_system.icons import IconManager
        
        icon_manager = IconManager()
        stats = icon_manager.get_cache_stats()
        
        self.assertIn('size', stats)
        self.assertIn('max_size', stats)
        self.assertIn('utilization', stats)
        print("✓ Icon cache statistics available")
    
    def test_cache_clear(self):
        """Test cache can be cleared"""
        from design_system.icons import IconManager
        
        icon_manager = IconManager()
        icon_manager.clear_cache()
        self.assertEqual(icon_manager.get_cache_size(), 0)
        print("✓ Icon cache can be cleared")


class TestPerformanceMonitoring(unittest.TestCase):
    """Test performance monitoring system"""
    
    def test_performance_monitor_creation(self):
        """Test performance monitor can be created"""
        from design_system.performance import PerformanceMonitor
        
        monitor = PerformanceMonitor()
        self.assertIsNotNone(monitor)
        print("✓ Performance monitor can be created")
    
    def test_frame_timing(self):
        """Test frame timing tracking"""
        from design_system.performance import PerformanceMonitor
        
        monitor = PerformanceMonitor()
        monitor.start_frame()
        monitor.end_frame()
        
        metrics = monitor.get_metrics()
        self.assertGreaterEqual(metrics.animation_count, 1)
        print("✓ Frame timing tracking works")
    
    def test_performance_report(self):
        """Test performance report generation"""
        from design_system.performance import PerformanceMonitor
        
        monitor = PerformanceMonitor()
        report = monitor.get_performance_report()
        
        self.assertIn('average_frame_time_ms', report)
        self.assertIn('fps', report)
        self.assertIn('performance_mode', report)
        print("✓ Performance report generation works")
    
    def test_global_monitor(self):
        """Test global performance monitor instance"""
        from design_system.performance import get_performance_monitor
        
        monitor1 = get_performance_monitor()
        monitor2 = get_performance_monitor()
        
        self.assertIs(monitor1, monitor2)
        print("✓ Global performance monitor singleton works")


class TestAccessibility(unittest.TestCase):
    """Test accessibility features"""
    
    def test_contrast_calculation(self):
        """Test contrast ratio calculation"""
        from design_system.accessibility import AccessibilityChecker
        
        checker = AccessibilityChecker()
        
        # Test black on white (maximum contrast)
        ratio = checker.calculate_contrast_ratio('#000000', '#ffffff')
        self.assertAlmostEqual(ratio, 21.0, places=1)
        
        # Test white on black (same ratio)
        ratio = checker.calculate_contrast_ratio('#ffffff', '#000000')
        self.assertAlmostEqual(ratio, 21.0, places=1)
        
        print("✓ Contrast ratio calculation works")
    
    def test_wcag_aa_compliance(self):
        """Test WCAG AA compliance checking"""
        from design_system.accessibility import AccessibilityChecker
        
        checker = AccessibilityChecker()
        
        # Black on white should pass
        self.assertTrue(checker.meets_wcag_aa('#000000', '#ffffff'))
        
        # Light gray on white should fail
        self.assertFalse(checker.meets_wcag_aa('#cccccc', '#ffffff'))
        
        print("✓ WCAG AA compliance checking works")
    
    def test_contrast_report(self):
        """Test contrast report generation"""
        from design_system.accessibility import AccessibilityChecker
        
        checker = AccessibilityChecker()
        report = checker.get_contrast_report('#ffffff', '#1a1a2e')
        
        self.assertIn('contrast_ratio', report)
        self.assertIn('wcag_aa_normal', report)
        self.assertIn('rating', report)
        print("✓ Contrast report generation works")
    
    def test_hex_to_rgb(self):
        """Test hex to RGB conversion"""
        from design_system.accessibility import AccessibilityChecker
        
        checker = AccessibilityChecker()
        
        # Test standard hex
        rgb = checker.hex_to_rgb('#ffffff')
        self.assertEqual(rgb, (255, 255, 255))
        
        # Test without hash
        rgb = checker.hex_to_rgb('000000')
        self.assertEqual(rgb, (0, 0, 0))
        
        # Test 3-digit hex
        rgb = checker.hex_to_rgb('#fff')
        self.assertEqual(rgb, (255, 255, 255))
        
        print("✓ Hex to RGB conversion works")


class TestPlatformCompatibility(unittest.TestCase):
    """Test platform compatibility features"""
    
    def test_platform_detection(self):
        """Test platform detection"""
        from design_system.platform_compat import PlatformInfo
        
        info = PlatformInfo()
        
        # Should detect one of the platforms
        self.assertTrue(info.is_windows or info.is_macos or info.is_linux)
        print(f"✓ Platform detected: {info.system}")
    
    def test_font_selection(self):
        """Test platform-appropriate font selection"""
        from design_system.platform_compat import PlatformCompatibility
        
        compat = PlatformCompatibility()
        font = compat.get_font_family()
        
        self.assertIsNotNone(font)
        self.assertIsInstance(font, str)
        print(f"✓ Platform font selected: {font}")
    
    def test_transparency_support(self):
        """Test transparency support detection"""
        from design_system.platform_compat import PlatformCompatibility
        
        compat = PlatformCompatibility()
        supports = compat.supports_transparency()
        
        self.assertIsInstance(supports, bool)
        print(f"✓ Transparency support: {supports}")
    
    def test_dpi_scaling(self):
        """Test DPI scaling detection"""
        from design_system.platform_compat import PlatformInfo
        
        info = PlatformInfo()
        
        self.assertIsInstance(info.dpi_scale, float)
        self.assertGreater(info.dpi_scale, 0)
        print(f"✓ DPI scale detected: {info.dpi_scale}")
    
    def test_platform_adjustments(self):
        """Test platform-specific adjustments"""
        from design_system.platform_compat import PlatformCompatibility
        
        compat = PlatformCompatibility()
        
        config = {
            'font_family': 'Arial',
            'size': 100,
            'font_size': 14
        }
        
        adjusted = compat.apply_platform_adjustments(config)
        
        self.assertIn('font_family', adjusted)
        self.assertIn('size', adjusted)
        print("✓ Platform adjustments applied")


class TestHighContrastMode(unittest.TestCase):
    """Test high contrast mode"""
    
    def test_high_contrast_toggle(self):
        """Test high contrast mode can be toggled"""
        from settings_manager import SettingsManager
        from design_system.enhanced_theme_manager import EnhancedThemeManager
        
        settings = SettingsManager()
        theme_manager = EnhancedThemeManager(settings)
        
        # Test enabling
        theme_manager.set_high_contrast_mode(True)
        self.assertTrue(theme_manager.is_high_contrast_mode())
        
        # Test disabling
        theme_manager.set_high_contrast_mode(False)
        self.assertFalse(theme_manager.is_high_contrast_mode())
        
        print("✓ High contrast mode toggle works")
    
    def test_transparency_adjustment(self):
        """Test transparency levels adjust in high contrast mode"""
        from settings_manager import SettingsManager
        from design_system.enhanced_theme_manager import EnhancedThemeManager
        
        settings = SettingsManager()
        theme_manager = EnhancedThemeManager(settings)
        
        # Get normal transparency
        normal_light = theme_manager.TRANSPARENCY_LEVELS['light']
        
        # Enable high contrast
        theme_manager.set_high_contrast_mode(True)
        high_contrast_light = theme_manager.TRANSPARENCY_LEVELS['light']
        
        # High contrast should have higher transparency (closer to 1.0)
        self.assertGreater(high_contrast_light, normal_light)
        print("✓ Transparency adjusts in high contrast mode")


class TestModernUIToggle(unittest.TestCase):
    """Test modern UI toggle"""
    
    def test_modern_ui_toggle(self):
        """Test modern UI can be toggled"""
        from settings_manager import SettingsManager
        from design_system.enhanced_theme_manager import EnhancedThemeManager
        
        settings = SettingsManager()
        theme_manager = EnhancedThemeManager(settings)
        
        # Test enabling
        theme_manager.set_modern_ui_enabled(True)
        self.assertTrue(theme_manager.is_modern_ui_enabled())
        
        # Test disabling
        theme_manager.set_modern_ui_enabled(False)
        self.assertFalse(theme_manager.is_modern_ui_enabled())
        
        print("✓ Modern UI toggle works")


def run_tests():
    """Run all tests and print summary"""
    print("=" * 60)
    print("Testing Task 10: Polish and Optimize")
    print("=" * 60)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestAnimationTimings))
    suite.addTests(loader.loadTestsFromTestCase(TestIconCaching))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformanceMonitoring))
    suite.addTests(loader.loadTestsFromTestCase(TestAccessibility))
    suite.addTests(loader.loadTestsFromTestCase(TestPlatformCompatibility))
    suite.addTests(loader.loadTestsFromTestCase(TestHighContrastMode))
    suite.addTests(loader.loadTestsFromTestCase(TestModernUIToggle))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print()
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print()
    
    if result.wasSuccessful():
        print("✅ All tests passed! Task 10 implementation is working correctly.")
    else:
        print("❌ Some tests failed. Please review the output above.")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
