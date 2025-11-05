# Soviet-Style Nixie Clock Display

## Project Overview

This project is a **Soviet retro-futuristic Nixie tube clock display** designed for a Raspberry Pi with a 7" touchscreen. It combines authentic Soviet aesthetics with modern CRT-style visual effects, creating an immersive "USSR's vision of the digital future" experience.

## Project Goals

The primary goals of this project were:

1. **Authentic Soviet Aesthetic**: Create a convincing Soviet-era digital display using:
   - Russian language for all text (months, days, error messages)
   - Orange/amber Nixie tube glow (simulating actual Nixie tubes)
   - Industrial color scheme with USSR red accents
   - Cyrillic typography

2. **Realistic CRT Display Effects**: Simulate an authentic cathode ray tube (CRT) monitor with:
   - Moving scan line that cleans the screen
   - Horizontal scan line darkening
   - CRT phosphor persistence effects
   - Neutral dark grey background (not green-tinted)
   - Scan line glitch artifacts

3. **Visual Interest Through Variation**: Make the display more realistic by adding:
   - Per-tube brightness variation (±15% to simulate aging/manufacturing differences)
   - Random hue shifts per tube
   - Varied startup brightness (some tubes dimmer than others)
   - Electrical pulsing/glow variation

4. **Glitch Effects**: Add Soviet-era "failing equipment" authenticity with:
   - Character flickering
   - Ghost digits
   - VHS tracking errors
   - Screen shake
   - Screen tearing
   - TV static (with fade-out)
   - Random Russian error messages
   - Background color shifts

5. **Live Weather Integration**: Display real-time Portland, OR weather with:
   - Unicode weather symbols (☀☁☂❄⚡≋)
   - Temperature in Celsius
   - Nixie tube styling for weather display
   - Automatic updates every 10 minutes

6. **Background Color Refinement**: Achieve a perfectly neutral dark grey background by:
   - Eliminating green tint that was accumulating
   - Balancing RGB subtraction and addition
   - Making green HUD elements "pop" against dark background

## Key Technical Decisions

### Background Color Balance

We went through several iterations to achieve the perfect neutral grey background:

1. **BACKGROUND_COLOR**: Changed from `(15, 20, 18)` to `(17, 17, 17)` - perfectly neutral
2. **Background gradient**: Changed from unbalanced `(+10, +15, +12)` to balanced `(+12, +12, +12)`
3. **Phosphor restoration**: Reduced from `(2, 6, 3)` → `(1, 2, 1)` → `(0, 1, 1)` → `(1, 1, 1)` → `(0, 0, 0)` to prevent green accumulation
4. **Aggressive cleaning**: Changed from unbalanced `(18, 15, 16)` to balanced `(17, 17, 17)` to prevent color bias

**Why this matters**: The scan line cleaning process uses `BLEND_RGB_SUB` and `BLEND_RGB_ADD`. Any imbalance in RGB values causes color accumulation over time. We needed perfectly balanced values to maintain a neutral grey background.

### Scan Line Brightness

The moving scan line has three rendering passes:

1. **Aggressive cleaning** (pass 1): Removes color from background using balanced subtraction
2. **Phosphor restoration** (pass 2): Adds minimal glow (currently disabled at `0,0,0`)
3. **Visible scan line** (pass 3): Bright green line that's visually distinct

We increased the scan line brightness from `(30-40, 90-110, 55-70)` to `(40-60, 130-150, 80-100)` to make it more visible as it moves down the screen.

### Tube Brightness Variation

We implemented multiple levels of brightness variation for realism:

- **Per-tube color variation**: `±15%` brightness (was `±8%`)
- **Per-tube hue shift**: `±15` (was `±10`)
- **Startup brightness distribution**:
  - 50% normal brightness (0.8-1.0)
  - 30% moderately dim (0.5-0.8)
  - 15% quite dim (0.3-0.5)
  - 5% very dim (0.2-0.3)

This creates visual interest and simulates manufacturing variations and tube aging.

### Glitch Effect Management

Glitch effects are split into two categories:

1. **Character-level glitches** (0.5% chance per frame):
   - Flicker (most common)
   - Ghost digits (less common)

2. **Screen-wide glitches** (0.1% chance per frame - 5x less frequent):
   - Static (with fade-out)
   - VHS tracking errors
   - Russian error messages
   - Screen shake
   - Screen tear
   - Background color shift

**Disabled effects**:
- Chromatic aberration (uses `BLEND_ADD`, causes accumulation)
- Bloom (was getting stuck)
- Desaturate (was getting stuck with light background)

All bright screen-wide effects now have fade-out to prevent lingering.

## File Structure

