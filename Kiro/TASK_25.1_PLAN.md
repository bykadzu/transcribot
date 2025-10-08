# Task 25.1: System Tray and Background Mode Implementation Plan

**Status:** 🔄 In Progress - Design Phase
**Priority:** 1 - Polish & Usability
**Created:** 2025-10-07

---

## Overview

Implement system tray functionality and global hotkey support to allow WisperFlow to run in the background and be accessible from anywhere on the system without keeping the main window visible.

## Business Value

- **Improved workflow integration**: Users can capture voice notes without switching windows
- **Reduced screen clutter**: App can run silently in background until needed
- **Quick access**: Global hotkey enables instant recording from any application
- **Better user experience**: More natural for continuous use throughout the day

## Requirements

See `requirements.md` for full acceptance criteria:
- **Requirement 13**: System Tray and Background Mode
- **Requirement 14**: Global Hotkey Support
- **Requirement 15**: Start Minimized Option

## Architecture

See `design.md` for detailed component specifications:
- **Component 6**: TrayManager - System tray icon and menu management
- **Component 7**: HotkeyManager - Global keyboard shortcut handling

### Key Design Decisions

1. **Threading Model**:
   - Main thread: UI and window management
   - Tray thread: System tray icon (pystray runs in separate thread)
   - Hotkey thread: Global keyboard listener
   - Transcription thread: Audio processing (existing)

2. **Library Choices**:
   - `pystray`: System tray icon (well-maintained, cross-platform)
   - `keyboard`: Global hotkey detection (simple API, Windows support)
   - `plyer`: Notifications (cross-platform alternative to win10toast)

3. **Icon States**:
   - Gray microphone: Idle
   - Red microphone: Recording
   - Orange microphone: Processing transcription

## Implementation Phases

### Phase 1: System Tray Foundation (2-3 hours)

**Files to create:**
- `src/tray_manager.py`

**Files to modify:**
- `src/main.py` - Initialize TrayManager
- `requirements.txt` - Add pystray, Pillow

**Tasks:**
1. Create TrayManager class structure
2. Implement tray icon creation with PIL
3. Add basic menu structure (Show/Hide, Exit)
4. Connect callbacks to main app
5. Test tray icon appears and menu works

**Acceptance Criteria:**
- ✅ System tray icon appears on startup
- ✅ Right-click shows menu
- ✅ "Show Window" / "Hide Window" toggle works
- ✅ "Exit" closes app completely
- ✅ Double-click icon toggles window visibility

### Phase 2: Global Hotkeys (2-3 hours)

**Files to create:**
- `src/hotkey_manager.py`

**Files to modify:**
- `src/main.py` - Initialize HotkeyManager
- `requirements.txt` - Add keyboard library

**Tasks:**
1. Create HotkeyManager class
2. Implement hotkey registration
3. Add default hotkey: Ctrl+Shift+R for recording
4. Handle recording toggle via global hotkey
5. Add error handling for permission issues

**Acceptance Criteria:**
- ✅ Ctrl+Shift+R starts recording from any window
- ✅ Pressing again stops recording
- ✅ App handles permission errors gracefully
- ✅ No conflicts with other application shortcuts
- ✅ Can be disabled in settings

### Phase 3: Notifications (1-2 hours)

**Files to modify:**
- `src/tray_manager.py` - Add notification methods
- `requirements.txt` - Add plyer

**Tasks:**
1. Implement notification display
2. Add recording start notification
3. Add recording stop notification
4. Add transcription complete notification with preview
5. Make notifications clickable to show window

**Acceptance Criteria:**
- ✅ Notification shows when recording starts
- ✅ Notification shows when recording stops
- ✅ Transcription complete shows text preview
- ✅ Clicking notification opens main window
- ✅ Notifications respect user settings

### Phase 4: Settings UI (1-2 hours)

**Files to modify:**
- `src/main.py` - Add Background Mode settings section
- `src/settings_manager.py` - Add new settings keys

**Tasks:**
1. Add "Background Mode" section to Settings panel
2. Add "Start minimized to tray" checkbox
3. Add "Minimize to tray" checkbox
4. Add "Show notifications" checkbox
5. Add global hotkey configuration field
6. Save and load new settings

**Acceptance Criteria:**
- ✅ New settings section appears in Settings panel
- ✅ All settings persist correctly
- ✅ Changing settings takes effect immediately
- ✅ Settings apply on next app start

### Phase 5: Window Management (1 hour)

**Files to modify:**
- `src/main.py` - Update window protocol handlers

**Tasks:**
1. Override minimize behavior to hide to tray
2. Implement start minimized functionality
3. Handle window restore from tray
4. Update window close button behavior

**Acceptance Criteria:**
- ✅ Minimize button hides to tray (if enabled)
- ✅ App can start minimized to tray
- ✅ Restoring from tray shows window in correct state
- ✅ Close button behavior respects settings

### Phase 6: Icon Assets (1 hour)

**Files to create:**
- `assets/icon_idle.png`
- `assets/icon_recording.png`
- `assets/icon_processing.png`

**Tasks:**
1. Create or source microphone icon designs
2. Generate 64x64px icons for all states
3. Implement dynamic icon switching
4. Test icon visibility on different backgrounds

