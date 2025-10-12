# Icon System Guide - WisperFlow

**Purpose**: Understand how icons work in WisperFlow and how to customize them

---

## 📍 Icon Types in WisperFlow

### 1. UI Icons (Sidebar, Buttons) - Unicode Emojis ✅

**Type**: Text-based Unicode emoji characters
**Format**: No files - embedded directly in code
**Location**: `src/main.py`

#### Current Icons

```python
# Sidebar Navigation (line 145-150)
"🎤 Record"       # Microphone
"📜 History"      # Scroll
"📖 Dictionary"   # Book
"✏️ Edit"         # Pencil
"⚙️ Settings"     # Gear
"❓ Help"         # Question mark

# Record Button (line 249)
text="🎤"         # Large microphone button

# Other UI Elements
"📁"  # Import audio, file browser
"📋"  # Copy button
"🔍"  # Search boxes
"⌨️"  # Keyboard shortcuts
"💡"  # Info hints
"🎙️"  # Recording in progress
```

#### How to Change UI Icons

1. **Find the icon location** in `src/main.py`
2. **Replace with any Unicode emoji**:
   ```python
   # Before
   ("record", "🎤 Record", 1)

   # After - use different emoji
   ("record", "🎵 Record", 1)  # Musical note
   ("record", "🔊 Record", 1)  # Speaker
   ("record", "📻 Record", 1)  # Radio
   ```