```
russian_nixie_clock.py          # Main application (single file, ~1200 lines)
NIXIE_CLOCK_README.md          # This file
```

## Technical Requirements

### Hardware
- Raspberry Pi (tested on Pi 4)
- 7" touchscreen (800x480 or 1024x600)
- Network connection (for weather data)

### Software Dependencies
```bash
pip install pygame requests
```

### System Fonts
The application uses these system fonts (with fallbacks):
- **Time**: Courier New (bold, monospace)
- **Date**: Courier New (bold)
- **Weather**: Noto Sans, Symbola, DejaVu Sans (for Unicode weather symbols)
- **Labels**: Courier New (small)

## Running the Application

### On Raspberry Pi
```bash
DISPLAY=:0 python3 ~/russian_nixie_clock.py &
```

### On Desktop (for testing)
```bash
python3 russian_nixie_clock.py
```

Press ESC or click the X to exit.

## Key Classes and Functions

### Classes

1. **`WeatherData`**: Manages weather fetching from wttr.in
   - Fetches weather every 10 minutes
   - Uses threading to avoid blocking
   - Provides weather symbols based on conditions
   - Debug logging to `/tmp/weather_debug.txt`

2. **`GlitchEffect`**: Manages all visual glitch effects
   - Tracks glitch state and timers
   - Handles fade-out for bright effects
   - Manages scan line position and artifacts
   - Prevents effect accumulation

3. **`NixieTube`**: Individual Nixie tube display
   - Per-tube brightness variation
   - Transition animations between characters
   - Glass tube envelope rendering
   - Glow effects and pulsing
   - Stuck digit and dimming glitches

### Key Functions

- **`draw_scan_lines()`**: Three-pass scan line rendering (clean, restore, visible line)
- **`draw_weather_nixie()`**: Weather display with Nixie tube styling
- **`draw_data_stream()`**: Soviet-style system metrics (CPU, MEM, SYS)
- **`draw_bar_graph()`**: Animated bar graphs for signal/power
- **`draw_error_message()`**: Random Russian error messages
- **`draw_static()`**: TV static with fade-out
- **`draw_vhs_tracking()`**: VHS tracking errors
- **`draw_screen_tear()`**: Vertical screen tearing

## Color Palette

```python
BACKGROUND_COLOR = (17, 17, 17)      # Neutral dark grey
NIXIE_ORANGE = (255, 140, 0)         # Main Nixie tube color
NIXIE_GLOW = (255, 180, 60)          # Nixie tube glow
USSR_RED = (204, 0, 0)               # Soviet red accents
PHOSPHOR_GREEN = (0, 255, 100)       # CRT green HUD elements
PHOSPHOR_DIM = (0, 180, 70)          # Dimmer green text
METAL_GRAY = (120, 125, 122)         # Metal panel text
```

## Display Layout

```
┌─────────────────────────────────────────────┐
│ СИС: 45%              СИГНАЛ: [████████░░] │  ← Top bar
│ ЦПУ: 72%              ЭНЕРГИЯ: [████████░░] │
│ ПАМ: 58%                                    │
│                                             │
│              ☂ 8°C                          │  ← Weather
│                                             │
│            [1][2][:][3][4]                  │  ← Time (HH:MM)
│              Nixie tubes                    │
│                                             │
│     [5] [НОЯБРЯ] [2][0][2][5]               │  ← Date
│         ВТОРНИК                             │    (Russian)
│                                             │
│ № 2025-11-СЧС-001      СДЕЛАНО В СССР      │  ← Serial/USSR
└─────────────────────────────────────────────┘
```

## Session History / Development Log

### Session 1-3: Initial Development
- Created Soviet Nixie tube clock with Russian text
- Implemented weather fetching from wttr.in
- Added CRT scan line effects
- Implemented various glitch effects

### Session 4: Background Color Refinement
**Problem**: Background had green tint that accumulated over time

**Investigation**:
1. Scan line cleaning was subtracting `(18, 15, 16)` - unbalanced!
2. Phosphor restoration was adding `(2, 6, 3)` - more green!
3. Background gradient was adding `(+10, +15, +12)` - more green!
4. Base background was `(15, 20, 18)` - more green!

**Solutions Applied**:
1. Changed `BACKGROUND_COLOR` to `(17, 17, 17)` (neutral)
2. Changed gradient to `(+12, +12, +12)` (balanced)
3. Changed aggressive cleaning to `(17, 17, 17)` (balanced)
4. Reduced phosphor restoration progressively to `(0, 0, 0)` (disabled)

**Result**: Perfectly neutral dark grey background, green HUD elements now "pop"

### Session 4: Scan Line Visibility Enhancement
**Problem**: Scan line was hard to see

