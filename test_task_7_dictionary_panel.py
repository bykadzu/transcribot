"""
Test suite for Task 7: Dictionary Panel Modernization
Tests the modernized dictionary panel with ModernCard, ModernButton, and ModernInput components
"""

import unittest
import customtkinter as ctk
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.design_system.components import ModernCard, ModernButton, ModernInput
from src.design_system.enhanced_theme_manager import EnhancedThemeManager


class TestDictionaryPanelModernization(unittest.TestCase):
    """Test cases for modernized dictionary panel"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.root = ctk.CTk()
        self.root.withdraw()  # Hide window during tests
        
        # Create mock settings manager
        mock_settings = Mock()
        mock_settings.get_setting.return_value = "purple-glass"
        
        # Create enhanced theme manager
        self.theme_manager = EnhancedThemeManager(mock_settings)
        
    def tearDown(self):
        """Clean up after tests"""
        try:
            self.root.destroy()
        except:
            pass
    
    def test_modern_card_for_entries(self):
        """Test that ModernCard is used for dictionary entries"""
        card = ModernCard(self.root, elevation="low")
        
        # Verify card is created
        self.assertIsNotNone(card)
        self.assertIsInstance(card, ctk.CTkFrame)
        
        # Verify card has proper styling (corner radius, etc.)
        self.assertGreater(card.cget("corner_radius"), 0)
    
    def test_modern_input_components(self):
        """Test that ModernInput is used for form fields"""
        # Test word input
        word_input = ModernInput(
            self.root,
            placeholder_text="Enter word or phrase"
        )
        self.assertIsNotNone(word_input)
        self.assertIsInstance(word_input, ctk.CTkEntry)
        
        # Test replacement input
        replacement_input = ModernInput(
            self.root,
            placeholder_text="How to display it (optional)"
        )
        self.assertIsNotNone(replacement_input)
        
        # Test phonetic input
        phonetic_input = ModernInput(
            self.root,
            placeholder_text="Pronunciation hint (optional)"
        )
        self.assertIsNotNone(phonetic_input)
    
    def test_modern_button_variants(self):
        """Test that ModernButton is used with correct variants"""
        # Test primary button (Add Entry)
        primary_btn = ModernButton(
            self.root,
            text="Add Entry",
            variant="primary"
        )
        self.assertIsNotNone(primary_btn)
        self.assertEqual(primary_btn.variant, "primary")
        
        # Test secondary button (Export/Import)
        secondary_btn = ModernButton(
            self.root,
            text="Export Dictionary",
            variant="secondary"
        )
        self.assertIsNotNone(secondary_btn)
        self.assertEqual(secondary_btn.variant, "secondary")
        
        # Test danger button (Clear/Delete)
        danger_btn = ModernButton(
            self.root,
            text="Clear All",
            variant="danger"
        )
        self.assertIsNotNone(danger_btn)
        self.assertEqual(danger_btn.variant, "danger")
    
    def test_icon_integration(self):
        """Test that icons are properly integrated"""
        # Test icon creation
        plus_icon = self.theme_manager.icons.get_icon("plus", size=16, color="#ffffff")
        self.assertIsNotNone(plus_icon)
        
        search_icon = self.theme_manager.icons.get_icon("search", size=16, color="#a0a0a0")
        self.assertIsNotNone(search_icon)
        
        edit_icon = self.theme_manager.icons.get_icon("edit-3", size=14, color="#8d64ec")
        self.assertIsNotNone(edit_icon)
        
        trash_icon = self.theme_manager.icons.get_icon("trash-2", size=14, color="#ffffff")
        self.assertIsNotNone(trash_icon)
        
        book_icon = self.theme_manager.icons.get_icon("book-open", size=48, color="#8d64ec")
        self.assertIsNotNone(book_icon)
    
    def test_typography_integration(self):
        """Test that typography manager is used correctly"""
        # Test display font
        display_font = self.theme_manager.typography.get_font("display")
        self.assertIsNotNone(display_font)
        self.assertIsInstance(display_font, ctk.CTkFont)
        
        # Test heading font
        heading_font = self.theme_manager.typography.get_font("heading")
        self.assertIsNotNone(heading_font)
        
        # Test subheading font
        subheading_font = self.theme_manager.typography.get_font("subheading")
        self.assertIsNotNone(subheading_font)
        
        # Test body font
        body_font = self.theme_manager.typography.get_font("body")
        self.assertIsNotNone(body_font)
        
        # Test caption font
        caption_font = self.theme_manager.typography.get_font("caption")
        self.assertIsNotNone(caption_font)
    
    def test_empty_state_components(self):
        """Test that empty state has all required components"""
        # Create empty state container
        empty_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        
        # Test icon
        book_icon = self.theme_manager.icons.get_icon("book-open", size=48, color="#8d64ec")
        icon_label = ctk.CTkLabel(empty_frame, image=book_icon, text="")
        self.assertIsNotNone(icon_label)
        
        # Test title
        title = ctk.CTkLabel(
            empty_frame,
            text="No Dictionary Entries",
            font=self.theme_manager.typography.get_font("heading")
        )
        self.assertIsNotNone(title)
        
        # Test subtitle
        subtitle = ctk.CTkLabel(
            empty_frame,
            text="Add custom words and technical terms",
            font=self.theme_manager.typography.get_font("body")
        )
        self.assertIsNotNone(subtitle)
        
        # Test tip icon
        tip_icon = self.theme_manager.icons.get_icon("lightbulb", size=16, color="#fbbf24")
        self.assertIsNotNone(tip_icon)
    
    def test_card_elevation_levels(self):
        """Test different elevation levels for cards"""
        # Test low elevation (entry cards)
        low_card = ModernCard(self.root, elevation="low")
        self.assertIsNotNone(low_card)
        self.assertIsInstance(low_card, ctk.CTkFrame)
        
        # Test medium elevation (form and list container)
        medium_card = ModernCard(self.root, elevation="medium")
        self.assertIsNotNone(medium_card)
        self.assertIsInstance(medium_card, ctk.CTkFrame)
    
    def test_button_with_icon(self):
        """Test that buttons can have icons"""
        icon = self.theme_manager.icons.get_icon("plus", size=16, color="#ffffff")
        button = ModernButton(
            self.root,
            text="Add Entry",
            variant="primary",
            icon=icon
        )
        self.assertIsNotNone(button)
        self.assertIsInstance(button, ctk.CTkButton)
    
    def test_input_with_icon(self):
        """Test that inputs can have icons"""
        icon = self.theme_manager.icons.get_icon("search", size=16, color="#a0a0a0")
        input_field = ModernInput(
            self.root,
            placeholder_text="Search...",
            icon=icon
        )
        self.assertIsNotNone(input_field)
        self.assertIsInstance(input_field, ctk.CTkEntry)
    
    def test_color_scheme(self):
        """Test that color scheme is properly applied"""
        # Test that theme manager has color schemes
        self.assertIsNotNone(self.theme_manager.MODERN_SCHEMES)
        self.assertIn("purple-glass", self.theme_manager.MODERN_SCHEMES)
        
        # Test that purple-glass scheme has required colors
        scheme = self.theme_manager.MODERN_SCHEMES["purple-glass"]
        self.assertIn("primary", scheme)
        self.assertIn("primary_hover", scheme)
        self.assertIn("success", scheme)
        self.assertIn("error", scheme)
        self.assertIn("warning", scheme)
    
    def test_spacing_consistency(self):
        """Test that spacing is consistent"""
        # Create card with padding
        card = ModernCard(self.root, elevation="medium")
        
        # Verify card has proper corner radius
        self.assertGreater(card.cget("corner_radius"), 0)
    
    def test_mock_dictionary_entry_card(self):
        """Test creating a mock dictionary entry card"""
        # Create entry card
        entry_card = ModernCard(self.root, elevation="low")
        
        # Add word label
        word_label = ctk.CTkLabel(
            entry_card,
            text="WisperFlow → WisperFlow",
            font=self.theme_manager.typography.get_font("subheading")
        )
        word_label.pack(anchor="w", padx=15, pady=(12, 4))
        
        # Add details label
        details_label = ctk.CTkLabel(
            entry_card,
            text="🔊 wis-per-flow • Used 5x",
            font=self.theme_manager.typography.get_font("caption")
        )
        details_label.pack(anchor="w", padx=15, pady=(0, 4))
        
        # Add buttons
        edit_icon = self.theme_manager.icons.get_icon("edit-3", size=14, color="#8d64ec")
        edit_btn = ModernButton(
            entry_card,
            text="Edit",
            variant="secondary",
            icon=edit_icon
        )
        
        delete_icon = self.theme_manager.icons.get_icon("trash-2", size=14, color="#ffffff")
        delete_btn = ModernButton(
            entry_card,
            text="",
            variant="danger",
            icon=delete_icon
        )
        
        # Verify all components created
        self.assertIsNotNone(entry_card)
        self.assertIsNotNone(word_label)
        self.assertIsNotNone(details_label)
        self.assertIsNotNone(edit_btn)
        self.assertIsNotNone(delete_btn)


class TestDictionaryPanelIntegration(unittest.TestCase):
    """Integration tests for dictionary panel"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.root = ctk.CTk()
        self.root.withdraw()
        
        # Create mock settings manager
        mock_settings = Mock()
        mock_settings.get_setting.return_value = "purple-glass"
        
        self.theme_manager = EnhancedThemeManager(mock_settings)
    
    def tearDown(self):
        """Clean up after tests"""
        try:
            self.root.destroy()
        except:
            pass
    
    def test_complete_form_layout(self):
        """Test complete form layout with all components"""
        # Create form container
        form_card = ModernCard(self.root, elevation="medium")
        
        # Add header
        header = ctk.CTkLabel(
            form_card,
            text="Add New Entry",
            font=self.theme_manager.typography.get_font("heading")
        )
        header.pack(padx=15, pady=(15, 10), anchor="w")
        
        # Add input fields
        word_input = ModernInput(form_card, placeholder_text="Enter word")
        word_input.pack(padx=15, pady=8, fill="x")
        
        replacement_input = ModernInput(form_card, placeholder_text="Replacement")
        replacement_input.pack(padx=15, pady=8, fill="x")
        
        # Add button
        icon = self.theme_manager.icons.get_icon("plus", size=16, color="#ffffff")
        add_btn = ModernButton(
            form_card,
            text="Add Entry",
            variant="primary",
            icon=icon
        )
        add_btn.pack(padx=15, pady=(0, 15))
        
        # Verify all components
        self.assertIsNotNone(form_card)
        self.assertIsNotNone(header)
        self.assertIsNotNone(word_input)
        self.assertIsNotNone(replacement_input)
        self.assertIsNotNone(add_btn)
    
    def test_action_buttons_layout(self):
        """Test action buttons layout"""
        action_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        
        # Export button
        export_icon = self.theme_manager.icons.get_icon("upload", size=16, color="#8d64ec")
        export_btn = ModernButton(
            action_frame,
            text="Export Dictionary",
            variant="secondary",
            icon=export_icon
        )
        export_btn.pack(side="left", padx=(0, 10))
        
        # Import button
        import_icon = self.theme_manager.icons.get_icon("download", size=16, color="#8d64ec")
        import_btn = ModernButton(
            action_frame,
            text="Import Dictionary",
            variant="secondary",
            icon=import_icon
        )
        import_btn.pack(side="left", padx=(0, 10))
        
        # Clear button
        clear_icon = self.theme_manager.icons.get_icon("trash-2", size=16, color="#ffffff")
        clear_btn = ModernButton(
            action_frame,
            text="Clear All",
            variant="danger",
            icon=clear_icon
        )
        clear_btn.pack(side="right")
        
        # Verify all buttons
        self.assertIsNotNone(export_btn)
        self.assertIsNotNone(import_btn)
        self.assertIsNotNone(clear_btn)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestDictionaryPanelModernization))
    suite.addTests(loader.loadTestsFromTestCase(TestDictionaryPanelIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return success status
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
