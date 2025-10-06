"""
Quick test to find working audio input devices
"""
import sounddevice as sd

print("Testing Audio Input Devices\n" + "="*80)

devices = sd.query_devices()
for i, device in enumerate(devices):
    if device['max_input_channels'] > 0:
        print(f"\nDevice {i}: {device['name']}")
        try:
            # Try to open a stream briefly
            test_stream = sd.InputStream(device=i, samplerate=16000, channels=1)
            test_stream.start()
            test_stream.stop()
            test_stream.close()
            print("  [OK] WORKS")
        except Exception as e:
            print(f"  [FAIL] {str(e)[:60]}")

print("\n" + "="*80)
print("\nRecommendation: Use a device marked '[OK] WORKS'")
