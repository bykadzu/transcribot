# Logging System - Quick Reference

## Access Log Viewer
**Settings → System → 📋 View Logs**

## Log Levels
- **DEBUG**: Detailed troubleshooting info
- **INFO**: Normal operations (default)
- **WARNING**: Potential issues
- **ERROR**: Actual errors
- **CRITICAL**: Severe errors

## Log Viewer Controls
- **🔄 Refresh**: Reload logs
- **Auto-refresh**: Update every 2 seconds
- **Filter**: Show specific levels
- **Search**: Find text in logs
- **💾 Export**: Save logs to file
- **🗑️ Clear Old Logs**: Delete logs >30 days

## Log Files
Location: `logs/wisperflow.log`
- Auto-rotates at 10MB
- Keeps 5 backup files
- Max ~50MB total

## Quick Tips
✅ Use INFO for daily use
✅ Use DEBUG for troubleshooting
✅ Export logs when reporting issues
✅ Clear old logs monthly
✅ Logs are 100% local (never uploaded)

## What's Logged
✅ App events, errors, performance
❌ Transcription text, audio, personal data