3. **Find emojis**: Visit [Emojipedia](https://emojipedia.com) or [Unicode Table](https://unicode-table.com/en/sets/emoji/)

4. **Test immediately**: Just save and run - no compilation needed!

**Pros**:
- ✅ Easy to change
- ✅ No image files to manage
- ✅ Scales perfectly at any size
- ✅ Works cross-platform

**Cons**:
- ❌ Limited to available Unicode emojis
- ❌ May look different on different systems
- ❌ Can't create custom designs

---

### 2. System Tray Icon - Dynamically Generated 🎨

**Type**: Programmatically drawn with PIL (Python Imaging Library)
**Format**: Python code generates images at runtime
**Location**: `src/tray_manager.py` (lines 71-101)

#### Current Implementation

```python
def _create_microphone_icon(self, color):
    """Draw a microphone shape"""
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))  # Transparent background
    draw = ImageDraw.Draw(img)

    # Microphone head (rounded capsule)
    draw.ellipse([20, 10, 44, 40], fill=color)
    draw.rectangle([20, 25, 44, 40], fill=color)

    # Microphone handle
    draw.rectangle([28, 40, 36, 50], fill=color)

    # Microphone base
    draw.ellipse([22, 50, 42, 56], fill=color)
    draw.rectangle([22, 53, 42, 56], fill=color)

    # Highlight for depth
    highlight = tuple(min(255, c + 40) for c in color)
    draw.ellipse([24, 14, 32, 22], fill=highlight)

    return img
```

#### Three States

```python
# In _create_icons() method (lines 60-66)
self.icon_idle = self._create_microphone_icon((128, 128, 128))      # Gray
self.icon_recording = self._create_microphone_icon((220, 38, 38))   # Red
self.icon_processing = self._create_microphone_icon((251, 146, 60)) # Orange
```

#### How to Change Tray Icon

**Option A: Modify the Shape**

Edit coordinates in `_create_microphone_icon()`:
```python
# Make microphone wider
draw.ellipse([15, 10, 49, 40], fill=color)  # Changed from [20, 10, 44, 40]

# Add new elements
draw.circle([32, 30], radius=5, fill=highlight)  # Add a circle
```

**Option B: Use a PNG Image Instead**

Replace the entire method:
```python
def _create_microphone_icon(self, color):
    """Load icon from PNG file"""
    img = Image.open('assets/tray_icon.png')
    img = img.resize((64, 64), Image.LANCZOS)

    # Optional: Tint the image with the color
    # (requires more advanced PIL code)

    return img
```

**Option C: Create Different Icons for Each State**

```python
def _create_icons(self):
    """Load different images for each state"""
    self.icon_idle = Image.open('assets/icon_idle.png').resize((64, 64))
    self.icon_recording = Image.open('assets/icon_rec.png').resize((64, 64))
    self.icon_processing = Image.open('assets/icon_proc.png').resize((64, 64))
```

**Pros**:
- ✅ Can create any shape/design
- ✅ Color changes dynamically by state
- ✅ No external files needed (current implementation)

**Cons**:
- ❌ Harder to modify (requires understanding coordinates)
- ❌ Can use PNG but requires PIL knowledge

---

### 3. Application Icon (.ico) - Missing! ⚠️

**Type**: Windows icon file
**Format**: `.ico` format (multi-resolution)
**Location**: Should be at `assets/icon.ico`
**Status**: ❌ **NOT CREATED YET**

#### Where It's Referenced

```python
# wisperflow.spec (line 84)
icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None
```

```nsi
# build_installer.nsi (lines 22-23)
Icon "assets\icon.ico"
UninstallIcon "assets\icon.ico"
```

#### How to Add App Icon

**Step 1: Create `assets/` folder**
```bash
mkdir assets
```

**Step 2: Create/convert icon to .ico format**

**Option A: Use Online Converter**
1. Design icon as PNG (256x256 recommended)
2. Convert at [ConvertICO](https://convertio.co/png-ico/)
3. Download as `icon.ico`

**Option B: Use GIMP**
1. Create 256x256 image
2. Export As → select `.ico` format
3. Choose multiple resolutions (16, 32, 48, 256)

**Option C: Use ImageMagick**
```bash
magick convert icon.png -define icon:auto-resize=256,128,64,48,32,16 icon.ico
```

**Step 3: Save to assets folder**
```bash
# Place at:
whispering/assets/icon.ico
```

**Step 4: Rebuild installer**
```bash
build_all.bat
```

#### Recommended Icon Design

For a transcription app:
- 🎤 Microphone symbol
- Purple color scheme (match app theme)
- Simple, recognizable at small sizes
- Include company/app name if space allows

**Requirements**:
- Size: 256x256 (will be resized automatically)
- Format: `.ico` (Windows icon format)
- Background: Transparent or solid color
- Style: Flat design (modern look)

---

## 🎨 Icon Customization Examples

### Example 1: Change Sidebar Icons to Different Style

```python
# src/main.py line 145
nav_items = [
    ("record", "🎙️ Record", 1),     # Studio mic instead of handheld
    ("history", "🕐 History", 2),    # Clock instead of scroll
    ("dictionary", "📚 Dictionary", 3), # Books instead of single book
    ("edit", "✍️ Edit", 4),          # Writing hand instead of pencil
    ("settings", "🔧 Settings", 5),  # Wrench instead of gear
    ("help", "💬 Help", 6)           # Speech bubble instead of question
]
```

### Example 2: Use Text Instead of Emojis

```python
nav_items = [
    ("record", "REC", 1),       # Plain text
    ("history", "HIST", 2),
    ("dictionary", "DICT", 3),
    ("edit", "EDIT", 4),
    ("settings", "SET", 5),
    ("help", "HELP", 6)
]
```

### Example 3: Load Custom Tray Icon from File

```python
# src/tray_manager.py
def _create_icons(self):
    """Load custom icons from files"""
    try:
        self.icon_idle = Image.open('assets/tray_idle.png').resize((64, 64))
        self.icon_recording = Image.open('assets/tray_recording.png').resize((64, 64))
        self.icon_processing = Image.open('assets/tray_processing.png').resize((64, 64))
    except FileNotFoundError:
        # Fallback to programmatic icons
        self.icon_idle = self._create_microphone_icon((128, 128, 128))
        self.icon_recording = self._create_microphone_icon((220, 38, 38))
        self.icon_processing = self._create_microphone_icon((251, 146, 60))
```

---

## 📦 Asset Management

### Current Structure
```
whispering/
├── src/
│   ├── main.py              # UI icons (emojis in code)
│   └── tray_manager.py      # Tray icons (generated)
├── assets/                  # ❌ DOES NOT EXIST
│   └── icon.ico            # ❌ MISSING
└── wisperflow.spec         # References assets/icon.ico
```

### Recommended Structure
```
whispering/
├── src/
│   ├── main.py
│   └── tray_manager.py
├── assets/                  # ✅ CREATE THIS
│   ├── icon.ico            # ✅ App icon (for installer)
│   ├── tray_idle.png       # Optional: custom tray icons
│   ├── tray_recording.png  # Optional
│   └── tray_processing.png # Optional
└── wisperflow.spec
```

---

## 🛠️ Testing Icon Changes

### Test UI Icons (Emojis)
1. Edit emoji in `src/main.py`
2. Save file
3. Run app: `python src/main.py`
4. Check sidebar/buttons immediately

### Test Tray Icon
1. Edit `src/tray_manager.py`
2. Save file
3. Run app
4. Check system tray (bottom-right Windows taskbar)
5. Try recording to see color change

### Test App Icon (.ico)
1. Create `assets/icon.ico`
2. Build installer: `build_all.bat`
3. Install app from generated installer
4. Check:
   - Desktop shortcut icon
   - Start menu icon
   - Taskbar icon when app runs
   - Alt+Tab switcher icon

---

## 💡 Tips & Best Practices

### For UI Icons (Emojis)
- ✅ Use simple, recognizable emojis
- ✅ Keep consistent visual style
- ✅ Test on different operating systems
- ✅ Avoid complex multi-character emojis (may not render well)

### For Tray Icons
- ✅ Keep designs simple (64x64 is small)
- ✅ Use high contrast (visible on light/dark backgrounds)
- ✅ Test all three states (idle, recording, processing)
- ✅ Ensure icon is readable at small sizes

### For App Icon (.ico)
- ✅ Include multiple resolutions in one file
- ✅ Use transparent background
- ✅ Match app's brand/color scheme
- ✅ Test at 16x16 size (smallest used by Windows)

---

## 🔧 Tools & Resources

### Icon Creation Tools
- **Free**: [GIMP](https://www.gimp.org/) - Create/edit icons
- **Free**: [Inkscape](https://inkscape.org/) - Vector graphics
- **Online**: [RealFaviconGenerator](https://realfavicongenerator.net/) - Multi-format icons
- **Online**: [ConvertICO](https://convertio.co/png-ico/) - PNG to ICO converter

### Icon Libraries
- **Emojis**: [Emojipedia](https://emojipedia.com/)
- **Free Icons**: [Font Awesome](https://fontawesome.com/)
- **Free Icons**: [Feather Icons](https://feathericons.com/)
- **Premium**: [Noun Project](https://thenounproject.com/)

### PIL Documentation
- [Pillow Docs](https://pillow.readthedocs.io/)
- [ImageDraw Module](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html)

---

## ❓ Common Questions

**Q: Can I use PNG instead of emojis for sidebar?**
A: Technically yes, but requires loading images with PIL and converting to PhotoImage. Current emoji approach is simpler.

**Q: Why generate tray icons instead of using PNG files?**
A: So we can dynamically change colors for different states without needing 3 separate images.

**Q: Do I need the .ico file to run the app?**
A: No - only needed for the installer. Running `python src/main.py` works without it.

**Q: Can I use custom fonts/icons instead of emojis?**
A: Yes, but requires embedding icon fonts (more complex). Emojis are simpler.

**Q: Will icons look the same on Mac/Linux?**
A: Emojis may look different (system-dependent). Tray icons will look the same.

---

*Last updated: 2025-01-09*
*Part of WisperFlow Local documentation*
