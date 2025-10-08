# History Filtering and Sorting Guide

## Overview
The History panel in WisperFlow Local provides powerful filtering and sorting capabilities to help you quickly find and organize your transcriptions. This guide covers all available filters and sort options.

---

## Filter Controls

### Search Bar
**Location**: Top of History panel  
**Purpose**: Search transcription content

**How to Use**:
1. Click in the search box
2. Type your search query
3. Results update automatically as you type
4. Click the ✕ button to clear the search

**Tips**:
- Search is case-insensitive
- Searches the full transcription text
- Partial words are matched
- Use specific terms for better results

**Example**:
- Search "meeting" to find all meeting transcriptions
- Search "project alpha" to find specific project discussions

---

## Language Filter

**Location**: Filter row 1  
**Options**: All Languages, English, Spanish, French, German, etc.

**How to Use**:
1. Click the Language dropdown
2. Select a language
3. Results update immediately

**Tips**:
- "All Languages" shows all transcriptions
- Only languages in your history appear in the list
- Combine with other filters for precise results

**Example**:
- Select "Spanish" to see only Spanish transcriptions
- Combine with date filter to find recent Spanish recordings

---

## Date Range Filter

**Location**: Filter row 1  
**Format**: YYYY-MM-DD

**How to Use**:
1. Click in the "From" field
2. Enter start date (e.g., 2025-01-01)
3. Click in the "To" field
4. Enter end date (e.g., 2025-01-31)
5. Results update as you type

**Tips**:
- Use either "From" or "To" alone for open-ended ranges
- Use both for a specific date range
- Invalid dates are ignored
- Leave blank to show all dates

**Examples**:
- From: 2025-01-01, To: 2025-01-07 → This week's transcriptions
- From: 2025-01-01, To: (blank) → All transcriptions since January 1st
- From: (blank), To: 2024-12-31 → All transcriptions before 2025

---

## Duration Filter

**Location**: Filter row 2  
**Options**:
- All Durations (default)
- < 30 seconds
- 30s - 1 min
- 1 - 5 min
- 5 - 10 min
- > 10 min

**How to Use**:
1. Click the Duration dropdown
2. Select a duration range
3. Results update immediately

**Tips**:
- Great for finding quick notes vs. long recordings
- Combine with search to find long recordings about specific topics
- Use "< 30 seconds" to find quick voice memos

**Examples**:
- Select "< 30 seconds" to find quick voice notes
- Select "> 10 min" to find detailed recordings
- Select "1 - 5 min" for medium-length transcriptions

---

## Sort Options

**Location**: Filter row 2  
**Options**:
- Newest First (default)
- Oldest First
- Longest First
- Shortest First
- A-Z (alphabetical)
- Z-A (reverse alphabetical)

**How to Use**:
1. Click the Sort by dropdown
2. Select a sort option
3. Results reorder immediately

**Sort Descriptions**:

### Newest First (Default)
- Most recent transcriptions appear first
- Based on recording timestamp
- Best for finding recent work

### Oldest First
- Oldest transcriptions appear first
- Useful for reviewing history chronologically
- Good for finding early recordings

### Longest First
- Longest recordings appear first
- Based on recording duration
- Useful for finding detailed discussions

### Shortest First
- Shortest recordings appear first
- Good for finding quick notes
- Helps identify brief recordings

### A-Z (Alphabetical)
- Sorted by transcription text content
- Case-insensitive sorting
- Useful for finding specific content

### Z-A (Reverse Alphabetical)
- Reverse alphabetical order
- Case-insensitive sorting
- Alternative browsing method

**Examples**:
- Use "Longest First" to review detailed recordings
- Use "A-Z" to find transcriptions starting with specific words
- Use "Newest First" to see recent work

---

## Clear Filters Button

**Location**: Filter row 2, right side  
**Purpose**: Reset all filters at once

**How to Use**:
1. Click "Clear Filters" button
2. All filters reset to defaults:
   - Search: cleared
   - Language: All Languages
   - Date range: cleared
   - Duration: All Durations
   - Sort: Newest First

**Tips**:
- Quick way to start fresh
- Useful when filters produce no results
- Resets everything in one click

---

## Combining Filters

### Power of Combined Filters
All filters work together to help you find exactly what you need. You can combine any or all filters for precise results.

### Common Filter Combinations

#### Example 1: Recent Long English Recordings
```
Search: (blank)
Language: English
Date From: 2025-01-01
Date To: (blank)
Duration: > 10 min
Sort: Newest First
```
**Result**: Recent, detailed English transcriptions

