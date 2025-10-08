# Custom Dictionary Feature Guide

## Overview

The Custom Dictionary feature in WisperFlow Local allows you to add custom words, technical terms, and specialized vocabulary to improve transcription accuracy. This is particularly useful for:

- Technical terminology (API, Kubernetes, PostgreSQL, etc.)
- Brand names and product names
- Industry-specific jargon
- Proper nouns and names
- Acronyms and abbreviations
- Words with specific pronunciations

## Features

### 1. Add Custom Entries

Add words with the following options:

- **Word**: The term you want to recognize (required)
- **Replacement**: How you want it displayed in transcriptions (optional)
- **Phonetic**: Pronunciation hint to help recognition (optional)
- **Case Sensitive**: Whether matching should respect case (optional)

### 2. Search and Filter

- **Search**: Find entries by word, replacement, or phonetic hint
- **Sort Options**:
  - By Word (alphabetical)
  - By Created (newest first)
  - By Usage (most used first)

### 3. Edit and Delete

- Edit any entry to update its properties
- Delete individual entries
- Clear all entries at once

### 4. Import/Export

- Export your dictionary to JSON format
- Import dictionaries from JSON files
- Merge or replace when importing

### 5. Usage Tracking

- Automatically tracks how often each entry is used
- Sort by usage to see your most-used terms

## How to Use

### Adding a New Entry

1. Navigate to the **Dictionary** panel from the sidebar
2. Fill in the entry details:
   - **Word**: Enter the word or phrase (e.g., "API")
   - **Replacement**: Optionally specify how to display it (e.g., "Application Programming Interface")
   - **Phonetic**: Add pronunciation hints (e.g., "ay-pee-eye")
   - **Case Sensitive**: Check if case matters (e.g., "API" vs "api")
3. Click **Add Entry**

### Example Entries

#### Technical Terms
```
Word: kubernetes
Replacement: Kubernetes
Phonetic: koo-ber-net-eez
Case Sensitive: No
```

#### Acronyms
```
Word: API
Replacement: API
Phonetic: A-P-I
Case Sensitive: Yes
```

#### Brand Names
```
Word: PostgreSQL
Replacement: PostgreSQL
Phonetic: post-gres-Q-L
Case Sensitive: Yes
```

#### Medical Terms
```
Word: acetaminophen
Replacement: acetaminophen
Phonetic: uh-see-tuh-MIN-uh-fen
Case Sensitive: No
```

### Editing an Entry

1. Find the entry in the dictionary list
2. Click the **Edit** button
3. Modify any fields
4. Click **Save Changes**

### Deleting an Entry

1. Find the entry in the dictionary list
2. Click the **Delete** (🗑️) button
3. Confirm the deletion

### Searching Entries

1. Use the search box at the top of the dictionary list
2. Type any part of the word, replacement, or phonetic hint
3. Results update automatically as you type

### Exporting Your Dictionary

1. Click **Export Dictionary** at the bottom
2. Choose a location and filename
3. The dictionary is saved as a JSON file

### Importing a Dictionary

1. Click **Import Dictionary** at the bottom
2. Select a JSON dictionary file
3. Choose to **Merge** (keep existing) or **Replace** (clear existing)
4. Click OK to import

## Dictionary File Format

The dictionary is stored in `data/dictionary.json` with the following structure:

```json
[
  {
    "id": "uuid-string",
    "word": "API",
    "replacement": "Application Programming Interface",
    "phonetic": "A-P-I",
    "case_sensitive": true,
    "created": "2025-10-07 14:30:00",
    "usage_count": 5
  }
]
```

## Best Practices

### 1. Start with Common Terms

Add the technical terms and jargon you use most frequently first.

### 2. Use Phonetic Hints

For words that are commonly misrecognized, add phonetic hints to improve accuracy.

### 3. Be Consistent with Case

- Use case-sensitive matching for acronyms (API, SQL, HTTP)
- Use case-insensitive for regular words

### 4. Test Your Entries

After adding entries, test them by recording audio that includes those terms.

### 5. Organize by Category

Consider creating separate dictionaries for different contexts:
- Technical/programming terms
- Medical terminology
- Legal jargon
- Industry-specific vocabulary

