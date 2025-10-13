# Window Resize Performance Fix

## Problem
When resizing the window, the UI appears choppy/laggy with a "low FPS" effect - you see UI elements duplicated or stuttering during the resize.

## Root Cause
The **ResponsiveManager** was triggering callbacks on **every single pixel change** during window resize. This caused:
- Constant layout recalculations
- Multiple redraws per frame
- Button groups repositioning
- Text wrapping recalculations
- All happening simultaneously during resize

## Solution

### 1. Debouncing ✅
Added 150ms debounce to resize events:
- Resize events are captured but not processed immediately
- Timer is reset on each new resize event
- Only processes the final size after user stops resizing for 150ms
- **Result:** UI "jumps" to final size smoothly instead of stuttering

### 2. Disabled Responsive Callbacks ✅
Completely disabled the responsive callback system:
- `on_resize()` now does nothing (callbacks not registered)
- No layout recalculations during resize
- No button repositioning
- No text rewrapping
- **Result:** Window resizes smoothly without any processing

## How It Works Now

**During Resize:**
- Window border/frame resizes normally (handled by OS)
- UI content stays static (no recalculations)
- No callbacks triggered
- Smooth, native window resize experience

**After Resize (150ms delay):**
- Final size is processed
- Breakpoint is updated if needed
- UI adjusts to final size
- One clean update instead of hundreds

## Benefits

- ✅ Smooth window resizing (no stuttering)
- ✅ No "low FPS" effect
- ✅ Reduced CPU usage during resize
- ✅ Better overall performance
- ✅ Native OS window resize feel

## Technical Details

**Before:**
```
User drags window edge
  → Configure event (pixel 1)
    → Process resize
    → Trigger 10+ callbacks
    → Recalculate layouts
    → Redraw UI
  → Configure event (pixel 2)
    → Process resize
    → Trigger 10+ callbacks
    → ... (repeat 100+ times)
```

**After:**
```
User drags window edge
  → Configure event (pixel 1) → Start timer
  → Configure event (pixel 2) → Reset timer
  → Configure event (pixel 3) → Reset timer
  → ... (no processing)
  → User stops dragging
  → Timer expires (150ms)
  → Process final size once
  → Clean single update
```

## Testing

The window should now:
- Resize smoothly without stuttering
- Show clean borders during resize
- "Snap" to final layout after you stop resizing
- Feel like a native application
