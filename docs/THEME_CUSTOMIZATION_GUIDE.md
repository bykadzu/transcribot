# Theme Customization Guide

## Overview
WisperFlow Local now supports theme customization, allowing you to personalize the appearance of the application to match your preferences and environment.

## Features

### Theme Modes
Choose from three theme modes:
- **Dark Mode**: Dark background with light text (default)
- **Light Mode**: Light background with dark text
- **System Mode**: Automatically matches your operating system's theme

### Color Schemes
Select from four professionally designed color schemes:
- **Purple (Default)**: Original WisperFlow theme with purple accents
- **Ocean Blue**: Professional blue color palette
- **Forest Green**: Natural green color scheme
- **Dark Blue**: Deep blue professional theme

## How to Change Themes

### Step-by-Step Instructions

1. **Open Settings**
   - Click the "⚙️ Settings" button in the left sidebar
   - Or use the keyboard shortcut (if configured)

2. **Navigate to Appearance**
   - Scroll down to the "Appearance" section
   - This section is located after Export Settings

3. **Select Theme Mode**
   - Click the "Theme Mode" dropdown
   - Choose from: Dark, Light, or System
   - Changes apply immediately

4. **Select Color Scheme**
   - Click the "Color Scheme" dropdown
   - Choose from: Purple (Default), Ocean Blue, Forest Green, or Dark Blue
   - Note: Restart required for full effect

5. **Restart Application (for color schemes)**
   - Close WisperFlow Local
   - Relaunch the application
   - Your new color scheme will be fully applied

## Theme Mode Details

### Dark Mode
- **Best for**: Low-light environments, nighttime use, reducing eye strain
- **Appearance**: Dark gray/black backgrounds with white/light text
- **Benefits**: Reduces blue light exposure, easier on eyes in dark rooms

### Light Mode
- **Best for**: Bright environments, daytime use, outdoor use
- **Appearance**: White/light backgrounds with dark text
- **Benefits**: Better visibility in bright light, traditional appearance

### System Mode
- **Best for**: Users who want automatic theme switching
- **Appearance**: Matches your operating system's current theme
- **Benefits**: Seamless integration with OS, automatic day/night switching

## Color Scheme Details

### Purple (Default)
- **Primary Color**: Vibrant purple (#8b5cf6)
- **Style**: Modern, creative, original WisperFlow branding
- **Best for**: Users who prefer the original look

### Ocean Blue
- **Primary Color**: Professional blue (#3b82f6)
- **Style**: Corporate, trustworthy, calming
- **Best for**: Professional environments, business use

### Forest Green
- **Primary Color**: Natural green (#10b981)
- **Style**: Fresh, natural, eco-friendly
- **Best for**: Users who prefer green tones, nature-inspired

### Dark Blue
- **Primary Color**: Deep blue (#1e40af)
- **Style**: Sophisticated, professional, elegant
- **Best for**: Formal settings, professional presentations

## Tips and Best Practices

### Choosing a Theme Mode
1. **Consider Your Environment**
   - Bright office → Light mode
   - Home office with dim lighting → Dark mode
   - Variable lighting → System mode

2. **Consider Your Schedule**
   - Daytime work → Light mode
   - Evening/night work → Dark mode
   - All-day use → System mode

3. **Consider Eye Comfort**
   - Eye strain in dark mode → Try light mode
   - Eye strain in light mode → Try dark mode
   - Sensitive to brightness → Dark mode

### Choosing a Color Scheme
1. **Match Your Brand**
   - Corporate blue → Ocean Blue
   - Creative work → Purple
   - Nature/wellness → Forest Green

2. **Personal Preference**
   - Try each scheme to see which feels best
   - Color schemes don't affect functionality

3. **Accessibility**
   - All schemes designed with good contrast
   - Choose based on personal visibility needs

## Accessibility Considerations

### High Contrast
- Dark mode provides excellent contrast
- Light mode also maintains good contrast ratios
- All color schemes tested for readability

### Color Blindness
- All schemes use distinct colors
- Text remains readable regardless of color perception
- Important information not conveyed by color alone

### Eye Strain
- Dark mode reduces blue light exposure
- Light mode better for bright environments
- Choose based on your comfort level

## Troubleshooting

### Theme Not Changing
**Problem**: Selected theme but appearance didn't change
**Solution**: 
- Theme mode changes apply immediately
- Color scheme changes require restart
- Try restarting the application

### Colors Look Wrong
**Problem**: Colors appear different than expected
**Solution**:
- Ensure you've restarted after changing color scheme
- Check your monitor's color settings
- Try a different color scheme

### System Mode Not Working
**Problem**: System mode doesn't match OS theme
**Solution**:
- Check your OS theme settings
- Restart WisperFlow Local
- Try manually selecting Dark or Light mode

### Settings Not Saving
**Problem**: Theme resets after closing app
**Solution**:
- Check that `data/settings.json` file is writable
- Ensure you have write permissions in the app directory
- Try running as administrator (Windows)

## Technical Information

### Settings Storage
Theme preferences are stored locally in:
```
data/settings.json
```

Example settings:
```json
{
  "appearance_mode": "dark",
  "color_scheme": "purple"
}
```

### Privacy
- All theme settings stored locally on your computer
- No data sent to external servers
- Complete privacy maintained

### Performance
- Theme changes have minimal performance impact
- No additional resources required
- Instant theme mode switching

## Keyboard Shortcuts

Currently, theme changes are made through the Settings panel. Future updates may include:
- Quick theme toggle shortcut
- Color scheme cycling
- Custom keyboard shortcuts

## Frequently Asked Questions

### Q: Do I need to restart for theme mode changes?
**A**: No, theme mode (Dark/Light/System) changes apply immediately. Only color scheme changes require a restart.

### Q: Can I create custom color schemes?
**A**: Not in the current version. This feature may be added in future updates.

### Q: Will my theme settings sync across devices?
**A**: No, WisperFlow Local is privacy-focused and stores all settings locally. Each installation has independent settings.

### Q: Does theme affect transcription quality?
**A**: No, theme is purely cosmetic and doesn't affect transcription functionality.

### Q: Can I export my theme settings?
**A**: You can manually copy the `data/settings.json` file to backup or transfer theme settings.

### Q: Why does color scheme need a restart?
**A**: Due to how CustomTkinter initializes color themes, a restart ensures all UI elements properly update.

## Support

If you encounter issues with theme customization:
1. Check this guide's troubleshooting section
2. Verify your settings in `data/settings.json`
3. Try resetting to default theme (Dark + Purple)
4. Report persistent issues on the project repository

## Future Enhancements

Planned improvements for theme customization:
- Custom color picker for creating personal schemes
- Theme preview before applying
- High contrast mode for accessibility
- Additional pre-built color schemes
- Import/export theme configurations
- Quick theme toggle button in main UI

---

**Note**: Theme customization is part of WisperFlow Local's commitment to user experience while maintaining privacy and local-only operation.
