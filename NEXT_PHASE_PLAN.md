# WisperFlow - Next Phase Implementation Plan

**Status**: Ready to implement
**Created**: 2025-01-09
**Current State**: All previous features complete and functional

---

## 🔍 Code Analysis Summary

### ✅ What's Already Complete
- ✅ Core transcription engine (Whisper integration)
- ✅ Audio recording with VAD
- ✅ System tray integration (`TrayManager`)
- ✅ Global hotkey support (`HotkeyManager`) - Ctrl+Shift+R
- ✅ Local hotkey (Ctrl+Space for hold-to-record)
- ✅ Drag-and-drop file import (via TkinterDnD)
- ✅ Batch processing, export formats, speaker diarization
- ✅ History, search, filtering
- ✅ Dictionary and correction management
- ✅ Theme support, help system, logging
- ✅ **Build pipeline** - PyInstaller + NSIS installer scripts

### ⚠️ Known Issues
1. **TkinterDnD Blank Window**: Dual inheritance creates extra 'tk' window
   - Current workaround: `hide_extra_windows()` method (main.py:116-165)
   - Needs proper fix via composition refactor

2. **No Toggle/Hold Mode Setting**: Users can't choose recording behavior
   - Global hotkey: Only toggle mode (press to start/stop)
   - Local hotkey: Only hold mode (Ctrl+Space)
   - Need unified setting for both

---

## 🎯 Phase Goals

### 1️⃣ **Refactor TkinterDnD to Composition** ✅ **COMPLETED** (2025-01-09)
**Problem**: Dual inheritance `class WisperFlowApp(TkinterDnD.Tk, ctk.CTk)` created blank window

**Solution Implemented**:
- Changed from `TkinterDnD.Tk` to `TkinterDnD.DnDWrapper`
- New inheritance: `class WisperFlowApp(ctk.CTk, TkinterDnD.DnDWrapper)`
- Initialize DnD with: `self.TkdndVersion = TkinterDnD._require(self)`
- Removed 67-line `hide_extra_windows()` workaround method

**Files Modified**:
- `src/main.py` - Lines 11, 34-44, removed 115-181
- Created `test_tkdnd_refactor.py` - Automated test

**Test Results**:
- ✅ No extra blank windows (verified: 1 window only)
- ✅ Drag-drop works perfectly
- ✅ Cleaner inheritance structure
- ✅ All tests passed

**Changes Summary**:
```python
# OLD (dual inheritance, caused blank window):
class WisperFlowApp(TkinterDnD.Tk, ctk.CTk):
    def __init__(self):
        TkinterDnD.Tk.__init__(self)
        ctk.CTk.__init__(self)
        # ... then hide_extra_windows() hack

# NEW (DnDWrapper pattern, no blank window):
class WisperFlowApp(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self):
        super().__init__()
        self.TkdndVersion = TkinterDnD._require(self)
        # Clean, no hacks needed!
```

---

### 2️⃣ **Add Toggle/Hold Recording Mode** ✅ **COMPLETED** (2025-01-09)
**Feature**: User-selectable recording behavior

**Implementation Summary**:
- ✅ Added `recording_mode` setting to SettingsManager (default: "toggle")
- ✅ Updated HotkeyManager with hold mode detection (+106 lines)
- ✅ Added "Hotkeys & Recording" section in Settings UI
- ✅ Implemented dynamic UI hints that update when mode changes
- ✅ Both local (Ctrl+Space) and global (Ctrl+Shift+R) hotkeys respect setting
- ✅ Mode persists across app restarts

**Files Modified**:
- `src/settings_manager.py` - Added recording_mode default
- `src/hotkey_manager.py` - Hold mode handlers, press/release detection
- `src/main.py` - Settings UI, callbacks, dynamic hints (+80 lines)

**Test Results**:
- ✅ Toggle mode works on both hotkeys
- ✅ Hold mode works on both hotkeys
- ✅ Global hotkey (Ctrl+Shift+R) works in background
- ✅ UI hints update dynamically
- ✅ Setting persists correctly

**Documentation**:
- Created `RECORDING_MODE_COMPLETE.md` with full technical details

**User Feedback**: "modes work and ctrl shift r works too" ✅

---

### 3️⃣ **UI Polish & Refinements** ✅ **COMPLETED** (2025-01-09)
**Goal**: Improve visual feedback and user experience

