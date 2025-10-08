# Dictionary Panel UI Overview

## Visual Layout

The Dictionary panel is organized into several key sections:

```
┌─────────────────────────────────────────────────────────────┐
│  📖 Custom Dictionary                        0 entries       │
│  Add custom words and technical terms to improve accuracy    │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─ Add New Entry ─────────────────────────────────────┐   │
│  │                                                       │   │
│  │  Word:         [Enter word or phrase            ]    │   │
│  │  Replacement:  [How to display it (optional)    ]    │   │
│  │  Phonetic:     [Pronunciation hint (optional)   ]    │   │
│  │  ☐ Case sensitive                                    │   │
│  │                                                       │   │
│  │              [➕ Add Entry]                           │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                               │
│  [🔍 Search dictionary...        ] Sort by: [Word ▼]        │
│                                                               │
│  ┌─ Dictionary Entries ─────────────────────────────────┐   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │ API → Application Programming Interface     │    │   │
│  │  │ 🔊 A-P-I • Case sensitive • Used 5x         │    │   │
│  │  │ Added: 2025-10-07 14:30:00                  │    │   │
│  │  │                        [✏️ Edit]  [🗑️]      │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │ kubernetes → Kubernetes                      │    │   │
│  │  │ 🔊 koo-ber-net-eez • Used 2x                │    │   │
│  │  │ Added: 2025-10-07 14:32:00                  │    │   │
│  │  │                        [✏️ Edit]  [🗑️]      │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │ PostgreSQL                                   │    │   │
│  │  │ 🔊 post-gres-Q-L • Case sensitive           │    │   │
│  │  │ Added: 2025-10-07 14:35:00                  │    │   │
│  │  │                        [✏️ Edit]  [🗑️]      │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │                                                       │   │
│  └───────────────────────────────────────────────────────┘   │
│                                                               │
│  [📤 Export Dictionary] [📥 Import Dictionary] [🗑️ Clear All]│
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Section Breakdown

### 1. Header Section
```
📖 Custom Dictionary                        0 entries
Add custom words and technical terms to improve accuracy
```
- **Title**: Shows the panel name with icon
- **Statistics**: Displays total number of entries
- **Subtitle**: Brief description of the feature

### 2. Add Entry Section
```
┌─ Add New Entry ─────────────────────────────────────┐
│                                                       │
│  Word:         [Enter word or phrase            ]    │
│  Replacement:  [How to display it (optional)    ]    │
│  Phonetic:     [Pronunciation hint (optional)   ]    │
│  ☐ Case sensitive                                    │
│                                                       │
│              [➕ Add Entry]                           │
└───────────────────────────────────────────────────────┘
```
- **Word Field**: Required input for the term to recognize
- **Replacement Field**: Optional - how to display the word
- **Phonetic Field**: Optional - pronunciation hint
- **Case Sensitive**: Checkbox for case-sensitive matching
- **Add Button**: Submits the new entry

### 3. Search and Filter Section
```
[🔍 Search dictionary...        ] Sort by: [Word ▼]
```
- **Search Box**: Real-time filtering as you type
- **Sort Dropdown**: Options: Word, Created, Usage

### 4. Dictionary Entries List
```
┌─────────────────────────────────────────────┐
│ API → Application Programming Interface     │
│ 🔊 A-P-I • Case sensitive • Used 5x         │
│ Added: 2025-10-07 14:30:00                  │
│                        [✏️ Edit]  [🗑️]      │
└─────────────────────────────────────────────┘
```

Each entry shows:
- **First Line**: Word and replacement (if different)
- **Second Line**: Phonetic hint, case sensitivity, usage count
- **Third Line**: Creation date
- **Buttons**: Edit and Delete actions

### 5. Action Buttons Section
```
[📤 Export Dictionary] [📥 Import Dictionary] [🗑️ Clear All]
```
- **Export**: Save dictionary to JSON file
- **Import**: Load dictionary from JSON file
- **Clear All**: Delete all entries (with confirmation)

## Empty State

When no entries exist:
```
┌─────────────────────────────────────────────────────┐
│                                                       │
│                                                       │
│         No dictionary entries yet.                   │
│    Add custom words to improve transcription         │
│              accuracy.                                │
│                                                       │
│                                                       │
└─────────────────────────────────────────────────────┘
```

## Edit Dialog

When clicking Edit on an entry:
```
┌─────────────────────────────────────────────┐
│          Edit Dictionary Entry               │
│                                              │
│  Word:         [API                     ]    │
│  Replacement:  [Application Programming ]    │
│                [Interface               ]    │
│  Phonetic:     [A-P-I                   ]    │
│  ☑ Case sensitive                            │
│                                              │
│     [💾 Save Changes]  [Cancel]              │
└─────────────────────────────────────────────┘
```

## Color Scheme

The dictionary panel uses the app's consistent color scheme:

- **Primary Color**: Purple (#8b5cf6, #7c3aed)
- **Success Color**: Green (#4ade80)
- **Error Color**: Red (#ef4444, #dc2626)
- **Text Color**: White/Gray (dark mode)
- **Background**: Dark gray frames

## Interactive Elements

### Buttons
- **Add Entry**: Purple, prominent
- **Edit**: Purple outline, smaller
- **Delete**: Red, icon only
- **Export/Import**: Purple outline
- **Clear All**: Red, destructive action

### Input Fields
- **Text Inputs**: Dark background, light text
- **Placeholder Text**: Gray, helpful hints
- **Focus State**: Purple border highlight

### Feedback
- **Success Messages**: Green banner at top
- **Error Messages**: Red banner at top
- **Confirmation Dialogs**: Modal popups

## Responsive Behavior

### Scrolling
- Entry list scrolls independently
- Header and action buttons remain fixed
- Smooth scrolling with mouse wheel

### Search
- Updates instantly as you type
- Highlights matching entries
- Shows count of results

### Sorting
- Instant re-ordering
- Maintains scroll position
- Visual indicator of current sort

## Accessibility Features

- **Clear Labels**: All inputs have descriptive labels
- **Placeholder Text**: Helpful hints in input fields
- **Button Icons**: Visual indicators with text
- **Confirmation Dialogs**: Prevent accidental deletions
- **Empty States**: Helpful guidance when no entries

## User Flow Examples

### Adding a New Entry
1. User types "API" in Word field
2. User types "A-P-I" in Phonetic field
3. User checks "Case sensitive"
4. User clicks "Add Entry"
5. Success message appears
6. Entry appears in list
7. Input fields clear automatically

### Searching Entries
1. User types "kube" in search box
2. List filters to show only matching entries
3. User sees "kubernetes" entry
4. User clears search to see all entries

### Editing an Entry
1. User clicks "Edit" on an entry
2. Edit dialog opens with current values
3. User modifies fields
4. User clicks "Save Changes"
5. Dialog closes
6. Entry updates in list
7. Success message appears

### Deleting an Entry
1. User clicks delete button (🗑️)
2. Confirmation dialog appears
3. User confirms deletion
4. Entry removed from list
5. Success message appears

## Tips for Best UX

1. **Start Simple**: Add 3-5 entries to get familiar
2. **Use Search**: Find entries quickly in large dictionaries
3. **Sort by Usage**: See which terms are most helpful
4. **Export Regularly**: Backup your dictionary
5. **Test Entries**: Verify custom words improve accuracy

## Future Enhancements

Potential improvements for future versions:

- **Bulk Import**: CSV file support
- **Categories**: Group entries by topic
- **Tags**: Add multiple tags per entry
- **Favorites**: Star frequently used entries
- **Suggestions**: AI-powered entry suggestions
- **Keyboard Shortcuts**: Quick actions
- **Drag and Drop**: Reorder entries
- **Duplicate Detection**: Warn about similar entries

---

This UI provides a comprehensive, user-friendly interface for managing custom vocabulary in WisperFlow Local.