#### Example 2: Quick Spanish Notes
```
Search: (blank)
Language: Spanish
Date From: (blank)
Date To: (blank)
Duration: < 30 seconds
Sort: Newest First
```
**Result**: Recent quick Spanish voice memos

#### Example 3: Meeting Transcriptions This Week
```
Search: meeting
Language: All Languages
Date From: 2025-01-01
Date To: 2025-01-07
Duration: All Durations
Sort: Longest First
```
**Result**: All meeting transcriptions from this week, longest first

#### Example 4: Find Specific Project Discussion
```
Search: project alpha
Language: English
Date From: 2024-12-01
Date To: 2024-12-31
Duration: 1 - 5 min
Sort: Newest First
```
**Result**: Recent medium-length discussions about "project alpha"

---

## Entry Count Display

**Location**: Top right of History panel

**What It Shows**:
- When no filters: "X entries" (total count)
- When filtered: "X of Y entries" (filtered count of total)

**Examples**:
- "50 entries" → 50 total transcriptions, no filters active
- "12 of 50 entries" → 12 match current filters, 50 total

**Tips**:
- Helps you understand filter effectiveness
- Shows if filters are too restrictive
- Indicates when to adjust filters

---

## Tips and Best Practices

### Finding Specific Content
1. Start with a text search
2. Add language filter if needed
3. Narrow by date range
4. Refine with duration filter
5. Sort for best viewing order

### Browsing History
1. Use sort options to organize
2. Apply duration filter to focus on recording length
3. Use date range for time-based browsing

### Quick Access
1. Use "Newest First" for recent work
2. Use "Longest First" for detailed recordings
3. Use search for specific topics

### When You Get No Results
1. Check if filters are too restrictive
2. Try removing one filter at a time
3. Use "Clear Filters" to start over
4. Verify date format (YYYY-MM-DD)

### Performance Tips
1. Filters work instantly on typical history sizes
2. More specific filters = faster results
3. All filtering happens locally (no internet needed)

---

## Keyboard Shortcuts

Currently, filters are mouse/touch operated. Future versions may include:
- Ctrl+F: Focus search box
- Ctrl+L: Clear filters
- Arrow keys: Navigate results

---

## Troubleshooting

### No Results Found
**Problem**: Filters show "No results found"  
**Solutions**:
- Click "Clear Filters" and try again
- Check date format (must be YYYY-MM-DD)
- Verify language filter isn't too restrictive
- Try broader duration range

### Search Not Working
**Problem**: Search doesn't find expected results  
**Solutions**:
- Check spelling
- Try partial words
- Remove other filters
- Verify transcription contains the search term

### Dates Not Working
**Problem**: Date filter doesn't work  
**Solutions**:
- Use YYYY-MM-DD format (e.g., 2025-01-07)
- Check that "From" date is before "To" date
- Verify dates are valid
- Try clearing and re-entering dates

### Slow Performance
**Problem**: Filters seem slow  
**Solutions**:
- This is rare with typical history sizes
- Try clearing old history entries
- Restart the application
- Check system resources

---

## Advanced Use Cases

### Weekly Review
```
Date From: [Last Monday]
Date To: [Last Sunday]
Sort: Longest First
```
Review last week's transcriptions, longest first

### Language Learning
```
Language: [Target Language]
Duration: < 30 seconds
Sort: Newest First
```
Find recent short practice recordings

### Project Documentation
```
Search: [Project Name]
Duration: > 10 min
Sort: Newest First
```
Find detailed project discussions

### Quick Notes Archive
```
Duration: < 30 seconds
Sort: A-Z
```
Browse all quick voice memos alphabetically

---

## Future Enhancements

Planned improvements for future versions:
- Custom duration ranges
- Save filter presets
- Export filtered results
- More sort options
- Filter by word count
- Advanced search operators
- Bulk operations on filtered results

---

## Summary

The History filtering and sorting system provides:
- ✓ Text search
- ✓ Language filtering
- ✓ Date range filtering
- ✓ Duration filtering
- ✓ Multiple sort options
- ✓ Combined filter support
- ✓ Real-time updates
- ✓ Clear visual feedback

Use these tools to quickly find and organize your transcriptions, making WisperFlow Local even more powerful and efficient.

---

## Need Help?

If you have questions or suggestions:
1. Check this guide first
2. Review the main user guide
3. Check for updates
4. Submit feedback through the application

Happy transcribing! 🎙️