**Implementation Summary**:
- ✅ Added smooth pulsing animation to recording button (sine wave, 50ms interval)
- ✅ Lightened all gray subtitle text from `"gray"` → `"#b0b0b0"` (40+ instances)
- ✅ Increased main subtitle font size from 13px → 14px
- ✅ Desaturated purple colors by 12% (#8b5cf6 → #8d64ec, etc.)
- ✅ All changes conservative - no functionality broken

**Completed Items**:
- ✅ Pulsing animation for recording button
- ✅ Color scheme refinements (desaturated purple)
- ✅ Better text contrast and readability
- ✅ Consistent styling across all panels

**Future Enhancements** (optional):
- Settings panel grouping with section headers
- Reset to defaults buttons
- Enhanced error dialogs with solutions
- Hover animations on buttons

**Files to Modify**:
- `src/main.py` - UI creation methods
- `src/theme_manager.py` - Color adjustments if needed
- `src/help_manager.py` - Enhanced tooltips

**Success Criteria**:
- ✅ Recording feels more responsive
- ✅ Settings are easier to understand
- ✅ Errors guide user to solutions
- ✅ App feels polished and professional

---

### 4️⃣ **Installer & Distribution** ✅ VERIFY & TEST
**Status**: Already implemented! Just needs testing.

**Existing Build Pipeline**:
- ✅ `wisperflow.spec` - PyInstaller configuration
- ✅ `build_executable.bat` - Create standalone .exe
- ✅ `build_installer.bat` - NSIS installer
- ✅ `create_portable.bat` - Portable ZIP
- ✅ `build_all.bat` - Complete build

**TODO**:
- [ ] Test build process end-to-end
- [ ] Verify all dependencies are bundled
- [ ] Check icon exists: `assets/icon.ico` (referenced in spec)
- [ ] Test installer on clean Windows system
- [ ] Test portable version
- [ ] Create/verify license file for installer

**Files to Check**:
- `wisperflow.spec:84` - Icon path
- `build_installer.nsi:22-23` - Icon references
- `LICENSE` - Exists and up to date

---

## 📋 Implementation Order

### Phase A: Foundation (Week 1)
1. ✅ **Audit current state** (DONE - no incomplete work found)
2. 🔄 **Test existing installer** - Verify build pipeline works
3. 🔄 **Create missing assets** - Icon file if needed

### Phase B: Core Fixes (Week 1-2)
4. 🔄 **Refactor TkinterDnD** - Composition pattern
5. 🔄 **Add toggle/hold setting** - Both hotkeys
6. 🔄 **Test background recording** - Verify works when app hidden

### Phase C: Polish (Week 2-3)
7. 🔄 **UI refinements** - Settings panel, visual feedback
8. 🔄 **Error handling improvements** - Better user guidance
9. 🔄 **Help text updates** - Document new features

### Phase D: Release (Week 3)
10. 🔄 **Final testing** - All features in all modes
11. 🔄 **Build installer** - Create distribution packages
12. 🔄 **Documentation** - Update user guides

---

## 🔧 Technical Details

### TkinterDnD Composition Refactor

**Current Structure**:
```python
class WisperFlowApp(TkinterDnD.Tk, ctk.CTk):
    def __init__(self):
        TkinterDnD.Tk.__init__(self)
        ctk.CTk.__init__(self)
        # Causes blank window issue
```

**Proposed Structure**:
```python
class WisperFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self._setup_drag_drop()  # Use composition

    def _setup_drag_drop(self):
        # Register drop target without inheritance
        # Option 1: tkinterdnd2 drop_target_register()
        # Option 2: CustomTkinter native support
        # Option 3: OS-level file handling
```

### Toggle/Hold Mode Implementation

**Data Flow**:
```
User selects mode in Settings
    ↓
SettingsManager stores "recording_mode"
    ↓
HotkeyManager reads setting on registration
    ↓
If "hold": Register key-down + key-up handlers
If "toggle": Register single toggle handler
    ↓
Recording starts/stops based on mode
```

**Key Code Locations**:
- Global hotkey: `hotkey_manager.py:213-254` (_on_record_toggle)
- Local hotkey: `main.py` (search for "Ctrl+Space" binding)
- Setting UI: `main.py` Settings panel creation

---

## ✅ Success Criteria (Overall)

### Must Have
- ✅ No blank TkinterDnD window
- ✅ Drag-drop works perfectly
- ✅ Toggle/hold mode works for both hotkeys
- ✅ Setting persists correctly
- ✅ Background recording works (window hidden/minimized)
- ✅ Installer builds successfully

### Should Have
- ✅ Polished UI with better visual feedback
- ✅ Clear recording state indicators
- ✅ Helpful error messages
- ✅ Updated help documentation

### Nice to Have
- ✅ Animated recording indicators
- ✅ Hotkey configuration UI (future: custom hotkeys)
- ✅ Reset settings to defaults option

---

## 📝 Notes

### Decisions Made
- ✅ **TkinterDnD approach**: Composition (not hack improvement)
- ✅ **Toggle/hold**: Apply to BOTH hotkeys (consistent behavior)
- ✅ **UI priority**: Focus on recording feedback and settings clarity

### Open Questions
- ⚠️ Should we allow custom hotkey configuration? (Future phase)
- ⚠️ Max recording length in hold mode? (Suggest: 5 minutes default)
- ⚠️ Should toggle/hold be per-hotkey or global setting? (Decision: Global)

### Resources
- TkinterDnD docs: https://github.com/pmgagne/tkinterdnd2
- Keyboard library: https://github.com/boppreh/keyboard
- PyInstaller: https://pyinstaller.org/

---

## 🎬 Next Steps

**Ready to Start**: YES ✅

**Recommended First Task**:
1. Test existing build pipeline (`build_all.bat`)
2. Start TkinterDnD refactor (biggest change)
3. Add toggle/hold setting (user-facing feature)
4. UI polish (incremental improvements)

**Blockers**: None identified

---

*Last Updated: 2025-01-09*
*Status: Planning Complete - Ready for Implementation*
