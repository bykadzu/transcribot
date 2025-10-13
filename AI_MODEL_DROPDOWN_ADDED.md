# AI Model Dropdown Feature

## What Changed
Added a **second dropdown** in the AI Enhancement settings to let you choose the specific model for each provider.

## New UI Layout

```
✨ AI Enhancement (Magic Wand)

AI Provider: [openrouter ▼]
Model:       [openai/gpt-4o-mini ▼]

💡 Configure API keys below to enable AI-powered grammar and writing enhancement.

OpenRouter (Multi-model cloud API)
  API Key: [********************] [Save]

OpenAI (GPT-3.5, GPT-4)
  API Key: [                    ] [Save]

Anthropic (Claude)
  API Key: [                    ] [Save]

Google Gemini
  API Key: [                    ] [Save]

LM Studio (Local)
  Endpoint: [http://localhost:1234/v1/chat/completions] [Save]
```

## How It Works

1. **Select Provider**: Choose from OpenRouter, OpenAI, Anthropic, Google, or LM Studio
2. **Select Model**: The model dropdown automatically updates with available models for that provider
3. **Enter API Key**: Add your API key for the provider you want to use
4. **Save**: Click Save to store your settings

## Available Models by Provider

### OpenRouter (13 models)
- openai/gpt-4o-mini (default)
- openai/gpt-4o
- openai/gpt-4.1
- openai/gpt-4.1-mini
- anthropic/claude-opus-4.1
- anthropic/claude-sonnet-4.5
- anthropic/claude-sonnet-4
- anthropic/claude-haiku-3.5
- google/gemini-2.5-pro
- google/gemini-2.5-flash
- meta-llama/llama-4-maverick:free
- meta-llama/llama-3.3-70b-instruct
- qwen/qwen-2.5-72b-instruct

### OpenAI (7 models)
- gpt-4o-mini (default)
- gpt-4o
- gpt-4.1
- gpt-4.1-mini
- gpt-4.1-nano
- gpt-4-turbo
- gpt-3.5-turbo

### Anthropic Claude (5 models)
- claude-sonnet-4 (default)
- claude-opus-4.1
- claude-sonnet-4.5
- claude-haiku-3.5
- claude-haiku-3

### Google Gemini (4 models)
- gemini-2.5-pro (default)
- gemini-2.5-flash
- gemini-1.5-pro
- gemini-1.5-flash

### LM Studio (Local)
- local-model (dynamically populated)

## Features

✅ **Dynamic Model List**: Model dropdown updates automatically when you change providers
✅ **Remembers Selection**: Your model choice is saved per provider
✅ **Smart Defaults**: Each provider has a sensible default model
✅ **Visual Feedback**: Shows confirmation when you change settings
✅ **Wide Model Selection**: 350+ character width for long model names

## Files Changed
- `src/main.py` - Added model dropdown UI and logic
  - Added `ai_model_combo` dropdown widget
  - Added `update_ai_model_dropdown()` function
  - Added `on_ai_model_change()` function
  - Updated `on_ai_provider_change()` to refresh model list

## Testing

1. Start the app
2. Go to Settings → AI Enhancement
3. You should see TWO dropdowns now:
   - AI Provider dropdown (top)
   - Model dropdown (below it)
4. Change the provider → model list updates automatically
5. Select a model → it saves to settings
6. Change provider again → model list changes to that provider's models
7. Your selections are remembered when you restart the app

## Example Usage

**Scenario 1: Using OpenRouter with Claude**
1. AI Provider: openrouter
2. Model: anthropic/claude-sonnet-4.5
3. API Key: sk-or-xxxxx
4. Click Save

**Scenario 2: Using OpenAI directly**
1. AI Provider: openai
2. Model: gpt-4o
3. API Key: sk-xxxxx
4. Click Save

**Scenario 3: Using local LM Studio**
1. AI Provider: lmstudio
2. Model: local-model
3. Endpoint: http://localhost:1234/v1/chat/completions
4. Click Save (no API key needed)

Now you have full control over which AI model processes your transcriptions! 🎉