**Acceptance Criteria:**
- ✅ Icons are clear and recognizable at small size
- ✅ Icon changes when recording starts
- ✅ Icon changes when processing
- ✅ Icons work on both dark and light taskbar themes

### Phase 7: Testing & Polish (2 hours)

**Tasks:**
1. Test all tray menu options
2. Test global hotkeys in various applications
3. Test with different Windows versions
4. Handle edge cases (multiple instances, crashes, etc.)
5. Add logging for troubleshooting
6. Update documentation

**Acceptance Criteria:**
- ✅ All features work reliably
- ✅ No memory leaks from background threads
- ✅ Proper cleanup on app exit
- ✅ Error messages are user-friendly
- ✅ Help documentation updated

## Dependencies to Add

```python
# requirements.txt additions
pystray>=0.19.4        # System tray icon support
keyboard>=0.13.5       # Global hotkey detection
plyer>=2.1.0          # Cross-platform notifications
```

**Note:** Pillow is already in requirements.txt

## Settings Schema Updates

Add to `data/settings.json`:

```json
{
  "start_minimized": false,
  "minimize_to_tray": true,
  "show_notifications": true,
  "global_hotkey": "ctrl+shift+r",
  "enable_global_hotkey": true
}
```

## Risks and Mitigation

### Risk 1: Administrator Permissions Required
**Issue:** Global hotkeys on Windows require elevated permissions
**Mitigation:**
- Make global hotkeys optional
- Show clear permission dialog on first use
- Allow app to function without global hotkeys
- Document in help system

### Risk 2: Hotkey Conflicts
**Issue:** User's chosen hotkey might conflict with other apps
**Mitigation:**
- Choose uncommon default (Ctrl+Shift+R)
- Allow custom hotkey configuration
- Validate hotkeys before registration
- Show warning if conflict detected

### Risk 3: Thread Safety Issues
**Issue:** Multiple threads accessing UI/state
**Mitigation:**
- Use thread-safe callbacks
- Queue operations to main thread
- Proper locking for shared state
- Thorough testing

### Risk 4: System Tray Icon Not Appearing
**Issue:** Some Windows configurations hide tray icons
**Mitigation:**
- Provide fallback UI indicator
- Document how to show hidden icons
- Add troubleshooting to help system

## Testing Checklist

### Functional Testing
- [ ] Tray icon appears on startup
- [ ] Menu items all function correctly
- [ ] Global hotkey triggers recording
- [ ] Notifications display correctly
- [ ] Window hide/show works reliably
- [ ] Start minimized works
- [ ] Settings persist across restarts
- [ ] Icon changes with app state

### Integration Testing
- [ ] Recording from tray menu works
- [ ] Recording from global hotkey works
- [ ] Notifications integrate with transcription
- [ ] Settings affect behavior immediately
- [ ] Multiple recording sources work together

### Edge Case Testing
- [ ] App handles permission denial gracefully
- [ ] No crashes with rapid hotkey presses
- [ ] Proper cleanup on forced termination
- [ ] Works with multiple monitors
- [ ] Works with different DPI settings
- [ ] No interference with other tray apps

### Performance Testing
- [ ] No memory leaks after extended use
- [ ] CPU usage acceptable when idle
- [ ] Thread cleanup on shutdown
- [ ] Responsive to user actions

## Documentation Updates

### Files to Update
- `README.md` - Add background mode feature description
- `HOW_TO_RUN.md` - Add note about administrator permissions
- Create `BACKGROUND_MODE_GUIDE.md` - Detailed feature documentation

### Documentation Content
1. How to enable/disable background mode
2. Setting up global hotkeys
3. Troubleshooting permission issues
4. Customizing notification behavior
5. Best practices for workflow integration

## Success Metrics

- [ ] All acceptance criteria met
- [ ] Zero critical bugs in testing
- [ ] Documentation complete
- [ ] User feedback positive
- [ ] No performance degradation

## Timeline Estimate

**Total Time:** 10-14 hours

- Phase 1: 2-3 hours
- Phase 2: 2-3 hours
- Phase 3: 1-2 hours
- Phase 4: 1-2 hours
- Phase 5: 1 hour
- Phase 6: 1 hour
- Phase 7: 2 hours

**Recommended Approach:** Implement incrementally over 2-3 work sessions

## Next Steps

1. ✅ Complete design and requirements documentation (DONE)
2. ⏭️ Set up development environment with new dependencies
3. ⏭️ Begin Phase 1 implementation (System Tray Foundation)
4. ⏭️ Test each phase before moving to next
5. ⏭️ Update documentation as features are completed

---

## Related Files

- **Design:** `Kiro/design.md` - See sections on TrayManager and HotkeyManager
- **Requirements:** `Kiro/requirements.md` - See Requirements 13-15
- **Tasks:** `Kiro/streamlined_tasks.md` - See Task 25.1
- **Current Status:** Design phase complete, ready for implementation

## Notes

- This feature significantly enhances usability without compromising privacy
- All processing remains local - no new network requirements
- Optional nature means users can disable if not needed
- Complements existing keyboard shortcuts (Ctrl+Space)
- Solves the "blank window" issue by making window visibility optional
