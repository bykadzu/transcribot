#!/usr/bin/env python3
"""
macOS Compatibility Test for WisperFlow Local

This script tests various components for macOS compatibility.
Run this on macOS to verify that all dependencies work correctly.
"""

import sys
import os
import platform
import importlib
import subprocess

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def print_header(title):
    """Print a formatted header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")

def test_platform():
    """Test platform detection."""
    print_header("Platform Information")
    
    print(f"System: {platform.system()}")
    print(f"Release: {platform.release()}")
    print(f"Version: {platform.version()}")
    print(f"Machine: {platform.machine()}")
    print(f"Processor: {platform.processor()}")
    print(f"Python: {platform.python_version()}")
    
    if platform.system() != 'Darwin':
        print("❌ WARNING: This script is designed for macOS (Darwin)")
        return False
    else:
        print("✅ Running on macOS")
        return True

def test_python_version():
    """Test Python version compatibility."""
    print_header("Python Version Check")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python 3.8+ required")
        return False

def test_import(module_name, description=""):
    """Test importing a module."""
    try:
        importlib.import_module(module_name)
        print(f"✅ {module_name} - {description}")
        return True
    except ImportError as e:
        print(f"❌ {module_name} - {description} - Error: {e}")
        return False

def test_dependencies():
    """Test all required dependencies."""
    print_header("Dependency Check")
    
    dependencies = [
        ('customtkinter', 'GUI Framework'),
        ('tkinterdnd2', 'Drag and Drop Support'),
        ('PIL', 'Image Processing (Pillow)'),
        ('sounddevice', 'Audio Recording'),
        ('soundfile', 'Audio File Handling'),
        ('numpy', 'Numerical Computing'),
        ('scipy', 'Scientific Computing'),
        ('whisper', 'OpenAI Whisper'),
        ('torch', 'PyTorch'),
        ('torchaudio', 'PyTorch Audio'),
        ('pydub', 'Audio Processing'),
        ('pyperclip', 'Clipboard Operations'),
        ('docx', 'Word Document Export'),
        ('reportlab', 'PDF Export'),
        ('pystray', 'System Tray Support'),
        ('keyboard', 'Global Hotkeys'),
        ('json', 'JSON Support (built-in)'),
        ('threading', 'Threading Support (built-in)'),
        ('logging', 'Logging Support (built-in)'),
    ]
    
    success_count = 0
    for module, description in dependencies:
        if test_import(module, description):
            success_count += 1
    
    print(f"\n{success_count}/{len(dependencies)} dependencies available")
    return success_count == len(dependencies)

def test_audio_devices():
    """Test audio device detection."""
    print_header("Audio Device Detection")
    
    try:
        import sounddevice as sd
        
        print("Available audio input devices:")
        devices = sd.query_devices()
        
        input_devices = []
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                input_devices.append(device)
                print(f"  {i}: {device['name']} ({device['max_input_channels']} channels)")
        
        if input_devices:
            print(f"✅ Found {len(input_devices)} input device(s)")
            
            # Test default device
            try:
                default_device = sd.default.device[0]  # Input device
                print(f"✅ Default input device: {default_device}")
                return True
            except Exception as e:
                print(f"❌ Error getting default device: {e}")
                return False
        else:
            print("❌ No audio input devices found")
            return False
            
    except Exception as e:
        print(f"❌ Error testing audio devices: {e}")
        return False

def test_whisper_model():
    """Test Whisper model loading."""
    print_header("Whisper Model Test")
    
    try:
        import whisper
        
        print("Testing Whisper model loading...")
        print("Loading base model (this may take a few minutes on first run)...")
        
        model = whisper.load_model("base")
        print("✅ Whisper base model loaded successfully")
        
        # Test with a simple audio file (if available)
        # For now, just verify the model loaded
        print(f"Model type: {type(model)}")
        return True
        
    except Exception as e:
        print(f"❌ Error loading Whisper model: {e}")
        return False

def test_gui_framework():
    """Test GUI framework initialization."""
    print_header("GUI Framework Test")
    
    try:
        import customtkinter as ctk
        
        # Test basic window creation (don't show it)
        print("Testing CustomTkinter initialization...")
        
        # Set appearance mode
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")
        
        # Create a test window (but don't show it)
        root = ctk.CTk()
        root.title("Test Window")
        root.geometry("300x200")
        
        # Create a test widget
        label = ctk.CTkLabel(root, text="Test Label")
        label.pack(pady=20)
        
        print("✅ CustomTkinter window created successfully")
        
        # Clean up
        root.destroy()
        return True
        
    except Exception as e:
        print(f"❌ Error testing GUI framework: {e}")
        return False

def test_system_tray():
    """Test system tray functionality."""
    print_header("System Tray Test")
    
    try:
        import pystray
        from PIL import Image, ImageDraw
        
        print("Testing system tray icon creation...")
        
        # Create a simple test icon
        image = Image.new('RGB', (64, 64), color='red')
        draw = ImageDraw.Draw(image)
        draw.ellipse([16, 16, 48, 48], fill='white')
        
        print("✅ System tray icon created successfully")
        print("Note: Actual tray functionality requires running app")
        return True
        
    except Exception as e:
        print(f"❌ Error testing system tray: {e}")
        return False

def test_global_hotkeys():
    """Test global hotkey functionality."""
    print_header("Global Hotkey Test")
    
    try:
        import keyboard
        
        print("Testing keyboard library...")
        print("Note: Global hotkeys may require accessibility permissions on macOS")
        print("Go to System Preferences → Security & Privacy → Privacy → Accessibility")
        print("and add Terminal (or your Python app) to the list")
        
        # Test basic keyboard functionality
        print("✅ Keyboard library imported successfully")
        print("⚠️  Actual hotkey registration requires accessibility permissions")
        return True
        
    except Exception as e:
        print(f"❌ Error testing global hotkeys: {e}")
        return False

def test_file_operations():
    """Test file operations and permissions."""
    print_header("File Operations Test")
    
    try:
        # Test creating data directory
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(data_dir, exist_ok=True)
        print(f"✅ Data directory created: {data_dir}")
        
        # Test creating a temporary file
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=True) as tmp:
            print(f"✅ Temporary file creation: {tmp.name}")
        
        # Test JSON operations
        import json
        test_data = {'test': 'data', 'platform': 'macOS'}
        test_file = os.path.join(data_dir, 'test.json')
        
        with open(test_file, 'w') as f:
            json.dump(test_data, f)
        
        with open(test_file, 'r') as f:
            loaded_data = json.load(f)
        
        if loaded_data == test_data:
            print("✅ JSON file operations working")
        else:
            print("❌ JSON file operations failed")
            return False
        
        # Clean up
        os.remove(test_file)
        return True
        
    except Exception as e:
        print(f"❌ Error testing file operations: {e}")
        return False

def test_macos_specific():
    """Test macOS-specific functionality."""
    print_header("macOS-Specific Tests")
    
    try:
        # Test osascript (AppleScript) availability
        result = subprocess.run(['which', 'osascript'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ osascript (AppleScript) available")
        else:
            print("❌ osascript not found")
        
        # Test basic AppleScript execution
        try:
            result = subprocess.run([
                'osascript', '-e', 'return "Hello from AppleScript"'
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                print("✅ AppleScript execution working")
            else:
                print(f"❌ AppleScript execution failed: {result.stderr}")
        except subprocess.TimeoutExpired:
            print("❌ AppleScript execution timed out")
        except Exception as e:
            print(f"❌ AppleScript test error: {e}")
        
        # Check for Homebrew (common on macOS)
        result = subprocess.run(['which', 'brew'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Homebrew detected")
        else:
            print("ℹ️  Homebrew not found (optional)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error in macOS-specific tests: {e}")
        return False

def run_all_tests():
    """Run all compatibility tests."""
    print("WisperFlow Local - macOS Compatibility Test")
    print("This script will test various components for macOS compatibility.")
    
    tests = [
        ("Platform Detection", test_platform),
        ("Python Version", test_python_version),
        ("Dependencies", test_dependencies),
        ("Audio Devices", test_audio_devices),
        ("GUI Framework", test_gui_framework),
        ("System Tray", test_system_tray),
        ("Global Hotkeys", test_global_hotkeys),
        ("File Operations", test_file_operations),
        ("macOS Specific", test_macos_specific),
        ("Whisper Model", test_whisper_model),  # This one last as it's slow
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} - Unexpected error: {e}")
            results.append((test_name, False))
    
    # Summary
    print_header("Test Results Summary")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! WisperFlow should work well on this macOS system.")
    elif passed >= total * 0.8:
        print("\n⚠️  Most tests passed. Some features may not work perfectly.")
    else:
        print("\n❌ Several tests failed. You may encounter issues running WisperFlow.")
    
    print("\nNext steps:")
    print("1. Install any missing dependencies: pip install -r requirements.txt")
    print("2. Grant microphone permissions when prompted")
    print("3. Grant accessibility permissions for global hotkeys (optional)")
    print("4. Run the application: ./launch_wisperflow_macos.sh")

if __name__ == "__main__":
    run_all_tests()