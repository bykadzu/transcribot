# Animation Alpha Parameter Fix

## Issue
When changing AI provider settings, the app was crashing with:
```
ValueError: ['alpha'] are not supported arguments. Look at the documentation for supported arguments.
```

## Root Cause
The `fade_in()` animation function in `src/design_system/animations.py` was trying to use `widget.configure(alpha=1.0)`, but CustomTkinter widgets don't support the `alpha` parameter for opacity control.

## Solution
Removed the unsupported `alpha` parameter from the fade_in animation:
- Removed `widget.configure(alpha=1.0)` calls
- Simplified the animation to just handle timing and callbacks
- CustomTkinter doesn't support opacity animations natively, so the fade effect was already non-functional

## Files Changed
- `src/design_system/animations.py` - Removed alpha parameter usage

## Testing
1. Start the app
2. Go to Settings → AI Enhancement
3. Change the AI provider dropdown (OpenRouter, OpenAI, Anthropic, etc.)
4. Should work without errors now
5. Save an API key - should work without errors

## Note
The fade animation was already a placeholder since CustomTkinter doesn't support true opacity animations. The fix maintains the same visual behavior (instant appearance) but without the error.
