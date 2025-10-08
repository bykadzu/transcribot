# WisperFlow Local - Testing Checklist

Use this checklist to verify the standalone executable works correctly before distribution.

## Pre-Distribution Testing

### Environment Setup
- [ ] Test on clean Windows 10 installation (VM or clean PC)
- [ ] Test on Windows 11
- [ ] Test with no Python installed
- [ ] Test with no development tools installed
- [ ] Test with antivirus enabled

### Installation Testing

#### Installer Version
- [ ] Installer runs without errors
- [ ] Installation completes successfully
- [ ] Start Menu shortcuts created
- [ ] Desktop shortcut created
- [ ] Application appears in Add/Remove Programs
- [ ] Uninstaller works correctly
- [ ] Uninstaller removes all files and shortcuts

#### Portable Version
- [ ] ZIP extracts without errors
- [ ] Application runs from extracted folder
- [ ] Application runs from USB drive
- [ ] No administrator rights required

### Application Launch
- [ ] Application starts without errors
- [ ] No console window appears (GUI only)
- [ ] Main window displays correctly
- [ ] All UI elements visible
- [ ] No missing icons or images
- [ ] Theme loads correctly

### Core Functionality

#### Audio Recording
- [ ] Microphone detected
- [ ] Recording starts successfully
- [ ] Audio levels display correctly
- [ ] Recording stops cleanly
- [ ] Recorded audio saved correctly
- [ ] Multiple recordings work

#### File Import
- [ ] Import dialog opens
- [ ] Can select audio files
- [ ] MP3 files import correctly
- [ ] WAV files import correctly
- [ ] M4A files import correctly
- [ ] Drag-and-drop works
- [ ] Multiple file import works

#### Transcription
- [ ] Whisper model downloads on first run
- [ ] Transcription starts successfully
- [ ] Progress indicator works
- [ ] Transcription completes
- [ ] Results display correctly
- [ ] Different models work (tiny, base, small, medium, large)
- [ ] Different languages work
- [ ] Cancel transcription works

#### History Management
- [ ] Transcriptions save to history
- [ ] History list displays
- [ ] Can load previous transcriptions
- [ ] Search functionality works
- [ ] Filter functionality works
- [ ] Can delete history items
- [ ] History persists after restart

#### Dictionary Features
- [ ] Can add custom words
- [ ] Can edit dictionary entries
- [ ] Can delete dictionary entries
- [ ] Dictionary applies to transcription
- [ ] Dictionary persists after restart

#### Export Functionality
- [ ] Export to TXT works
- [ ] Export to MD works
- [ ] Export to JSON works
- [ ] Export to DOCX works
- [ ] Export to PDF works
- [ ] Export to SRT works
- [ ] Export to VTT works
- [ ] Exported files open correctly

### Settings & Preferences
- [ ] Settings dialog opens
- [ ] Can change Whisper model
- [ ] Can change language
- [ ] Can change audio device
- [ ] Settings save correctly
- [ ] Settings persist after restart

### Theme Customization
- [ ] Can switch to dark mode
- [ ] Can switch to light mode
- [ ] Can switch to system theme
- [ ] Can change color scheme
- [ ] Theme changes apply immediately
- [ ] Theme persists after restart

### Help System
- [ ] F1 opens help dialog
- [ ] Help topics display correctly
- [ ] Tooltips appear on hover
- [ ] Keyboard shortcuts work

### Logging System
- [ ] Logs directory created
- [ ] Log files generated
- [ ] Log viewer opens
- [ ] Logs display correctly

### Performance Testing
- [ ] Application starts quickly (<10 seconds)
- [ ] Memory usage reasonable (<500MB idle)
- [ ] No memory leaks during extended use
- [ ] Application remains responsive

### Error Handling
- [ ] Invalid audio file shows error message
- [ ] Missing microphone shows error message
- [ ] Disk full shows error message
- [ ] Application doesn't crash on errors

## Test Results

Date Tested: _______________
Tested By: _______________
Windows Version: _______________
Test Result: [ ] PASS [ ] FAIL

Notes:
_________________________________
_________________________________
_________________________________
