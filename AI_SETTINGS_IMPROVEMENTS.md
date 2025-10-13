# AI Settings & History Filter Improvements

## Summary
Fixed two key UX issues in WisperFlow:
1. **AI Model Selection**: All providers now show model selection dropdowns with updated 2025 models
2. **History Filters**: Removed confusing date range filters, keeping only the essential sorting options

## Changes Made

### 1. AI Provider Manager (`src/ai_provider_manager.py`)

#### Updated Model Lists (2025)

**OpenRouter**
- Default: `openai/gpt-4o-mini`
- Available models:
  - OpenAI: gpt-4o-mini, gpt-4o, gpt-4.1, gpt-4.1-mini
  - Anthropic: claude-opus-4.1, claude-sonnet-4.5, claude-sonnet-4, claude-haiku-3.5
  - Google: gemini-2.5-pro, gemini-2.5-flash
  - Meta: llama-4-maverick:free, llama-3.3-70b-instruct
  - Qwen: qwen-2.5-72b-instruct

**OpenAI**
- Default: `gpt-4o-mini`
- Available models: gpt-4o-mini, gpt-4o, gpt-4.1, gpt-4.1-mini, gpt-4.1-nano, gpt-4-turbo, gpt-3.5-turbo

**Anthropic Claude**
- Default: `claude-sonnet-4`
- Available models: claude-opus-4.1, claude-sonnet-4.5, claude-sonnet-4, claude-haiku-3.5, claude-haiku-3

**Google Gemini**
- Default: `gemini-2.5-pro`
- Available models: gemini-2.5-pro, gemini-2.5-flash, gemini-1.5-pro, gemini-1.5-flash

**LM Studio (Local)**
- Default: `local-model`
- Models populated dynamically based on local installation

### 2. Settings Manager (`src/settings_manager.py`)

Updated default model selections to match the latest 2025 models:
- OpenRouter: `openai/gpt-4o-mini` (was gpt-3.5-turbo)
- OpenAI: `gpt-4o-mini` (was gpt-3.5-turbo)
- Anthropic: `claude-sonnet-4` (was claude-2)
- Google: `gemini-2.5-pro` (was gemini-pro)

### 3. Main UI (`src/main.py`)

#### Removed Date Range Filters
- Removed "From:" date input field
- Removed "To:" date input field
- Removed date parsing logic in `refresh_history()`
- Updated `clear_history_filters()` to not reference date fields

#### Kept Essential Filters
- ✅ Search by text content
- ✅ Filter by language
- ✅ Filter by duration
- ✅ Sort options (Newest First, Oldest First, Longest First, Shortest First, A-Z, Z-A)

## Benefits

### AI Settings
1. **Clear Model Selection**: Users can now see and select specific models for OpenRouter (and all other providers)
2. **Up-to-Date Models**: All model lists reflect the latest available models as of 2025
3. **Better Defaults**: Default models are now the most cost-effective and capable options (e.g., gpt-4o-mini instead of gpt-3.5-turbo)

### History Filters
1. **Simplified UX**: Removed confusing date range inputs that users didn't need
2. **Cleaner Interface**: Less visual clutter in the history panel
3. **Maintained Functionality**: Sorting by newest/oldest still works perfectly
4. **Better Performance**: Less filter logic to process

## Testing Recommendations

1. **AI Settings**
   - Open Settings → AI Enhancement
   - Select each provider (OpenRouter, OpenAI, Anthropic, Google, LM Studio)
   - Verify that model dropdown appears for each provider
   - Verify that model list shows current 2025 models
   - Test API key validation with each provider

2. **History Filters**
   - Create some test transcriptions
   - Open History panel
   - Verify date range inputs are gone
   - Test search functionality
   - Test language filter
   - Test duration filter
   - Test all sort options (Newest First, Oldest First, etc.)
   - Test "Clear Filters" button

## Notes

- The history manager still supports date filtering in the backend (`search_entries()` method), but the UI no longer exposes it
- If date filtering is needed in the future, it can be re-added with a better UX (e.g., calendar picker instead of text input)
- Model lists can be easily updated as new models are released by editing the `PROVIDERS` dict in `ai_provider_manager.py`
