# Dictionary Feature - Quick Start Guide

## What is the Dictionary Feature?

The Custom Dictionary allows you to add technical terms, brand names, and specialized vocabulary to improve transcription accuracy. Perfect for:

- 🔧 Technical jargon (API, Kubernetes, PostgreSQL)
- 🏢 Brand and product names
- 🎓 Academic terminology
- 🏥 Medical terms
- ⚖️ Legal vocabulary

## Getting Started in 3 Steps

### Step 1: Open the Dictionary Panel

Click the **📖 Dictionary** button in the sidebar.

### Step 2: Add Your First Entry

1. Enter a word in the **Word** field (e.g., "API")
2. Optionally add:
   - **Replacement**: How to display it (e.g., "Application Programming Interface")
   - **Phonetic**: Pronunciation hint (e.g., "A-P-I")
   - **Case Sensitive**: Check if case matters
3. Click **➕ Add Entry**

### Step 3: Start Using It

Your custom words are now saved! (Note: Integration with transcription coming in Task 13.2)

## Quick Examples

### Example 1: Technical Term
```
Word: kubernetes
Replacement: Kubernetes
Phonetic: koo-ber-net-eez
```

### Example 2: Acronym
```
Word: API
Replacement: API
Phonetic: A-P-I
Case Sensitive: ✓
```

### Example 3: Brand Name
```
Word: PostgreSQL
Replacement: PostgreSQL
Phonetic: post-gres-Q-L
Case Sensitive: ✓
```

## Key Features

### 🔍 Search
Type in the search box to find entries instantly.

### 📊 Sort
Sort by:
- **Word** (alphabetical)
- **Created** (newest first)
- **Usage** (most used first)

### ✏️ Edit
Click the **Edit** button on any entry to modify it.

### 🗑️ Delete
Click the **Delete** button to remove an entry.

### 📤 Export
Save your dictionary to share or backup.

### 📥 Import
Load a dictionary from a JSON file.

## Tips for Success

1. **Start Small**: Add 5-10 of your most common terms first
2. **Use Phonetics**: Add pronunciation hints for tricky words
3. **Be Consistent**: Use case-sensitive for acronyms (API, SQL)
4. **Test Often**: Record audio with your custom terms to verify

## Common Use Cases

### Software Developers
Add: React, Node.js, Docker, Kubernetes, API, REST, GraphQL

### Medical Professionals
Add: Acetaminophen, hypertension, MRI, diagnosis, prescription

### Legal Professionals
Add: Plaintiff, defendant, litigation, subpoena, jurisdiction

### Business Professionals
Add: ROI, KPI, EBITDA, synergy, stakeholder, deliverable

## Need Help?

- 📖 See [DICTIONARY_FEATURE_GUIDE.md](DICTIONARY_FEATURE_GUIDE.md) for detailed documentation
- 🧪 Run `python test_dictionary.py` to test the feature
- 📝 Check [TASK_13.1_COMPLETE.md](TASK_13.1_COMPLETE.md) for technical details

## What's Next?

**Task 13.2** (Coming Soon) will integrate the dictionary with transcription:
- ✨ Automatic application during transcription
- 📈 Usage tracking when terms are recognized
- 🎯 Improved accuracy for custom vocabulary

---

**Happy transcribing with custom vocabulary!** 🎙️
