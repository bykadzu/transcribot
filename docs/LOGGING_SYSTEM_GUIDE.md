# WisperFlow Local - Logging System Guide

## Overview

WisperFlow Local includes a comprehensive logging system that helps you troubleshoot issues, monitor application behavior, and track transcription activities. The logging system features file-based logging with automatic rotation, an in-app log viewer, and configurable log levels.

---

## Features

### 1. File-Based Logging
- **Automatic Log Files**: All application events are logged to files in the `logs/` directory
- **Log Rotation**: Log files automatically rotate when they reach 10MB
- **Backup Files**: Keeps up to 5 backup log files
- **UTF-8 Encoding**: Supports international characters in logs

### 2. In-App Log Viewer
- **Real-Time Viewing**: View logs directly within the application
- **Color-Coded Levels**: Different colors for ERROR, WARNING, DEBUG, and INFO messages
- **Filtering**: Filter logs by level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- **Search**: Search through logs with real-time filtering
- **Auto-Refresh**: Optional auto-refresh every 2 seconds
- **Export**: Export logs to text files for sharing or analysis

### 3. Configurable Log Levels
- **DEBUG**: Detailed information for diagnosing problems
- **INFO**: General informational messages (default)
- **WARNING**: Warning messages for potentially problematic situations
- **ERROR**: Error messages for serious problems
- **CRITICAL**: Critical messages for very serious errors

---

## Accessing the Log Viewer

### From Settings Panel
1. Click **⚙️ Settings** in the sidebar
2. Scroll down to the **System** section
3. Click **📋 View Logs** button

---

## Using the Log Viewer

### Toolbar Controls

- **🔄 Refresh**: Manually reload the latest log entries
- **Auto-refresh**: Enable to automatically refresh logs every 2 seconds
- **Filter**: Show only specific log levels (ALL, DEBUG, INFO, WARNING, ERROR, CRITICAL)
- **Search**: Type any text to search through log entries (case-insensitive)
- **💾 Export**: Export current logs to a text file
- **🗑️ Clear Old Logs**: Delete log files older than 30 days

### Status Bar
- **Left**: Shows number of log entries loaded or search results
- **Right**: Shows total log files and disk space used

---

## Configuring Log Level

1. Go to **⚙️ Settings**
2. Scroll to **System** section
3. Select desired log level from **Log Level** dropdown

### Log Level Recommendations

- **DEBUG**: Use when troubleshooting specific issues (creates large log files)
- **INFO** (Default): Recommended for most users - logs major events and user actions
- **WARNING**: Only see potential problems
- **ERROR**: Only see actual errors
- **CRITICAL**: Only see severe application-breaking errors

---

## Log File Location

```
WisperFlow Local/
└── logs/
    ├── wisperflow.log          # Current log file
    ├── wisperflow.log.1        # Previous log (most recent backup)
    ├── wisperflow.log.2-5      # Older backups
```

### Log Entry Format
```
2025-10-07 14:23:45 - WisperFlow.Main - INFO - main.py:3120 - Starting audio recording
```

---

## Common Use Cases

### Troubleshooting Recording Issues
1. Set log level to **DEBUG**
2. Try to record audio
3. Open log viewer and filter by **ERROR** or **WARNING**
4. Look for messages about audio device, microphone permissions, or sample rate

### Monitoring Transcription Performance
1. Keep log level at **INFO**
2. Perform transcriptions
3. Search for "completed" or "duration" in log viewer

### Exporting Logs for Support
1. Open log viewer
2. Set filter to **ALL**
3. Click **💾 Export**
4. Share the exported file

---

## Privacy Considerations

### What Gets Logged
- ✅ Application events and actions
- ✅ Error messages and stack traces
- ✅ Performance metrics
- ✅ Settings changes

### What Doesn't Get Logged
- ❌ Transcription text content
- ❌ Audio data
- ❌ Personal information
- ❌ Network activity (app is offline)

---

## Tips and Best Practices

- Keep log level at **INFO** for regular use
- Switch to **DEBUG** only when troubleshooting
- Clear old logs monthly to save disk space
- Export logs before reporting issues
- Logs are stored locally and never sent to external servers
