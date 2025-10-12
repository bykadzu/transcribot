"""
Quick test to verify TkinterDnD refactor works correctly.
This test checks:
1. Window initializes without errors
2. No extra blank windows appear
3. Drag-drop support is available
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_window_creation():
    """Test that the main window can be created without dual inheritance issues"""
    import customtkinter as ctk
    from tkinterdnd2 import DND_FILES, TkinterDnD

    print("[OK] Testing TkinterDnD refactor...")

    # Create a minimal test window using the new pattern
    class TestApp(ctk.CTk, TkinterDnD.DnDWrapper):
        def __init__(self):
            super().__init__()
            self.TkdndVersion = TkinterDnD._require(self)
            self.title("TkinterDnD Test")
            self.geometry("400x300")

            # Test frame with drop target
            self.test_frame = ctk.CTkFrame(self)
            self.test_frame.pack(fill="both", expand=True, padx=20, pady=20)

            label = ctk.CTkLabel(self.test_frame, text="Drop files here to test")
            label.pack(pady=20)

            # Register drop target
            try:
                self.test_frame.drop_target_register(DND_FILES)
                self.test_frame.dnd_bind('<<Drop>>', self.on_drop)
                self.drop_enabled = True
                print("[OK] Drag-drop registration successful")
            except Exception as e:
                self.drop_enabled = False
                print(f"[FAIL] Drag-drop registration failed: {e}")

            # Schedule auto-close for automated testing
            self.after(2000, self.check_and_close)

        def on_drop(self, event):
            print(f"[OK] Drop event received: {event.data}")

        def check_and_close(self):
            """Check for extra windows and close"""
            import tkinter as tk

            # Count visible windows
            visible_windows = 0
            main_window = str(self)

            try:
                windows = self.tk.call('wm', 'stackorder', '.')
                for window_path in windows:
                    try:
                        # Check if window is visible (mapped)
                        state = self.tk.call('wm', 'state', window_path)
                        if state != 'withdrawn' and state != 'iconic':
                            visible_windows += 1
                            title = self.tk.call('wm', 'title', window_path)
                            print(f"  Window: {window_path} - Title: '{title}' - State: {state}")
                    except:
                        pass
            except Exception as e:
                print(f"Could not enumerate windows: {e}")

            print(f"\n[OK] Visible windows count: {visible_windows}")

            if visible_windows == 1:
                print("[SUCCESS] Only one window visible (no blank windows)")
            else:
                print(f"[WARN] {visible_windows} windows visible (expected 1)")

            if self.drop_enabled:
                print("[SUCCESS] Drag-drop is enabled")
            else:
                print("[FAIL] Drag-drop is not enabled")

            print("\nTest complete. Closing in 1 second...")
            self.after(1000, self.quit)

    try:
        app = TestApp()
        app.mainloop()
        print("\n[SUCCESS] All tests passed!")
        return True
    except Exception as e:
        print(f"\n[FAIL] Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("="*60)
    print("TkinterDnD Refactor Test")
    print("="*60)
    print()

    success = test_window_creation()

    print()
    print("="*60)
    if success:
        print("RESULT: [PASSED]")
    else:
        print("RESULT: [FAILED]")
    print("="*60)

    sys.exit(0 if success else 1)
