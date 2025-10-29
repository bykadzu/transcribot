# Context Mode System for Domain-Specific Transcription

## Problem Statement

Speech-to-text transcription often misinterprets domain-specific terminology, technical jargon, and specialized vocabulary. This leads to errors that require manual correction, particularly problematic in specialized fields.

### Example Issues
- **Developer:** "super bass" → should be "supabase"
- **Developer:** "kubernetes" → transcribed as "couber netes"
- **Developer:** "async await" → transcribed as "a sync a weight"
- **Medical:** Complex medication names and anatomical terms
- **Legal:** Latin phrases and case law references

## Proposed Solution

### Architecture Overview

A three-tiered correction system that combines speed and accuracy:

1. **Context Mode Selection** - User selects their domain
2. **Dictionary-Based Correction** - Fast, local replacements
3. **AI Post-Processing** - Smart, contextual corrections (optional)

### 1. Context Modes

Predefined modes with specialized vocabularies:

- **General** - Everyday language, no specialized terms
- **Developer/Tech** - Programming languages, frameworks, technical terms
- **Medical** - Medications, procedures, anatomy
- **Legal** - Legal terminology, Latin phrases
- **Business** - Corporate jargon, financial terms
- **Custom** - User-defined dictionaries and rules

### 2. Mode-Specific Dictionaries

Each mode maintains its own dictionary section:

```json
{
  "general": {
    "replacements": {...}
  },
  "developer": {
    "replacements": {
      "super bass": "supabase",
      "postgres sequel": "postgresql",
      "kubernetes": "kubernetes",
      "docker": "Docker"
    }
  },
  "medical": {
    "replacements": {...}
  }
}
```

### 3. AI Post-Processing Layer

**Trigger Conditions:**
- Text length > configurable threshold (e.g., 50 characters)
- User has enabled AI corrections
- Handles complex, contextual corrections that simple replacement can't fix

**Implementation:**
```
1. User completes transcription
2. Apply dictionary corrections (fast, local)
3. If length > threshold AND AI enabled:
   - Send to AI with context prompt
   - Prompt: "This is [MODE] dictation. Fix transcription errors
             for [domain-specific terms] while preserving meaning"
   - Return corrected text
4. Insert final text
```

### 4. UI/UX Design

#### Mode Selector
- Dropdown in main UI or settings
- Quick-switch keyboard shortcut (e.g., Ctrl+Shift+M)
- Visual indicator in system tray icon (color coding?)
- Persistent mode selection (remembered between sessions)

#### Visual Feedback
- Toast notification showing corrections made
  - Example: "✓ Applied Developer mode corrections (3 fixes)"
- Optional before/after comparison dialog
- Mode indicator in recording overlay

#### Settings Panel
```
Context Mode Settings:
├─ Active Mode: [Developer ▼]
├─ AI Post-Processing: [✓] Enabled
├─ AI Threshold: [50] characters
├─ Show Corrections: [✓] Display toast
├─ Cost Awareness: Show AI usage
└─ Custom Dictionaries: [Manage...]
```

## Implementation Phases

### Phase 1: Foundation (MVP)
- Add mode selection dropdown to UI
- Extend dictionary system to support mode-specific sections
- Load appropriate dictionary based on active mode
- Persist mode selection in settings

### Phase 2: AI Integration
- Add AI post-processing toggle
- Implement length threshold check
- Create mode-specific AI prompts
- Add before/after preview (optional)

### Phase 3: Polish
- Visual mode indicators
- Usage statistics (corrections made, AI calls)
- Cost tracking for AI corrections
- Custom dictionary editor UI

### Phase 4: Advanced
- Auto-mode detection (analyze text to guess domain)
- Learning system (remember user corrections)
- Shared community dictionaries
- Multi-mode support (e.g., "developer + business")

## Technical Considerations

### Existing Infrastructure
- ✓ Dictionary system already exists (`src/dictionary_manager.py`)
- ✓ AI provider manager available (`src/ai_provider_manager.py`)
- ✓ Settings persistence working (`src/settings_manager.py`)

### New Components Needed
- Mode manager module
- Mode-aware dictionary loader
- AI correction pipeline
- UI mode selector widget

### Performance
- Dictionary corrections: < 10ms (negligible)
- AI corrections: 1-3 seconds (only for long text, optional)
- Caching: Cache common AI corrections

### Cost Management
- AI calls should be optional and configurable
- Show estimated cost before processing
- Batch corrections when possible
- Local-first approach (dictionary before AI)

## User Benefits

1. **Accuracy** - Domain-specific terms correctly transcribed
2. **Speed** - Fast dictionary corrections, optional AI for complex cases
3. **Flexibility** - Switch modes based on context
4. **Cost Control** - AI only when needed, transparent pricing
5. **Customization** - Build personal dictionaries over time

## Future Enhancements

- Voice-activated mode switching ("Switch to developer mode")
- Collaborative dictionaries (share with team)
- IDE integration (detect current project type)
- Confidence scoring (highlight uncertain corrections)
- A/B testing different correction strategies

## Notes

Created: 2025-10-29
Status: Proposed
Priority: High (solves major user pain point)
Dependencies: Existing dictionary and AI systems
Estimated Effort: 2-3 weeks for full implementation
