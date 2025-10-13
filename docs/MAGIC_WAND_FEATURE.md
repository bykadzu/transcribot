# ✨ Magic Wand Feature - AI Enhancement

## Overview

The Magic Wand feature uses AI to automatically enhance your transcriptions by fixing grammar, punctuation, capitalization, and writing issues while preserving the original meaning and content.

## Supported AI Providers

### 1. **OpenRouter** (Recommended for beginners)
- **What it is**: Unified API that gives access to multiple AI models
- **Models**: GPT-3.5, GPT-4, Claude, Gemini, and more
- **Cost**: Pay-as-you-go, typically $0.002-0.06 per 1K tokens
- **Setup**: Get API key from [openrouter.ai](https://openrouter.ai)
- **Best for**: Users who want access to multiple models with one API key

### 2. **OpenAI** (GPT-3.5, GPT-4)
- **What it is**: Direct access to OpenAI's GPT models
- **Models**: gpt-3.5-turbo, gpt-3.5-turbo-16k, gpt-4, gpt-4-32k
- **Cost**: ~$0.002 per 1K tokens (GPT-3.5), ~$0.03-0.06 per 1K tokens (GPT-4)
- **Setup**: Get API key from [platform.openai.com](https://platform.openai.com)
- **Best for**: Users who want the latest GPT models

### 3. **Anthropic Claude**
- **What it is**: Claude AI models with very large context windows
- **Models**: Claude 2, Claude 3 (Haiku, Sonnet, Opus)
- **Cost**: Varies by model
- **Setup**: Get API key from [console.anthropic.com](https://console.anthropic.com)
- **Best for**: Very long transcriptions (100k+ tokens)

### 4. **Google Gemini**
- **What it is**: Google's latest AI models
- **Models**: Gemini Pro, Gemini Ultra
- **Cost**: Free tier available, then pay-as-you-go
- **Setup**: Get API key from [ai.google.dev](https://ai.google.dev)
- **Best for**: Users who want Google's AI with generous free tier

### 5. **LM Studio** (Local, Privacy-First)
- **What it is**: Run AI models locally on your computer
- **Models**: Any model compatible with LM Studio
- **Cost**: Free (uses your computer's resources)
- **Setup**: Install [LM Studio](https://lmstudio.ai), load a model, start server
- **Best for**: Maximum privacy, no internet required, no API costs

## How to Use

### Step 1: Configure API Key

1. Open **Settings** panel
2. Scroll to **✨ AI Enhancement (Magic Wand)** section
3. Select your preferred **AI Provider**
4. Enter your **API Key** for that provider
5. Click **Save**

### Step 2: Enhance Transcription

1. Record or import audio and transcribe it
2. Review the transcription
3. Click the **✨ Magic Wand** button
4. Wait for AI to process (usually 5-30 seconds)
5. Review the enhanced transcription

### Step 3: Compare and Export

- The enhanced text replaces the original in the transcription box
- Copy to clipboard or export as usual
- The enhancement is automatically saved to history

## What the Magic Wand Does

### ✅ It WILL:
- Fix grammar mistakes
- Correct punctuation
- Fix capitalization
- Improve sentence structure
- Fix obvious transcription errors (misheard words)
- Maintain paragraph breaks

### ❌ It will NOT:
- Add or remove information
- Change the meaning
- Alter technical terms or jargon
- Change the tone significantly
- Add commentary or explanations

## Tips for Best Results

### 1. **Choose the Right Provider**
- **Quick edits**: OpenRouter with GPT-3.5 (fast, cheap)
- **High quality**: OpenAI GPT-4 or Claude 3 Opus (slower, more expensive)
- **Long transcriptions**: Anthropic Claude (100k context)
- **Privacy-focused**: LM Studio (local, free)

### 2. **Token Usage**
- Tokens ≈ words × 1.3 (rough estimate)
- 1,000 words ≈ 1,300 tokens
- Check your provider's pricing per 1K tokens
- Example: 5,000-word transcription with GPT-3.5 ≈ $0.01-0.02

### 3. **Handling Long Transcriptions**
- The app automatically chunks text if it exceeds model limits
- Claude can handle very long texts in one go (100k tokens)
- For other providers, long texts are split into paragraphs

### 4. **Error Handling**
If you see an error:
- **"No API key configured"**: Add your API key in Settings
- **"Rate limit exceeded"**: Wait a minute and try again
- **"Invalid API key"**: Check your API key is correct
- **"Insufficient credits"**: Add credits to your provider account
- **"Model not found"**: You may not have access to that model

## LM Studio Setup (Local AI)

### Installation
1. Download [LM Studio](https://lmstudio.ai)
2. Install and open LM Studio
3. Download a model (recommended: Mistral 7B or Llama 2 7B)
4. Click "Start Server" in LM Studio
5. Default endpoint: `http://localhost:1234/v1/chat/completions`

### Configuration in WisperFlow
1. Go to Settings > AI Enhancement
2. Select **lmstudio** as provider
3. Verify endpoint is `http://localhost:1234/v1/chat/completions`
4. No API key needed (leave as "not-needed")
5. Click Save

### Advantages
- ✅ Completely private (no data sent to cloud)
- ✅ No API costs
- ✅ Works offline
- ✅ No rate limits

### Disadvantages
- ❌ Requires powerful computer (8GB+ RAM recommended)
- ❌ Slower than cloud APIs
- ❌ Quality depends on local model size

## Privacy Considerations

### Cloud Providers (OpenRouter, OpenAI, Anthropic, Google)
- Your transcription text is sent to their servers for processing
- API keys are stored locally in your settings file
- Providers may log requests for abuse prevention
- Check each provider's privacy policy

### Local Provider (LM Studio)
- Everything runs on your computer
- No data sent to internet
- Maximum privacy
- Recommended for sensitive content

## Troubleshooting

### Magic Wand button is disabled
- Make sure you have a transcription loaded
- Check that you're not currently recording

### "Could not connect" error
- Check your internet connection (for cloud providers)
- For LM Studio: Make sure the server is running

### Enhancement takes too long
- Long transcriptions take more time
- Try a faster model (GPT-3.5 instead of GPT-4)
- Consider using Claude for very long texts

### Poor quality results
- Try a more capable model (GPT-4, Claude 3 Opus)
- Check that your transcription is in the correct language
- Some models work better with certain content types

## Future Features

Coming soon:
- **Summarization**: Generate summaries of long transcriptions
- **Translation**: Translate transcriptions to other languages
- **Custom Prompts**: Define your own enhancement instructions
- **Batch Processing**: Enhance multiple transcriptions at once
- **Comparison View**: See before/after side-by-side

## API Key Security

- API keys are stored in `data/settings.json`
- File is local to your computer
- Never share your settings file
- Treat API keys like passwords
- Regenerate keys if compromised

## Cost Estimation

### Example: 5,000-word transcription (~6,500 tokens)

| Provider | Model | Cost | Speed |
|----------|-------|------|-------|
| OpenRouter | GPT-3.5 | ~$0.01 | Fast |
| OpenRouter | GPT-4 | ~$0.20 | Slow |
| OpenAI | GPT-3.5 | ~$0.01 | Fast |
| OpenAI | GPT-4 | ~$0.20 | Slow |
| Anthropic | Claude 2 | ~$0.08 | Medium |
| Google | Gemini Pro | Free tier | Fast |
| LM Studio | Local | $0 | Medium |

*Prices are approximate and subject to change*

## Support

For issues or questions:
1. Check this documentation
2. Review error messages carefully
3. Check provider status pages
4. Verify API key is valid
5. Try a different provider

## Credits

This feature integrates with:
- [OpenRouter](https://openrouter.ai)
- [OpenAI](https://openai.com)
- [Anthropic](https://anthropic.com)
- [Google AI](https://ai.google.dev)
- [LM Studio](https://lmstudio.ai)

All trademarks belong to their respective owners.
