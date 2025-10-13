# ✨ Magic Wand - Future Enhancements

## Priority Enhancements

### 1. Model Selection in UI (HIGH PRIORITY)

**Current State:**
- Models are configured in settings but not selectable in UI
- Default models are used per provider
- Users can't easily switch between models

**Proposed Enhancement:**
Add a model dropdown in the AI Enhancement settings section for each provider.

**Implementation:**
```python
# In Settings Panel - AI Enhancement Section

# OpenRouter Model Selection
openrouter_model_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
openrouter_model_frame.pack(fill="x", padx=20, pady=8)

ctk.CTkLabel(openrouter_model_frame, text="Model:", width=150).pack(side="left")
self.openrouter_model_combo = ModernComboBox(
    openrouter_model_frame,
    values=[
        "openai/gpt-3.5-turbo (Fast, Cheap)",
        "openai/gpt-4 (High Quality)",
        "anthropic/claude-2 (Large Context)",
        "anthropic/claude-3-opus (Best Quality)",
        "google/gemini-pro (Free Tier)"
    ],
    width=300,
    command=self.on_openrouter_model_change
)
self.openrouter_model_combo.set(
    self.settings_manager.get_setting("ai_openrouter_model", "openai/gpt-3.5-turbo")
)
self.openrouter_model_combo.pack(side="left", padx=10)
```

**Benefits:**
- Users can easily switch between models
- Clear indication of model characteristics (speed, cost, quality)
- Better user experience
- More control over AI enhancement

**Estimated Effort:** 2-3 hours
- Add model dropdowns for each provider
- Add callback methods
- Update settings on change
- Test with different models

---

### 2. Undo/Redo for AI Enhancement (MEDIUM PRIORITY)

**Current State:**
- Original text is lost after enhancement
- No way to revert to original
- Users must copy text before enhancing

**Proposed Enhancement:**
Store original text and allow undo.

**Implementation:**
```python
# Add undo button after enhancement
if hasattr(self, 'original_transcription'):
    self.undo_enhancement_button.configure(state="normal")

def undo_enhancement(self):
    """Undo AI enhancement and restore original text"""
    if hasattr(self, 'original_transcription'):
        self.current_transcription = self.original_transcription
        self.transcription_text.configure(state="normal")
        self.transcription_text.delete("1.0", "end")
        self.transcription_text.insert("1.0", self.current_transcription)
        self.transcription_text.configure(state="disabled")
        self.update_word_count()
        self.show_action_feedback("✓ Enhancement undone", "#4ade80")
```

**Benefits:**
- Safety net for users
- Can compare before/after
- Better user confidence

**Estimated Effort:** 1-2 hours

---

### 3. Before/After Comparison View (MEDIUM PRIORITY)

**Current State:**
- Can't see original and enhanced side-by-side
- Hard to evaluate enhancement quality

**Proposed Enhancement:**
Show split view with original and enhanced text.

**UI Mockup:**
```
┌─────────────────────────────────────────────────────┐
│  Original                    Enhanced                │
├──────────────────────────┬──────────────────────────┤
│ this is a test it has    │ This is a test. It has   │
│ some grammar issues and  │ some grammar issues and  │
│ missing punctuation      │ missing punctuation.     │
│                          │                          │
│                          │                          │
└──────────────────────────┴──────────────────────────┘
   [Keep Original]  [Use Enhanced]  [Edit Both]
```

**Benefits:**
- Easy quality evaluation
- Educational (see what changed)
- Better decision making

**Estimated Effort:** 3-4 hours

---

### 4. Custom Prompts (LOW PRIORITY)

**Current State:**
- Fixed prompt for grammar correction
- Can't customize enhancement style

**Proposed Enhancement:**
Allow users to define custom prompts.

**Examples:**
- "Make this more formal"
- "Simplify for a general audience"
- "Add technical details"
- "Make it more concise"

**Implementation:**
```python
# In Settings
custom_prompts = {
    "Grammar Fix": "Fix grammar and punctuation...",
    "Formalize": "Make this text more formal...",
    "Simplify": "Simplify this text...",
    "Summarize": "Summarize this text..."
}

# In UI
prompt_dropdown = ModernComboBox(
    frame,
    values=list(custom_prompts.keys()),
    command=self.on_prompt_change
)
```

**Benefits:**
- More versatile tool
- Different use cases
- User creativity

**Estimated Effort:** 4-5 hours

---

### 5. Batch Enhancement (LOW PRIORITY)

**Current State:**
- Can only enhance one transcription at a time
- Manual process for multiple files

**Proposed Enhancement:**
Enhance multiple transcriptions from history at once.

