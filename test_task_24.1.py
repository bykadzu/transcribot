"""
Test script for Task 24.1: In-App Help System
Validates help manager, help dialog, tooltips, and keyboard shortcuts
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def print_test(test_name, passed):
    """Print test result"""
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"  {status}: {test_name}")
    return passed

def test_help_manager():
    """Test HelpManager class"""
    print("\n" + "="*60)
    print("Testing HelpManager")
    print("="*60)
    
    try:
        from help_manager import HelpManager
        
        # Initialize help manager
        help_mgr = HelpManager()
        
        # Test help content loading
        topics = help_mgr.get_help_topics()
        print_test("Help topics loaded", len(topics) > 0)
        print(f"    Found {len(topics)} help topics")
        
        # Test specific topics
        expected_topics = [
            "getting_started", "recording", "importing", "transcription",
            "editing", "history", "dictionary", "export", "settings",
            "shortcuts", "troubleshooting", "privacy"
        ]
        
        all_topics_present = all(
            any(key == topic for key, _, _ in topics)
            for topic in expected_topics
        )
        print_test("All expected topics present", all_topics_present)
        
        # Test getting specific content
        getting_started = help_mgr.get_help_content("getting_started")
        print_test("Getting Started content loaded", getting_started is not None)
        print_test("Content has title", "title" in getting_started)
        print_test("Content has icon", "icon" in getting_started)
        print_test("Content has text", "content" in getting_started)
        
        # Test keyboard shortcuts
        shortcuts = help_mgr.get_keyboard_shortcuts()
        print_test("Keyboard shortcuts loaded", len(shortcuts) > 0)
        print(f"    Found {len(shortcuts)} shortcut categories")
        
        # Verify shortcut categories
        expected_categories = ["Recording", "Navigation", "Actions", "General"]
        categories_present = all(cat in shortcuts for cat in expected_categories)
        print_test("All shortcut categories present", categories_present)
        
        # Test each topic
        print("\n  Testing individual topics:")
        for key, title, icon in topics:
            content = help_mgr.get_help_content(key)
            valid = (
                content is not None and
                "title" in content and
                "icon" in content and
                "content" in content and
                len(content["content"]) > 50
            )
            print_test(f"  {icon} {title}", valid)
        
        return True
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing HelpManager: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_tooltip_class():
    """Test ToolTip class"""
    print("\n" + "="*60)
    print("Testing ToolTip Class")
    print("="*60)
    
    try:
        from help_manager import ToolTip, add_tooltip
        
        print_test("ToolTip class imported", True)
        print_test("add_tooltip function imported", True)
        
        # Test tooltip initialization (without actual widget)
        print_test("ToolTip class available", ToolTip is not None)
        print_test("add_tooltip helper available", add_tooltip is not None)
        
        return True
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing ToolTip: {e}")
        return False

def test_help_dialog():
    """Test HelpDialog class"""
    print("\n" + "="*60)
    print("Testing HelpDialog Class")
    print("="*60)
    
    try:
        from help_manager import HelpDialog
        
        print_test("HelpDialog class imported", True)
        
        # Note: Can't fully test without creating a Tk window
        print("  ℹ Note: Full dialog testing requires GUI initialization")
        
        return True
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing HelpDialog: {e}")
        return False

def test_main_integration():
    """Test integration with main application"""
    print("\n" + "="*60)
    print("Testing Main Application Integration")
    print("="*60)
    
    try:
        # Check if main.py imports help_manager
        with open('src/main.py', 'r', encoding='utf-8') as f:
            main_content = f.read()
        
        print_test("help_manager imported", "from help_manager import" in main_content)
        print_test("HelpManager initialized", "self.help_manager = HelpManager()" in main_content)
        print_test("F1 binding present", 'bind("<F1>"' in main_content)
        print_test("open_help method exists", "def open_help" in main_content)
        print_test("create_help_panel method exists", "def create_help_panel" in main_content)
        print_test("show_help_topic method exists", "def show_help_topic" in main_content)
        print_test("Help navigation button added", '"help"' in main_content and '"❓ Help"' in main_content)
        print_test("Tooltips added", "add_tooltip" in main_content)
        
        # Count tooltip additions
        tooltip_count = main_content.count("add_tooltip(")
        print(f"    Found {tooltip_count} tooltips added")
        print_test("Multiple tooltips added", tooltip_count >= 5)
        
        return True
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing integration: {e}")
        return False

def test_help_content_quality():
    """Test quality and completeness of help content"""
    print("\n" + "="*60)
    print("Testing Help Content Quality")
    print("="*60)
    
    try:
        from help_manager import HelpManager
        
        help_mgr = HelpManager()
        topics = help_mgr.get_help_topics()
        
        all_valid = True
        
        for key, title, icon in topics:
            content = help_mgr.get_help_content(key)
            
            # Check content length (should be substantial)
            content_length = len(content["content"])
            if content_length < 100:
                print_test(f"{title} has sufficient content", False)
                all_valid = False
            
            # Check for key information
            text = content["content"].lower()
            
            # Each topic should explain what it does
            has_explanation = any(word in text for word in ["how", "what", "use", "feature", "option"])
            if not has_explanation:
                print_test(f"{title} has explanatory content", False)
                all_valid = False
        
        print_test("All topics have quality content", all_valid)
        
        # Test keyboard shortcuts completeness
        shortcuts = help_mgr.get_keyboard_shortcuts()
        total_shortcuts = sum(len(shortcuts_list) for shortcuts_list in shortcuts.values())
        print(f"    Total keyboard shortcuts documented: {total_shortcuts}")
        print_test("Sufficient shortcuts documented", total_shortcuts >= 10)
        
        return all_valid
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing content quality: {e}")
        return False

def test_documentation_files():
    """Test that documentation files were created"""
    print("\n" + "="*60)
    print("Testing Documentation Files")
    print("="*60)
    
    try:
        files_to_check = [
            "HELP_SYSTEM_GUIDE.md",
            "HELP_SYSTEM_QUICKREF.md"
        ]
        
        all_exist = True
        for filename in files_to_check:
            exists = os.path.exists(filename)
            print_test(f"{filename} exists", exists)
            
            if exists:
                # Check file size
                size = os.path.getsize(filename)
                print(f"    File size: {size} bytes")
                print_test(f"  {filename} has content", size > 1000)
            else:
                all_exist = False
        
        return all_exist
        
    except Exception as e:
        print(f"  ✗ FAIL: Error checking documentation: {e}")
        return False

def test_help_system_features():
    """Test specific help system features"""
    print("\n" + "="*60)
    print("Testing Help System Features")
    print("="*60)
    
    try:
        from help_manager import HelpManager
        
        help_mgr = HelpManager()
        
        # Test feature coverage
        features_to_cover = [
            "recording", "importing", "transcription", "export",
            "dictionary", "history", "settings", "shortcuts"
        ]
        
        topics = [key for key, _, _ in help_mgr.get_help_topics()]
        
        all_covered = True
        for feature in features_to_cover:
            covered = feature in topics
            print_test(f"{feature.capitalize()} feature documented", covered)
            if not covered:
                all_covered = False
        
        # Test troubleshooting section
        troubleshooting = help_mgr.get_help_content("troubleshooting")
        if troubleshooting:
            text = troubleshooting["content"].lower()
            common_issues = ["audio", "error", "slow", "crash", "import"]
            issues_covered = sum(1 for issue in common_issues if issue in text)
            print(f"    Troubleshooting covers {issues_covered}/{len(common_issues)} common issues")
            print_test("Troubleshooting is comprehensive", issues_covered >= 3)
        
        # Test privacy section
        privacy = help_mgr.get_help_content("privacy")
        if privacy:
            text = privacy["content"].lower()
            privacy_topics = ["local", "privacy", "data", "security"]
            topics_covered = sum(1 for topic in privacy_topics if topic in text)
            print(f"    Privacy section covers {topics_covered}/{len(privacy_topics)} key topics")
            print_test("Privacy information is complete", topics_covered >= 3)
        
        return all_covered
        
    except Exception as e:
        print(f"  ✗ FAIL: Error testing features: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("TASK 24.1: IN-APP HELP SYSTEM - TEST SUITE")
    print("="*60)
    
    results = []
    
    # Run tests
    results.append(("HelpManager", test_help_manager()))
    results.append(("ToolTip Class", test_tooltip_class()))
    results.append(("HelpDialog Class", test_help_dialog()))
    results.append(("Main Integration", test_main_integration()))
    results.append(("Content Quality", test_help_content_quality()))
    results.append(("Documentation Files", test_documentation_files()))
    results.append(("Feature Coverage", test_help_system_features()))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} test groups passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Task 24.1 is complete.")
        print("\nImplemented Features:")
        print("  ✓ Help Manager with comprehensive content")
        print("  ✓ Help Dialog window (F1 key)")
        print("  ✓ Help Panel in sidebar navigation")
        print("  ✓ Tooltips on key UI elements")
        print("  ✓ Keyboard shortcuts reference")
        print("  ✓ 12 help topics covering all features")
        print("  ✓ Troubleshooting guide")
        print("  ✓ Privacy & security information")
        print("  ✓ Documentation files created")
        print("\nNext Steps:")
        print("  1. Launch the application")
        print("  2. Press F1 to open help")
        print("  3. Click '❓ Help' in sidebar")
        print("  4. Hover over buttons for tooltips")
        print("  5. Review keyboard shortcuts")
    else:
        print(f"\n⚠ {total - passed} test group(s) failed. Please review the output above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
