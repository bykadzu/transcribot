"""
Test script for speaker diarization functionality
Tests Task 17.1 implementation
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from speaker_diarization import SpeakerDiarization
from transcription_engine import TranscriptionEngine
from settings_manager import SettingsManager


def test_speaker_diarization_module():
    """Test the SpeakerDiarization class"""
    print("=" * 60)
    print("TEST 1: Speaker Diarization Module")
    print("=" * 60)
    
    diarization = SpeakerDiarization()
    
    # Test 1: Check if model can be loaded
    print("\n1. Testing model loading...")
    # Note: This will fail without HuggingFace token
    # Set HUGGINGFACE_TOKEN environment variable to test
    success = diarization.load_model()
    
    if success:
        print("✓ Model loaded successfully")
    else:
        print("✗ Model loading failed (expected without HuggingFace token)")
        print("  To enable: Set HUGGINGFACE_TOKEN environment variable")
        print("  Get token at: https://huggingface.co/settings/tokens")
    
    # Test 2: Speaker name management
    print("\n2. Testing speaker name management...")
    diarization.set_speaker_name("SPEAKER_00", "John")
    diarization.set_speaker_name("SPEAKER_01", "Jane")
    
    names = diarization.get_speaker_names()
    assert names["SPEAKER_00"] == "John", "Speaker name not set correctly"
    assert names["SPEAKER_01"] == "Jane", "Speaker name not set correctly"
    print("✓ Speaker names set correctly")
    
    # Test 3: Clear speaker names
    print("\n3. Testing clear speaker names...")
    diarization.clear_speaker_names()
    names = diarization.get_speaker_names()
    assert len(names) == 0, "Speaker names not cleared"
    print("✓ Speaker names cleared")
    
    # Test 4: Get unique speakers
    print("\n4. Testing unique speaker extraction...")
    test_segments = [
        {'speaker': 'SPEAKER_00', 'start': 0.0, 'end': 2.0},
        {'speaker': 'SPEAKER_01', 'start': 2.0, 'end': 4.0},
        {'speaker': 'SPEAKER_00', 'start': 4.0, 'end': 6.0},
    ]
    
    unique = diarization.get_unique_speakers(test_segments)
    assert len(unique) == 2, "Unique speakers not extracted correctly"
    assert 'SPEAKER_00' in unique, "SPEAKER_00 not found"
    assert 'SPEAKER_01' in unique, "SPEAKER_01 not found"
    print(f"✓ Found {len(unique)} unique speakers: {unique}")
    
    # Test 5: Merge with transcription
    print("\n5. Testing merge with transcription...")
    trans_segments = [
        {'text': 'Hello there', 'start': 0.5, 'end': 1.5},
        {'text': 'Hi, how are you?', 'start': 2.5, 'end': 3.5},
        {'text': 'I am fine, thanks', 'start': 4.5, 'end': 5.5},
    ]
    
    merged = diarization.merge_with_transcription(trans_segments, test_segments)
    assert len(merged) == 3, "Merged segments count incorrect"
    assert merged[0]['speaker'] == 'SPEAKER_00', "First segment speaker incorrect"
    assert merged[1]['speaker'] == 'SPEAKER_01', "Second segment speaker incorrect"
    assert merged[2]['speaker'] == 'SPEAKER_00', "Third segment speaker incorrect"
    print("✓ Transcription merged with speaker labels")
    
    # Test 6: Format transcript with speakers
    print("\n6. Testing transcript formatting...")
    diarization.set_speaker_name("SPEAKER_00", "Alice")
    diarization.set_speaker_name("SPEAKER_01", "Bob")
    
    formatted = diarization.format_transcript_with_speakers(merged, include_timestamps=False)
    assert "Alice:" in formatted, "Alice not in formatted transcript"
    assert "Bob:" in formatted, "Bob not in formatted transcript"
    print("✓ Transcript formatted with speaker names")
    print("\nFormatted transcript:")
    print("-" * 40)
    print(formatted)
    print("-" * 40)
    
    # Test 7: Format with timestamps
    print("\n7. Testing transcript formatting with timestamps...")
    formatted_ts = diarization.format_transcript_with_speakers(merged, include_timestamps=True)
    assert "[00:00:" in formatted_ts, "Timestamps not included"
    print("✓ Transcript formatted with timestamps")
    print("\nFormatted transcript with timestamps:")
    print("-" * 40)
    print(formatted_ts)
    print("-" * 40)
    
    print("\n" + "=" * 60)
    print("Speaker Diarization Module Tests: PASSED")
    print("=" * 60)


def test_transcription_engine_integration():
    """Test integration with TranscriptionEngine"""
    print("\n" + "=" * 60)
    print("TEST 2: Transcription Engine Integration")
    print("=" * 60)
    
    settings = SettingsManager()
    engine = TranscriptionEngine(settings)
    
    # Test 1: Check speaker diarization is initialized
    print("\n1. Testing speaker diarization initialization...")
    assert engine.speaker_diarization is not None, "Speaker diarization not initialized"
    print("✓ Speaker diarization initialized in engine")
    
    # Test 2: Test speaker name methods
    print("\n2. Testing speaker name methods...")
    engine.set_speaker_name("SPEAKER_00", "Interviewer")
    engine.set_speaker_name("SPEAKER_01", "Candidate")
    
    names = engine.get_speaker_names()
    assert names["SPEAKER_00"] == "Interviewer", "Speaker name not set"
    assert names["SPEAKER_01"] == "Candidate", "Speaker name not set"
    print("✓ Speaker names managed through engine")
    
    # Test 3: Clear speaker names
    print("\n3. Testing clear speaker names...")
    engine.clear_speaker_names()
    names = engine.get_speaker_names()
    assert len(names) == 0, "Speaker names not cleared"
    print("✓ Speaker names cleared through engine")
    
    print("\n" + "=" * 60)
    print("Transcription Engine Integration Tests: PASSED")
    print("=" * 60)


def test_settings_integration():
    """Test settings integration"""
    print("\n" + "=" * 60)
    print("TEST 3: Settings Integration")
    print("=" * 60)
    
    settings = SettingsManager()
    
    # Test 1: Check default diarization settings
    print("\n1. Testing default diarization settings...")
    enable_diarization = settings.get_setting("enable_diarization", False)
    num_speakers = settings.get_setting("num_speakers", None)
    
    assert enable_diarization == False, "Default diarization should be disabled"
    assert num_speakers is None, "Default num_speakers should be None"
    print("✓ Default diarization settings correct")
    
    # Test 2: Update diarization settings
    print("\n2. Testing diarization settings update...")
    settings.set_setting("enable_diarization", True)
    settings.set_setting("num_speakers", 2)
    
    assert settings.get_setting("enable_diarization") == True, "Diarization not enabled"
    assert settings.get_setting("num_speakers") == 2, "Num speakers not set"
    print("✓ Diarization settings updated")
    
    # Test 3: Reset settings
    print("\n3. Testing settings reset...")
    settings.reset_settings()
    enable_diarization = settings.get_setting("enable_diarization", False)
    assert enable_diarization == False, "Settings not reset"
    print("✓ Settings reset correctly")
    
    print("\n" + "=" * 60)
    print("Settings Integration Tests: PASSED")
    print("=" * 60)


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("TASK 17.1: SPEAKER DIARIZATION TESTS")
    print("=" * 60)
    
    try:
        # Test 1: Speaker diarization module
        test_speaker_diarization_module()
        
        # Test 2: Transcription engine integration
        test_transcription_engine_integration()
        
        # Test 3: Settings integration
        test_settings_integration()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        print("\nTask 17.1 Implementation Summary:")
        print("- Speaker diarization module created")
        print("- Integration with transcription engine complete")
        print("- Settings management updated")
        print("- Speaker name customization supported")
        print("- Transcript formatting with speaker labels")
        print("\nNote: Full audio processing requires:")
        print("1. Install: pip install pyannote.audio")
        print("2. Set HUGGINGFACE_TOKEN environment variable")
        print("3. Accept pyannote model terms at HuggingFace")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
