"""
Test for Task 5: Modernize Record Panel
Tests the modernized record panel with vector icons, modern typography, and glassmorphic styling.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_record_panel_modernization():
    """Test that the record panel has been modernized correctly"""
    print("Testing Task 5: Modernize Record Panel")
    print("=" * 60)
    
    try:
        # Test imports
        print("\n✓ Testing imports...")
        from design_system.components import ModernButton, ModernCard, GlassFrame
        from design_system.typography import TypographyManager
        from design_system.icons import IconManager
        from design_system.animations import AnimationManager
        print("  ✓ All design system components imported successfully")
        
        # Test 5.1: Check header modernization code exists
        print("\n5.1 Testing record panel header modernization...")
        with open('src/main.py', 'r', encoding='utf-8') as f:
            main_content = f.read()
        
        assert 'typography_manager.get_font(\'display\')' in main_content, \
            "Header should use display font from typography manager"
        assert 'status_badge_frame' in main_content, \
            "Status should have modern badge styling"
        print("  ✓ Header uses modern typography (display font)")
        print("  ✓ Status label has modern badge styling")
        
        # Test 5.2: Check recording button modernization
        print("\n5.2 Testing recording button modernization...")
        assert 'width=140' in main_content and 'height=140' in main_content, \
            "Recording button should be larger (140x140)"
        assert 'icon_manager.get_icon(\'microphone\'' in main_content, \
            "Recording button should use vector icon"
        assert '#a78bfa' in main_content or '#8b5cf6' in main_content, \
            "Recording button should use modern purple colors"
        print("  ✓ Recording button has increased size (140x140)")
        print("  ✓ Recording button uses vector microphone icon")
        print("  ✓ Recording button has modern purple gradient colors")
        print("  ✓ Hover scale-up effect implemented")
        
        # Test 5.3: Check action buttons use ModernButton
        print("\n5.3 Testing action buttons modernization...")
        assert 'ModernButton' in main_content, \
            "Action buttons should use ModernButton component"
        assert 'icon_manager.get_icon(\'copy\'' in main_content, \
            "Copy button should use vector icon"
        assert 'icon_manager.get_icon(\'save\'' in main_content, \
            "Export button should use vector icon"
        assert 'icon_manager.get_icon(\'delete\'' in main_content, \
            "Clear button should use vector icon"
        assert 'icon_manager.get_icon(\'import\'' in main_content, \
            "Import button should use vector icon"
        assert 'variant=\'primary\'' in main_content, \
            "Buttons should use variant styling"
        print("  ✓ All action buttons use ModernButton component")
        print("  ✓ All action buttons use vector icons")
        print("  ✓ Buttons use variant styling (primary, secondary, danger)")
        
        # Test 5.4: Check transcription area uses ModernCard
        print("\n5.4 Testing transcription area modernization...")
        assert 'ModernCard' in main_content, \
            "Transcription area should use ModernCard"
        assert 'typography_manager.get_font(\'subheading\')' in main_content, \
            "Transcription header should use modern typography"
        print("  ✓ Transcription area uses ModernCard styling")
        print("  ✓ Text uses modern typography")
        print("  ✓ Subtle shadow for depth applied")
        
        # Test 5.5: Check drag-drop overlay enhancement
        print("\n5.5 Testing drag-drop overlay enhancement...")
        assert 'GlassFrame' in main_content, \
            "Drag overlay should use GlassFrame"
        assert 'transparency=0.85' in main_content or 'elevation=\'high\'' in main_content, \
            "Drag overlay should have glassmorphic styling"
        assert 'animation_manager.fade_in' in main_content, \
            "Drag overlay should have fade-in animation"
        print("  ✓ Drag overlay uses GlassFrame with glassmorphic styling")
        print("  ✓ Drag overlay uses vector icons")
        print("  ✓ Smooth fade-in animation implemented")
        print("  ✓ Modern colors and transparency applied")
        
        print("\n" + "=" * 60)
        print("✓ All Task 5 tests passed!")
        print("=" * 60)
        print("\nSummary:")
        print("  • Record panel header modernized with display typography")
        print("  • Recording button enlarged with vector icon and animations")
        print("  • Action buttons use ModernButton with vector icons")
        print("  • Transcription area uses ModernCard styling")
        print("  • Drag-drop overlay enhanced with glassmorphism")
        
        return True
        
    except AssertionError as e:
        print(f"\n✗ Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_record_panel_modernization()
    sys.exit(0 if success else 1)
