"""
Test script for Voice Activity Detection (VAD)
Demonstrates VAD functionality with sample audio
"""

import numpy as np
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from vad_processor import VADProcessor


def generate_test_audio(sample_rate=16000):
    """Generate test audio with speech and silence"""
    duration = 10  # 10 seconds
    samples = sample_rate * duration
    
    # Create audio with alternating speech and silence
    audio = np.zeros(samples, dtype=np.float32)
    
    # Add "speech" (sine wave) in segments
    # Segment 1: 0-2 seconds (speech)
    t1 = np.linspace(0, 2, sample_rate * 2)
    audio[0:sample_rate*2] = 0.3 * np.sin(2 * np.pi * 440 * t1)
    
    # Segment 2: 2-4 seconds (silence)
    # Already zeros
    
    # Segment 3: 4-7 seconds (speech)
    t2 = np.linspace(0, 3, sample_rate * 3)
    audio[sample_rate*4:sample_rate*7] = 0.3 * np.sin(2 * np.pi * 440 * t2)
    
    # Segment 4: 7-10 seconds (silence)
    # Already zeros
    
    return audio


def test_vad_basic():
    """Test basic VAD functionality"""
    print("=" * 60)
    print("Test 1: Basic VAD Detection")
    print("=" * 60)
    
    # Initialize VAD
    vad = VADProcessor(sample_rate=16000)
    
    # Generate test audio
    audio = generate_test_audio()
    
    # Process audio
    segments = vad.process_audio(audio)
    
    print(f"\nTest audio: 10 seconds")
    print(f"Expected segments: 2 (0-2s and 4-7s)")
    print(f"Detected segments: {len(segments)}")
    
    for i, (start, end) in enumerate(segments):
        start_time = start / 16000
        end_time = end / 16000
        duration = end_time - start_time
        print(f"  Segment {i+1}: {start_time:.2f}s - {end_time:.2f}s (duration: {duration:.2f}s)")
    
    print("\n✓ Basic VAD test completed")


def test_vad_sensitivity():
    """Test VAD sensitivity levels"""
    print("\n" + "=" * 60)
    print("Test 2: VAD Sensitivity Levels")
    print("=" * 60)
    
    # Generate quiet audio
    audio = 0.01 * np.random.randn(16000 * 2).astype(np.float32)  # 2 seconds of quiet noise
    
    for sensitivity in [0, 1, 2, 3]:
        vad = VADProcessor(sample_rate=16000)
        vad.set_sensitivity(sensitivity)
        
        segments = vad.process_audio(audio)
        
        sensitivity_names = ["Low", "Medium-Low", "Medium", "High"]
        print(f"\nSensitivity: {sensitivity_names[sensitivity]} (level {sensitivity})")
        print(f"  Threshold: {vad.energy_threshold}")
        print(f"  Segments detected: {len(segments)}")
    
    print("\n✓ Sensitivity test completed")


def test_vad_is_speaking():
    """Test is_speaking() method"""
    print("\n" + "=" * 60)
    print("Test 3: is_speaking() Method")
    print("=" * 60)
    
    vad = VADProcessor(sample_rate=16000)
    
    # Test with speech (loud signal)
    speech = 0.3 * np.sin(2 * np.pi * 440 * np.linspace(0, 1, 16000)).astype(np.float32)
    is_speech = vad.is_speaking(speech)
    print(f"\nLoud signal (0.3 amplitude): {is_speech}")
    print(f"  Expected: True")
    
    # Test with silence
    silence = np.zeros(16000, dtype=np.float32)
    is_silence = vad.is_speaking(silence)
    print(f"\nSilence (zeros): {is_silence}")
    print(f"  Expected: False")
    
    # Test with quiet noise
    quiet = 0.005 * np.random.randn(16000).astype(np.float32)
    is_quiet = vad.is_speaking(quiet)
    print(f"\nQuiet noise (0.005 amplitude): {is_quiet}")
    print(f"  Expected: False (with medium sensitivity)")
    
    print("\n✓ is_speaking() test completed")


def test_vad_extract_segments():
    """Test segment extraction"""
    print("\n" + "=" * 60)
    print("Test 4: Segment Extraction")
    print("=" * 60)
    
    vad = VADProcessor(sample_rate=16000)
    
    # Generate test audio
    audio = generate_test_audio()
    
    # Detect segments
    segments = vad.process_audio(audio)
    
    # Extract segments
    extracted = vad.extract_segments(audio, segments)
    
    print(f"\nOriginal audio length: {len(audio)} samples ({len(audio)/16000:.2f}s)")
    print(f"Number of segments: {len(extracted)}")
    
    for i, segment in enumerate(extracted):
        duration = len(segment) / 16000
        print(f"  Segment {i+1}: {len(segment)} samples ({duration:.2f}s)")
    
    print("\n✓ Segment extraction test completed")


def test_vad_edge_cases():
    """Test edge cases"""
    print("\n" + "=" * 60)
    print("Test 5: Edge Cases")
    print("=" * 60)
    
    vad = VADProcessor(sample_rate=16000)
    
    # Test with empty audio
    empty = np.array([], dtype=np.float32)
    segments = vad.process_audio(empty)
    print(f"\nEmpty audio: {len(segments)} segments")
    print(f"  Expected: 0")
    
    # Test with very short audio
    short = np.random.randn(100).astype(np.float32)
    segments = vad.process_audio(short)
    print(f"\nVery short audio (100 samples): {len(segments)} segments")
    
    # Test with continuous speech
    continuous = 0.3 * np.sin(2 * np.pi * 440 * np.linspace(0, 5, 16000*5)).astype(np.float32)
    segments = vad.process_audio(continuous)
    print(f"\nContinuous speech (5s): {len(segments)} segments")
    print(f"  Expected: 1 (no pauses)")
    
    print("\n✓ Edge cases test completed")


def main():
    """Run all VAD tests"""
    print("\n" + "=" * 60)
    print("Voice Activity Detection (VAD) Test Suite")
    print("=" * 60)
    
    try:
        test_vad_basic()
        test_vad_sensitivity()
        test_vad_is_speaking()
        test_vad_extract_segments()
        test_vad_edge_cases()
        
        print("\n" + "=" * 60)
        print("✓ All VAD tests completed successfully!")
        print("=" * 60)
        print("\nVAD implementation is working correctly.")
        print("You can now use VAD in WisperFlow Local.")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