**Solution**:
- Increased RGB values: `(30-40, 90-110, 55-70)` → `(50-60, 130-150, 80-100)`
- Increased alpha: `40-50` → `70-80`
- Increased line thickness: `3-4` → `4` pixels

**Result**: Scan line is now clearly visible as it moves down screen

### Session 4: Tube Brightness Variation
**Problem**: All tubes looked too similar, lacked visual interest

**Solutions**:
1. Increased color variation: `±8%` → `±15%`
2. Increased hue shift: `±10` → `±15`
3. Changed brightness distribution to be more varied (50/30/15/5 split)

**Result**: Much more visual interest, tubes look individually aged

## Weather Data Source

**API**: wttr.in (free, no API key required)
**Location**: Portland, Oregon
**Format**: JSON (`https://wttr.in/Portland,Oregon?format=j1`)
**Update Interval**: 10 minutes
**Fallback**: 8°C, cloudy (if API unavailable)

## Performance Characteristics

- **Frame rate**: 30 FPS (locked)
- **Scan line speed**: 2 pixels per frame
- **Full screen scan time**: ~8 seconds (480px screen)
- **Memory usage**: ~50-70 MB
- **CPU usage**: ~15-25% (Raspberry Pi 4)

## Known Issues / Future Enhancements

### Current Limitations
- Weather only updates every 10 minutes (API rate limit consideration)
- Hardcoded to Portland, Oregon (could add config file)
- Requires network connection for weather
- Some Unicode weather symbols may not render on all systems

### Potential Future Enhancements
1. Configuration file for location, colors, effect frequencies
2. Multiple display modes (24hr/12hr, °C/°F)
3. Alarm functionality
4. Sound effects (Soviet buzzer/beeps)
5. Touch screen controls
6. Additional weather data (humidity, pressure)
7. Moon phase display
8. Custom weather symbol graphics (instead of Unicode)

## Debugging Tips

### Weather Not Showing
Check `/tmp/weather_debug.txt` for weather fetch status:
```bash
tail -f /tmp/weather_debug.txt
```

### Display Issues
- Ensure DISPLAY variable is set: `export DISPLAY=:0`
- Check if X server is running: `ps aux | grep X`
- Test with `xrandr` to verify display resolution

### Performance Issues
- Lower FPS: Change `FPS = 30` to `FPS = 20`
- Reduce glitch frequency: Lower the random chance values
- Disable weather: Comment out weather fetching code

## Code Style Notes

- **Russian strings**: All user-facing text is in Cyrillic
- **Color values**: RGB tuples, no alpha unless needed
- **Comments**: Explain the "why", not the "what"
- **Constants**: UPPERCASE_WITH_UNDERSCORES
- **Classes**: PascalCase
- **Functions**: snake_case

## Credits

**Developed by**: Jay Fielding
**Organization**: Leatherman Tool Group, Inc.
**Inspiration**: Soviet-era industrial design, Nixie tubes, CRT monitors
**Libraries**: pygame, requests

## License

Proprietary - Leatherman Tool Group, Inc.

---

## Quick Reference for Next Session

### Most Important Values (for tweaking)

**Background colors**:
```python
BACKGROUND_COLOR = (17, 17, 17)  # Line 31
gradient: (+12, +12, +12)        # Lines 1070-1072
aggressive_clean: (17, 17, 17)   # Line 332
phosphor_restore: (0, 0, 0)      # Line 339
```

**Scan line brightness**:
```python
# Lines 346-350
(50, 140, 90, 80)   # Bright green CRT glow
(60, 150, 100, 75)  # Very bright green scan
(40, 130, 80, 70)   # Medium green
```

**Tube variation**:
```python
color_variation = (0.85, 1.15)   # Line 202
hue_shift = (-15, 15)            # Line 203
base_brightness ranges           # Lines 211-218
```

**Glitch frequencies**:
```python
Character glitches: 0.005 (0.5%) # Line 210
Screen glitches: 0.001 (0.1%)    # Line 219
```

### Common Commands

**Deploy to Pi**:
```bash
scp russian_nixie_clock.py jay@169.254.93.107:~/
ssh jay@169.254.93.107 "pkill -9 python3; sleep 1; DISPLAY=:0 python3 ~/russian_nixie_clock.py &"
```

**Check weather debug**:
```bash
ssh jay@169.254.93.107 "tail -20 /tmp/weather_debug.txt"
```

**Kill running instance**:
```bash
ssh jay@169.254.93.107 "pkill -9 python3"
```

---

**Last Updated**: November 5, 2025
**Session**: 4
**Status**: Working - neutral grey background achieved ✓