### 6. Regular Maintenance

- Review usage statistics to see which entries are most helpful
- Remove entries that aren't being used
- Update phonetic hints if recognition isn't improving

## Tips for Better Recognition

### Acronyms

For acronyms, spell out the phonetic pronunciation:
- API → "A-P-I" or "ay-pee-eye"
- SQL → "S-Q-L" or "sequel"
- HTTP → "H-T-T-P"

### Technical Terms

Break down complex technical terms:
- Kubernetes → "koo-ber-net-eez"
- PostgreSQL → "post-gres-Q-L"
- OAuth → "oh-auth"

### Proper Nouns

Add common names and places you reference:
- Company names
- Product names
- Location names
- People's names

### Compound Words

For compound words, consider adding both forms:
- "machine learning" and "machinelearning"
- "open source" and "opensource"

## Limitations

### Current Implementation

The dictionary feature in Task 13.1 provides:
- ✅ Complete UI for managing entries
- ✅ Add, edit, delete functionality
- ✅ Search and filtering
- ✅ Import/export capabilities
- ✅ Usage tracking
- ⏳ Integration with Whisper (Task 13.2)

### Future Enhancement (Task 13.2)

Task 13.2 will integrate the dictionary with the transcription engine to:
- Pre-process custom words before transcription
- Post-process transcriptions to apply dictionary replacements
- Handle case sensitivity correctly
- Support technical terminology recognition

## Troubleshooting

### Entry Not Being Added

- Check that the word field is not empty
- Verify the entry doesn't already exist
- Try removing special characters if having issues

### Search Not Finding Entries

- Check spelling
- Try searching for partial matches
- Clear the search box to see all entries

### Import Failing

- Verify the JSON file is valid
- Check that the file format matches the expected structure
- Try exporting a sample dictionary to see the correct format

### Dictionary Not Persisting

- Check that the `data` directory exists
- Verify write permissions for the data directory
- Look for error messages in the console

## Statistics

The dictionary panel displays statistics about your dictionary:

- **Total Entries**: Number of words in your dictionary
- **Case Sensitive Entries**: How many use case-sensitive matching
- **Entries with Phonetic**: How many have pronunciation hints
- **Total Usage**: Combined usage count across all entries

## Keyboard Shortcuts

Currently, the dictionary panel uses standard UI interactions. Future versions may include:

- Ctrl+F: Focus search box
- Ctrl+N: Add new entry
- Delete: Delete selected entry
- Ctrl+E: Export dictionary
- Ctrl+I: Import dictionary

## Integration with Transcription

Once Task 13.2 is completed, the dictionary will automatically:

1. **Pre-process**: Prepare custom words for better recognition
2. **Post-process**: Apply replacements after transcription
3. **Track Usage**: Increment usage count when entries are used
4. **Learn**: Improve recognition over time based on usage patterns

## Examples by Industry

### Software Development
- API, REST, GraphQL, JSON, XML
- React, Angular, Vue, Node.js
- Docker, Kubernetes, AWS, Azure
- Git, GitHub, GitLab, CI/CD

### Medical
- Acetaminophen, ibuprofen, aspirin
- Hypertension, diabetes, pneumonia
- MRI, CT scan, X-ray, ultrasound
- Prescription, diagnosis, prognosis

### Legal
- Plaintiff, defendant, litigation
- Deposition, subpoena, affidavit
- Jurisdiction, precedent, statute
- Contract, agreement, clause

### Finance
- Portfolio, dividend, equity
- Cryptocurrency, blockchain, Bitcoin
- ROI, P&L, EBITDA, KPI
- Asset, liability, revenue

## Support

For issues or questions about the dictionary feature:

1. Check this guide for common solutions
2. Review the console output for error messages
3. Verify your dictionary.json file is valid
4. Test with simple entries first before adding complex terms

## Version History

- **v1.0.0** (Task 13.1): Initial dictionary management UI
  - Add, edit, delete entries
  - Search and filtering
  - Import/export functionality
  - Usage tracking
  - Statistics display

- **v1.1.0** (Task 13.2 - Planned): Transcription integration
  - Pre-processing for custom words
  - Post-processing replacements
  - Case sensitivity handling
  - Technical terminology support
