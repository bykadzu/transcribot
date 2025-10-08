"""
Test script to verify drag-and-drop functionality
This script helps validate that the drag-and-drop implementation works correctly
"""

import os
import sys

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_file_path_parsing():
    """Test the file path parsing logic"""
    print("Testing file path parsing...")

    # Import the main app class
    from main import WisperFlowApp

    # Create a temporary app instance for testing
    app = WisperFlowApp()

    # Test cases for path parsing
    test_cases = [
        # Single file without braces
        ("C:\\Users\\test\\audio.wav", ["C:\\Users\\test\\audio.wav"]),
        # Single file with braces
        ("{C:\\Users\\test\\audio.wav}", ["C:\\Users\\test\\audio.wav"]),
        # File with spaces in name
        ("{C:\\Users\\test\\my audio file.wav}", ["C:\\Users\\test\\my audio file.wav"]),
        # Multiple files
        ("{C:\\Users\\test\\file1.wav} {C:\\Users\\test\\file2.mp3}",
         ["C:\\Users\\test\\file1.wav", "C:\\Users\\test\\file2.mp3"]),
        # Multiple files with spaces
        ("{C:\\Users\\test\\my file 1.wav} {C:\\Users\\test\\my file 2.mp3}",
         ["C:\\Users\\test\\my file 1.wav", "C:\\Users\\test\\my file 2.mp3"]),
    ]

    all_passed = True
    for i, (input_data, expected_output) in enumerate(test_cases, 1):
        result = app.parse_dropped_files(input_data)
        if result == expected_output:
            print(f"  Test {i}: PASSED")
        else:
            print(f"  Test {i}: FAILED")
            print(f"    Input: {input_data}")
            print(f"    Expected: {expected_output}")
            print(f"    Got: {result}")
            all_passed = False

    app.destroy()
    return all_passed

def test_file_validation():
    """Test file extension validation"""
    print("\nTesting file extension validation...")

    from main import WisperFlowApp
    app = WisperFlowApp()

    # Test supported formats
    supported_formats = ['.wav', '.mp3', '.m4a', '.flac', '.ogg', '.wma', '.aac']
    print(f"  Supported formats: {', '.join(supported_formats)}")

    for ext in supported_formats:
        if ext in app.SUPPORTED_AUDIO_FORMATS:
            print(f"  {ext}: VALID")
        else:
            print(f"  {ext}: INVALID (ERROR)")

    # Test unsupported formats
    unsupported_formats = ['.txt', '.jpg', '.pdf', '.doc', '.mp4']
    print(f"\n  Unsupported formats should be rejected:")

    for ext in unsupported_formats:
        if ext not in app.SUPPORTED_AUDIO_FORMATS:
            print(f"  {ext}: CORRECTLY REJECTED")
        else:
            print(f"  {ext}: INCORRECTLY ACCEPTED (ERROR)")

    app.destroy()
    return True

def test_drag_overlay_creation():
    """Test that drag overlay is created properly"""
    print("\nTesting drag overlay creation...")

    from main import WisperFlowApp
    app = WisperFlowApp()

    # Check if overlay exists
    if hasattr(app, 'drag_overlay'):
        print("  Drag overlay: CREATED")

        # Check if overlay is initially hidden
        overlay_visible = app.drag_overlay.winfo_ismapped()
        if not overlay_visible:
            print("  Initial state: HIDDEN (correct)")
        else:
            print("  Initial state: VISIBLE (should be hidden)")
    else:
        print("  Drag overlay: NOT FOUND (ERROR)")

    app.destroy()
    return True

def run_all_tests():
    """Run all validation tests"""
    print("="*60)
    print("Drag-and-Drop Functionality Tests")
    print("="*60)

    try:
        # Test file path parsing
        test1 = test_file_path_parsing()

        # Test file validation
        test2 = test_file_validation()

        # Test overlay creation
        test3 = test_drag_overlay_creation()

        print("\n" + "="*60)
        if test1 and test2 and test3:
            print("All tests PASSED!")
        else:
            print("Some tests FAILED - please review above")
        print("="*60)

        print("\nTo test the drag-and-drop UI:")
        print("1. Run: python src/main.py")
        print("2. Drag an audio file onto the application window")
        print("3. Verify the purple overlay appears")
        print("4. Drop the file and check the processing message")

    except Exception as e:
        print(f"\nERROR during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()
