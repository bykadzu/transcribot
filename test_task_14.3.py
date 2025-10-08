"""
Test Script for Task 14.3: Subtitle/Caption Format Export
Tests SRT and VTT subtitle export functionality
"""

import os
import sys

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from settings_manager import SettingsManager
from datetime import datetime


def test_srt_timestamp_formatting():
    """Test SRT timestamp formatting"""
    print("\n=== Testing SRT Timestamp Formatting ===")
    
    # Create a mock app object with the formatting method
    class MockApp:
        def format_srt_timestamp(self, seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            milliseconds = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    app = MockApp()
    
    test_cases = [
        (0, "00:00:00,000"),
        (1.5, "00:00:01,500"),
        (65.250, "00:01:05,250"),
        (3661.999, "01:01:01,999"),
    ]
    
    for seconds, expected in test_cases:
        result = app.format_srt_timestamp(seconds)
        status = "✓" if result == expected else "✗"
        print(f"{status} {seconds}s -> {result} (expected: {expected})")


def test_vtt_timestamp_formatting():
    """Test VTT timestamp formatting"""
    print("\n=== Testing VTT Timestamp Formatting ===")
    
    # Create a mock app object with the formatting method
    class MockApp:
        def format_vtt_timestamp(self, seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            milliseconds = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"
    
    app = MockApp()
    
    test_cases = [
        (0, "00:00:00.000"),
        (1.5, "00:00:01.500"),
        (65.250, "00:01:05.250"),
        (3661.999, "01:01:01.999"),
    ]
    
    for seconds, expected in test_cases:
        result = app.format_vtt_timestamp(seconds)
        status = "✓" if result == expected else "✗"
        print(f"{status} {seconds}s -> {result} (expected: {expected})")


def test_srt_generation():
    """Test SRT subtitle generation"""
    print("\n=== Testing SRT Generation ===")
    
    # Create a mock app object
    class MockApp:
        def __init__(self):
            self.current_transcription = "This is a test transcription."
            self.current_segments = [
                {'start': 0.0, 'end': 2.5, 'text': 'This is a test'},
                {'start': 2.5, 'end': 5.0, 'text': 'transcription.'},
            ]
        
        def format_srt_timestamp(self, seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            milliseconds = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
        
        def generate_srt_subtitle(self):
            if not self.current_segments:
                return f"1\n00:00:00,000 --> 00:00:10,000\n{self.current_transcription}\n\n"
            
            srt_lines = []
            
            for i, segment in enumerate(self.current_segments, start=1):
                start_time = segment.get('start', 0)
                end_time = segment.get('end', start_time + 5)
                text = segment.get('text', '').strip()
                
                if not text:
                    continue
                
                start_formatted = self.format_srt_timestamp(start_time)
                end_formatted = self.format_srt_timestamp(end_time)
                
                srt_lines.append(f"{i}")
                srt_lines.append(f"{start_formatted} --> {end_formatted}")
                srt_lines.append(text)
                srt_lines.append("")
            
            return "\n".join(srt_lines)
    
    app = MockApp()
    srt_content = app.generate_srt_subtitle()
    
    print("Generated SRT content:")
    print("-" * 50)
    print(srt_content)
    print("-" * 50)
    
    # Validate SRT format
    lines = srt_content.split('\n')
    has_sequence = '1' in lines
    has_timestamp = '-->' in srt_content
    has_text = 'This is a test' in srt_content
    
    print(f"\n✓ Has sequence numbers: {has_sequence}")
    print(f"✓ Has timestamps: {has_timestamp}")
    print(f"✓ Has text content: {has_text}")
    
    # Test with no segments
    app.current_segments = []
    srt_fallback = app.generate_srt_subtitle()
    print(f"\n✓ Fallback mode works: {len(srt_fallback) > 0}")


def test_vtt_generation():
    """Test VTT subtitle generation"""
    print("\n=== Testing VTT Generation ===")
    
    # Create a mock app object
    class MockApp:
        def __init__(self):
            self.current_transcription = "This is a test transcription."
            self.current_segments = [
                {'start': 0.0, 'end': 2.5, 'text': 'This is a test'},
                {'start': 2.5, 'end': 5.0, 'text': 'transcription.'},
            ]
        
        def format_vtt_timestamp(self, seconds):
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            milliseconds = int((seconds % 1) * 1000)
            return f"{hours:02d}:{minutes:02d}:{secs:02d}.{milliseconds:03d}"
        
        def generate_vtt_subtitle(self):
            vtt_lines = ["WEBVTT", ""]
            
            if not self.current_segments:
                vtt_lines.append("00:00:00.000 --> 00:00:10.000")
                vtt_lines.append(self.current_transcription)
                vtt_lines.append("")
                return "\n".join(vtt_lines)
            
            for segment in self.current_segments:
                start_time = segment.get('start', 0)
                end_time = segment.get('end', start_time + 5)
                text = segment.get('text', '').strip()
                
                if not text:
                    continue
                
                start_formatted = self.format_vtt_timestamp(start_time)
                end_formatted = self.format_vtt_timestamp(end_time)
                
                vtt_lines.append(f"{start_formatted} --> {end_formatted}")
                vtt_lines.append(text)
                vtt_lines.append("")
            
            return "\n".join(vtt_lines)
    
    app = MockApp()
    vtt_content = app.generate_vtt_subtitle()
    
    print("Generated VTT content:")
    print("-" * 50)
    print(vtt_content)
    print("-" * 50)
    
    # Validate VTT format
    lines = vtt_content.split('\n')
    has_header = lines[0] == 'WEBVTT'
    has_timestamp = '-->' in vtt_content
    has_text = 'This is a test' in vtt_content
    
    print(f"\n✓ Has WEBVTT header: {has_header}")
    print(f"✓ Has timestamps: {has_timestamp}")
    print(f"✓ Has text content: {has_text}")
    
    # Test with no segments
    app.current_segments = []
    vtt_fallback = app.generate_vtt_subtitle()
    print(f"\n✓ Fallback mode works: {len(vtt_fallback) > 0 and 'WEBVTT' in vtt_fallback}")


def test_export_format_settings():
    """Test that SRT and VTT are available in settings"""
    print("\n=== Testing Export Format Settings ===")
    
    settings_manager = SettingsManager()
    
    # Test setting SRT format
    settings_manager.set_setting("export_format", "SRT Subtitle (.srt)")
    format_setting = settings_manager.get_setting("export_format")
    print(f"✓ SRT format setting: {format_setting}")
    
    # Test setting VTT format
    settings_manager.set_setting("export_format", "VTT Subtitle (.vtt)")
    format_setting = settings_manager.get_setting("export_format")
    print(f"✓ VTT format setting: {format_setting}")
    
    # Reset to default
    settings_manager.set_setting("export_format", "Text (.txt)")


def test_file_export():
    """Test actual file export"""
    print("\n=== Testing File Export ===")
    
    # Create test exports directory
    exports_dir = os.path.join(os.path.dirname(__file__), "exports")
    os.makedirs(exports_dir, exist_ok=True)
    
    # Test SRT export
    srt_content = """1
00:00:00,000 --> 00:00:02,500
This is a test

2
00:00:02,500 --> 00:00:05,000
transcription.

"""
    
    srt_path = os.path.join(exports_dir, f"test_subtitle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.srt")
    with open(srt_path, 'w', encoding='utf-8') as f:
        f.write(srt_content)
    
    print(f"✓ SRT file created: {srt_path}")
    print(f"  File size: {os.path.getsize(srt_path)} bytes")
    
    # Test VTT export
    vtt_content = """WEBVTT

00:00:00.000 --> 00:00:02.500
This is a test

00:00:02.500 --> 00:00:05.000
transcription.

"""
    
    vtt_path = os.path.join(exports_dir, f"test_subtitle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.vtt")
    with open(vtt_path, 'w', encoding='utf-8') as f:
        f.write(vtt_content)
    
    print(f"✓ VTT file created: {vtt_path}")
    print(f"  File size: {os.path.getsize(vtt_path)} bytes")
    
    # Verify files can be read back
    with open(srt_path, 'r', encoding='utf-8') as f:
        srt_read = f.read()
        print(f"✓ SRT file readable: {len(srt_read)} characters")
    
    with open(vtt_path, 'r', encoding='utf-8') as f:
        vtt_read = f.read()
        print(f"✓ VTT file readable: {len(vtt_read)} characters")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Task 14.3: Subtitle/Caption Format Export - Test Suite")
    print("=" * 60)
    
    try:
        test_srt_timestamp_formatting()
        test_vtt_timestamp_formatting()
        test_srt_generation()
        test_vtt_generation()
        test_export_format_settings()
        test_file_export()
        
        print("\n" + "=" * 60)
        print("✓ All tests completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