**UI:**
```
┌─────────────────────────────────────────────────────┐
│  Batch AI Enhancement                               │
│                                                     │
│  ☑ Transcription 1 (2024-01-15)                    │
│  ☑ Transcription 2 (2024-01-14)                    │
│  ☐ Transcription 3 (2024-01-13)                    │
│  ☑ Transcription 4 (2024-01-12)                    │
│                                                     │
│  [Select All] [Deselect All]                       │
│                                                     │
│  Progress: 2/3 complete                            │
│  [Start Batch Enhancement]                         │
└─────────────────────────────────────────────────────┘
```

**Benefits:**
- Time saving
- Bulk processing
- Consistent enhancement

**Estimated Effort:** 5-6 hours

---

### 6. Streaming Responses (LOW PRIORITY)

**Current State:**
- Waits for complete response
- No progress indication for long texts

**Proposed Enhancement:**
Show text as it's being generated.

**Benefits:**
- Better UX for long texts
- Feels faster
- Can cancel mid-generation

**Estimated Effort:** 6-8 hours (complex)

---

### 7. Cost Tracking Dashboard (LOW PRIORITY)

**Current State:**
- Token usage shown per request
- No cumulative tracking
- No cost estimates

**Proposed Enhancement:**
Track total usage and costs.

**UI:**
```
┌─────────────────────────────────────────────────────┐
│  AI Usage Statistics                                │
│                                                     │
│  This Month:                                        │
│  • Total Enhancements: 47                          │
│  • Total Tokens: 125,430                           │
│  • Estimated Cost: $2.15                           │
│                                                     │
│  By Provider:                                       │
│  • OpenRouter: $1.80 (38 requests)                 │
│  • OpenAI: $0.35 (9 requests)                      │
│  • LM Studio: $0.00 (12 requests)                  │
│                                                     │
│  [View Details] [Reset Stats]                      │
└─────────────────────────────────────────────────────┘
```

**Benefits:**
- Budget awareness
- Usage insights
- Cost optimization

**Estimated Effort:** 4-5 hours

---

### 8. Summarization Feature (MEDIUM PRIORITY)

**Current State:**
- Only grammar correction available
- Long transcriptions stay long

**Proposed Enhancement:**
Add summarization option.

**UI:**
```
[✨ Magic Wand ▼]
  ├─ Fix Grammar
  ├─ Summarize (Brief)
  ├─ Summarize (Detailed)
  └─ Key Points Only
```

**Benefits:**
- Quick overview of long transcriptions
- Multiple summary styles
- Time saving

**Estimated Effort:** 3-4 hours

---

### 9. Translation Feature (MEDIUM PRIORITY)

**Current State:**
- No translation capability
- Manual copy/paste to translator

**Proposed Enhancement:**
Translate transcriptions to other languages.

**UI:**
```
[🌐 Translate ▼]
  ├─ Spanish
  ├─ French
  ├─ German
  ├─ Chinese
  └─ More...
```

**Benefits:**
- Multilingual support
- Integrated workflow
- High-quality AI translation

**Estimated Effort:** 3-4 hours

---

### 10. API Key Validation on Save (LOW PRIORITY)

**Current State:**
- API keys saved without validation
- Errors only appear when using feature

**Proposed Enhancement:**
Test API key when saving.

**UI:**
```
API Key: [••••••••••••••••••] [Save] [Test]
Status: ✓ Valid | ✗ Invalid | ⏳ Testing...
```

**Benefits:**
- Immediate feedback
- Catch errors early
- Better UX

**Estimated Effort:** 2-3 hours

---

## Implementation Priority

### Phase 1 (Next Release)
1. **Model Selection in UI** - Most requested, easy to implement
2. **Undo/Redo** - Safety feature, builds confidence
3. **API Key Validation** - Better UX, prevents errors

### Phase 2 (Future Release)
4. **Before/After Comparison** - Quality evaluation
5. **Summarization** - New use case
6. **Translation** - New use case

### Phase 3 (Advanced Features)
7. **Custom Prompts** - Power user feature
8. **Batch Enhancement** - Efficiency feature
9. **Cost Tracking** - Budget management
10. **Streaming** - Technical enhancement

---

## User Feedback Needed

Before implementing, gather feedback on:
- Which features are most valuable?
- What's the priority order?
- Any other enhancement ideas?
- Pain points with current implementation?

---

## Technical Considerations

### Model Selection
- Need to handle different model naming conventions per provider
- Some models require special access (GPT-4, Claude 3 Opus)
- Model availability changes over time
- Need to handle "model not found" errors gracefully

### Performance
- Streaming requires SSE parsing (complex)
- Batch processing needs queue management
- Cost tracking needs persistent storage

### UI/UX
- Don't overcomplicate the interface
- Keep one-click simplicity
- Advanced features should be optional
- Maintain current ease of use

---

## Notes

- All enhancements should maintain backward compatibility
- Settings should have sensible defaults
- Documentation must be updated for each feature
- Tests should be added for new functionality

---

**Last Updated:** January 2025
**Status:** Planning Phase
**Next Review:** After initial user feedback
