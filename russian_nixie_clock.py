#!/usr/bin/env python3
"""
Soviet Retro-Futuristic Nixie Clock Display
USSR's vision of the digital future with glitch effects and industrial aesthetics
"""

import pygame
import sys
from datetime import datetime
import math
import random
import requests
import json
from threading import Thread
import time

# Initialize Pygame
pygame.init()

# Russian month and day names
RUSSIAN_MONTHS = [
    "ЯНВАРЯ", "ФЕВРАЛЯ", "МАРТА", "АПРЕЛЯ", "МАЯ", "ИЮНЯ",
    "ИЮЛЯ", "АВГУСТА", "СЕНТЯБРЯ", "ОКТЯБРЯ", "НОЯБРЯ", "ДЕКАБРЯ"
]

RUSSIAN_DAYS = [
    "ПОНЕДЕЛЬНИК", "ВТОРНИК", "СРЕДА", "ЧЕТВЕРГ", "ПЯТНИЦА", "СУББОТА", "ВОСКРЕСЕНЬЕ"
]

# Soviet Retro-Future Color Scheme
BACKGROUND_COLOR = (17, 17, 17)  # Neutral dark grey - no green tint
PANEL_DARK = (30, 35, 32)
PANEL_LIGHT = (45, 52, 48)
NIXIE_ORANGE = (255, 140, 0)
NIXIE_GLOW = (255, 180, 60)
NIXIE_BRIGHT = (255, 220, 150)
USSR_RED = (204, 0, 0)
SOVIET_GOLD = (255, 215, 0)
WARNING_YELLOW = (255, 220, 0)
PHOSPHOR_GREEN = (0, 255, 100)
PHOSPHOR_DIM = (0, 180, 70)
METAL_GRAY = (120, 125, 122)
RIVET_COLOR = (80, 82, 80)
TUBE_GLASS = (40, 35, 30, 180)

# Glitch colors
GLITCH_COLORS = [(255, 0, 100), (0, 255, 255), (255, 255, 0), (255, 100, 255)]

# Screen setup
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("СОВЕТСКИЙ ЦИФРОВОЙ ХРОНОМЕТР - Soviet Digital Chronometer")
WIDTH, HEIGHT = screen.get_size()

# Clock settings
clock = pygame.time.Clock()
FPS = 30

class WeatherData:
    """Manages weather data fetching"""

    def __init__(self):
        # Using wttr.in - no API key needed, simple and reliable
        self.temperature_c = None
        self.weather_condition = None
        self.last_update = 0
        self.update_interval = 600  # Update every 10 minutes
        self.fetching = False

    def fetch_weather(self, blocking=False):
        """Fetch weather data in background thread or blocking"""
        if self.fetching:
            return

        if blocking:
            self._fetch_weather_thread()
        else:
            self.fetching = True
            thread = Thread(target=self._fetch_weather_thread, daemon=True)
            thread.start()

    def _fetch_weather_thread(self):
        """Background thread to fetch weather"""
        self.fetching = True
        try:
            # Write debug info to file
            with open('/tmp/weather_debug.txt', 'a') as f:
                f.write(f"[{datetime.now()}] Starting weather fetch...\n")

            # Using wttr.in for Portland, OR - free, no API key needed
            response = requests.get('https://wttr.in/Portland,Oregon?format=j1', timeout=10)

            with open('/tmp/weather_debug.txt', 'a') as f:
                f.write(f"[{datetime.now()}] Response status: {response.status_code}\n")

            if response.status_code == 200:
                data = response.json()
                current = data['current_condition'][0]
                self.temperature_c = int(current['temp_C'])
                self.weather_condition = current['weatherDesc'][0]['value'].lower()
                self.last_update = time.time()

                with open('/tmp/weather_debug.txt', 'a') as f:
                    f.write(f"[{datetime.now()}] SUCCESS: {self.weather_condition}, {self.temperature_c}°C\n")
                    f.write(f"[{datetime.now()}] Symbol will be: {self.get_weather_symbol()}\n")
        except Exception as e:
            with open('/tmp/weather_debug.txt', 'a') as f:
                f.write(f"[{datetime.now()}] ERROR: {str(e)}\n")
            # Set default values on error
            self.temperature_c = 8
            self.weather_condition = "cloudy"
            self.last_update = time.time()
        finally:
            self.fetching = False

    def should_update(self):
        """Check if weather data needs updating"""
        return (time.time() - self.last_update) > self.update_interval

    def get_weather_symbol(self):
        """Return appropriate symbol based on weather condition"""
        if not self.weather_condition:
            return '?'

        condition = self.weather_condition
        if 'sunny' in condition or 'clear' in condition:
            return '☀'  # Sun
        elif 'cloud' in condition or 'overcast' in condition:
            return '☁'  # Cloud
        elif 'rain' in condition or 'drizzle' in condition:
            return '☂'  # Rain/Umbrella
        elif 'snow' in condition:
            return '❄'  # Snow
        elif 'thunder' in condition or 'storm' in condition:
            return '⚡'  # Thunder
        elif 'fog' in condition or 'mist' in condition:
            return '≋'  # Fog
        else:
            return '☁'  # Default to cloud

class GlitchEffect:
    """Manages random glitch effects"""

    def __init__(self):
        self.glitch_timer = 0
        self.glitch_active = False
        self.glitch_duration = 0
        self.glitch_type = None
        self.scan_line_offset = 0
        self.ghost_digit = None
        self.ghost_alpha = 0
        # Scan line glitch artifacts (position, width, color, alpha, fade_rate)
        self.scan_line_glitches = []
        self.vhs_offset = 0
        self.chromatic_shift = 0
        self.error_message = None
        self.error_alpha = 0
        self.screen_shake_x = 0
        self.screen_shake_y = 0
        self.desaturate_active = False
        self.bloom_intensity = 0
        self.screen_tear_offset = 0
        # Fade-out states for bright screen-wide effects
        self.color_shift_fade = 0  # 0 = no shift, 1.0 = full shift
        self.color_shift_target = None  # Store the glitch color when triggered
        self.desaturate_fade = 0  # 0 = no desaturation, 1.0 = full desaturation
        self.bloom_fade = 0  # 0 = no bloom, 1.0 = full bloom
        self.bloom_base_intensity = 0  # Store the base intensity when triggered
        self.static_fade = 0  # 0 = no static, 1.0 = full static

    def update(self):
        self.scan_line_offset = (self.scan_line_offset + 2) % HEIGHT

        # Randomly create scan line glitch artifacts (5% chance per frame)
        if random.random() < 0.05:
            # Random position near current scan line
            y_pos = self.scan_line_offset + random.randint(-3, 3)
            # Random horizontal position and width
            x_pos = random.randint(0, WIDTH - 50)
            width = random.randint(10, 80)
            # Random glitch color (mostly green/cyan CRT colors, occasionally magenta)
            if random.random() < 0.8:
                color = random.choice([
                    (0, random.randint(150, 255), random.randint(100, 200)),  # Green
                    (0, random.randint(150, 255), random.randint(150, 255)),  # Cyan
                    (random.randint(100, 200), random.randint(150, 255), 0),  # Yellow-green
                ])
            else:
                color = (random.randint(150, 255), 0, random.randint(150, 255))  # Magenta

            alpha = random.randint(80, 180)
            fade_rate = random.uniform(3, 8)  # How fast it fades per frame
            height = random.randint(1, 4)  # Glitch height

            self.scan_line_glitches.append({
                'x': x_pos,
                'y': y_pos,
                'width': width,
                'height': height,
                'color': color,
                'alpha': alpha,
                'fade_rate': fade_rate
            })

        # Update and fade out scan line glitches
        self.scan_line_glitches = [
            {**glitch, 'alpha': glitch['alpha'] - glitch['fade_rate']}
            for glitch in self.scan_line_glitches
            if glitch['alpha'] - glitch['fade_rate'] > 0
        ]

        # Random glitch trigger - split into character-level and screen-wide glitches
        if not self.glitch_active:
            # Character-level glitches: more frequent (0.5% chance per frame)
            if random.random() < 0.005:
                self.glitch_active = True
                self.glitch_duration = random.randint(3, 20)
                # Character-level glitches only
                self.glitch_type = random.choice([
                    'flicker', 'flicker', 'flicker',  # Most common
                    'ghost', 'ghost'  # Less common
                ])
            # Screen-wide glitches: rare (0.1% chance per frame - 5x less frequent)
            elif random.random() < 0.001:
                self.glitch_active = True
                self.glitch_duration = random.randint(3, 20)
                # Screen-wide glitches only
                self.glitch_type = random.choice([
                    'static', 'vhs_tracking', 'error_msg',  # 'chromatic' removed - uses BLEND_ADD and accumulates
                    'screen_shake', 'screen_tear',  # 'bloom' and 'desaturate' removed - were getting stuck
                    'color_shift'  # Background color shift
                ])

                if self.glitch_type == 'ghost':
                    self.ghost_digit = str(random.randint(0, 9))
                    self.ghost_alpha = 255
                elif self.glitch_type == 'vhs_tracking':
                    self.vhs_offset = random.randint(-10, 10)
                elif self.glitch_type == 'chromatic':
                    self.chromatic_shift = random.randint(2, 6)
                elif self.glitch_type == 'error_msg':
                    error_messages = [
                        "ОШИБКА СИСТЕМЫ",
                        "ВНИМАНИЕ",
                        "ПЕРЕГРУЗКА",
                        "СБОЙ ДАТЧИКА"
                    ]
                    self.error_message = random.choice(error_messages)
                    self.error_alpha = 255
                elif self.glitch_type == 'screen_shake':
                    self.screen_shake_x = random.randint(-5, 5)
                    self.screen_shake_y = random.randint(-5, 5)
                elif self.glitch_type == 'desaturate':
                    self.desaturate_active = True
                    self.desaturate_fade = 1.0  # Start at full intensity
                elif self.glitch_type == 'bloom':
                    self.bloom_intensity = random.randint(3, 6)
                    self.bloom_base_intensity = self.bloom_intensity
                    self.bloom_fade = 1.0  # Start at full intensity
                elif self.glitch_type == 'screen_tear':
                    self.screen_tear_offset = random.randint(5, 20)
                elif self.glitch_type == 'color_shift':
                    self.color_shift_fade = 1.0  # Start at full intensity
                    self.color_shift_target = random.choice(GLITCH_COLORS)  # Pick a random glitch color
                elif self.glitch_type == 'static':
                    self.static_fade = 1.0  # Start at full intensity
        else:
            self.glitch_duration -= 1
            if self.glitch_duration <= 0:
                self.glitch_active = False
                self.ghost_digit = None
                self.vhs_offset = 0
                self.chromatic_shift = 0
                self.error_message = None
                self.screen_shake_x = 0
                self.screen_shake_y = 0
                self.desaturate_active = False
                self.bloom_intensity = 0
                self.screen_tear_offset = 0
                # Don't reset color_shift_fade here - let it fade out gradually

        # Gradually fade out bright screen-wide effects to dark background
        if self.color_shift_fade > 0:
            self.color_shift_fade = max(0, self.color_shift_fade - 0.015)  # Slow fade over ~4 seconds

        if self.desaturate_fade > 0:
            self.desaturate_fade = max(0, self.desaturate_fade - 0.05)  # Fast fade over ~0.7 seconds (brightens background)

        if self.bloom_fade > 0:
            self.bloom_fade = max(0, self.bloom_fade - 0.05)  # Fast fade over ~0.7 seconds (bloom is very bright)

        if self.static_fade > 0:
            self.static_fade = max(0, self.static_fade - 0.05)  # Fast fade over ~0.7 seconds (white dots on dark background)

        # Ghost fade out
        if self.ghost_digit and self.ghost_alpha > 0:
            self.ghost_alpha = max(0, self.ghost_alpha - 17)

        # Error message fade out - very fast fade to prevent lingering
        if self.error_message and self.error_alpha > 0:
            self.error_alpha = max(0, self.error_alpha - 50)  # Very fast fade ~0.16 seconds

    def should_flicker(self):
        return self.glitch_active and self.glitch_type == 'flicker' and random.random() < 0.5

    def get_color_shift(self, base_color):
        # Only apply color shift if fade is above threshold (prevent lingering color tint)
        if self.color_shift_fade > 0.05 and self.color_shift_target:
            # Blend from glitch color back to base color as fade decreases
            # At fade=1.0: full glitch color, at fade=0.0: full base color
            return tuple(int(c * (1 - self.color_shift_fade) + s * self.color_shift_fade)
                        for c, s in zip(base_color, self.color_shift_target))
        return base_color

    def get_static_fade(self):
        """Return static fade intensity (0-1.0)"""
        return self.static_fade

    def get_vhs_offset(self):
        return self.vhs_offset if self.glitch_active and self.glitch_type == 'vhs_tracking' else 0

    def get_chromatic_shift(self):
        return self.chromatic_shift if self.glitch_active and self.glitch_type == 'chromatic' else 0

    def get_desaturate_fade(self):
        """Return desaturate fade intensity (0-1.0)"""
        return self.desaturate_fade

    def get_bloom_fade(self):
        """Return bloom fade intensity (0-1.0) and base intensity"""
        return self.bloom_fade, self.bloom_base_intensity

    def get_screen_tear_offset(self):
        return self.screen_tear_offset if self.glitch_active and self.glitch_type == 'screen_tear' else 0

class NixieTube:
    """Soviet-style digital display tube"""

    def __init__(self, x, y, width, height, is_text=False):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.current_char = '0'
        self.target_char = '0'
        self.transition = 0.0
        self.glow_pulse = random.random() * math.pi * 2
        self.is_text = is_text

        # Individual tube color variation (realistic aging/manufacturing differences)
        self.color_variation = random.uniform(0.85, 1.15)  # ±15% brightness (more variation)
        self.hue_shift = random.randint(-15, 15)  # More hue variation

        # Startup brightness variation - more varied distribution for visual interest
        # 50% chance: normal brightness (0.8-1.0)
        # 30% chance: moderately dim (0.5-0.8)
        # 15% chance: quite dim (0.3-0.5)
        # 5% chance: very dim (0.2-0.3)
        rand = random.random()
        if rand < 0.50:
            self.base_brightness = random.uniform(0.8, 1.0)
        elif rand < 0.80:
            self.base_brightness = random.uniform(0.5, 0.8)
        elif rand < 0.95:
            self.base_brightness = random.uniform(0.3, 0.5)
        else:
            self.base_brightness = random.uniform(0.2, 0.3)

        # Per-tube subtle glitch states
        self.stuck = False
        self.stuck_timer = 0
        self.dimmed = False
        self.dim_timer = 0
        self.dim_alpha = 1.0

    def set_char(self, char):
        char_str = str(char)
        if char_str != self.target_char:
            # Check if stuck - if so, delay the change
            if not self.stuck:
                self.current_char = self.target_char
                self.target_char = char_str
                self.transition = 0.0

    def set_digit(self, digit):
        self.set_char(digit)

    def update(self):
        if self.transition < 1.0:
            self.transition += 0.15
            if self.transition >= 1.0:
                self.current_char = self.target_char
                self.transition = 0.0
        # Glow pulse for subtle electrical variation - completes one cycle every 2 seconds
        self.glow_pulse += 0.105  # ~2 second cycle at 30 FPS

        # Subtle glitch: Random stuck digit (0.01% chance per frame)
        if not self.stuck and random.random() < 0.0001:
            self.stuck = True
            # 90% chance: short duration (1-4 seconds)
            # 10% chance: long duration (1-3 hours)
            if random.random() < 0.9:
                self.stuck_timer = random.randint(30, 120)  # 1-4 seconds
            else:
                self.stuck_timer = random.randint(108000, 324000)  # 1-3 hours at 30 FPS

        if self.stuck:
            self.stuck_timer -= 1
            if self.stuck_timer <= 0:
                self.stuck = False
                # Force update when unstuck
                self.current_char = self.target_char

        # Subtle glitch: Random dim (0.02% chance per frame)
        if not self.dimmed and random.random() < 0.0002:
            self.dimmed = True
            # 90% chance: short duration (0.5-2 seconds)
            # 10% chance: long duration (30 minutes - 2 hours)
            if random.random() < 0.9:
                self.dim_timer = random.randint(15, 60)  # 0.5-2 seconds
            else:
                self.dim_timer = random.randint(54000, 216000)  # 30min-2hr at 30 FPS
            self.dim_alpha = random.uniform(0.3, 0.6)

        if self.dimmed:
            self.dim_timer -= 1
            if self.dim_timer <= 0:
                self.dimmed = False
                self.dim_alpha = 1.0

    def draw(self, surface, font, glitch_effect):
        # Skip if flickering
        if glitch_effect.should_flicker():
            return

        # Draw subtle glass tube envelope (no hard borders)
        tube_rect = pygame.Rect(self.x - 8, self.y - 8, self.width + 16, self.height + 16)
        glass_surface = pygame.Surface((tube_rect.width, tube_rect.height), pygame.SRCALPHA)

        # Very subtle dark glass tint
        pygame.draw.rect(glass_surface, (25, 20, 15, 40), (0, 0, tube_rect.width, tube_rect.height), border_radius=8)

        # Subtle edge highlight for glass effect
        pygame.draw.rect(glass_surface, (80, 70, 50, 30), (0, 0, tube_rect.width, tube_rect.height), 1, border_radius=8)

        surface.blit(glass_surface, (tube_rect.x, tube_rect.y))

        # Pulsing glow effect - very slow electrical variation
        pulse = math.sin(self.glow_pulse) * 0.25 + 0.75

        # Apply base brightness variation (permanent per-tube characteristic)
        pulse *= self.base_brightness

        # Apply dimming if active (temporary glitch)
        if self.dimmed:
            pulse *= self.dim_alpha

        # Get base colors (possibly glitched)
        base_char_color = glitch_effect.get_color_shift(NIXIE_ORANGE)
        base_glow_color = glitch_effect.get_color_shift(NIXIE_GLOW)

        # Apply individual tube color variation
        char_color = self._apply_color_variation(base_char_color)
        glow_color = self._apply_color_variation(base_glow_color)

        if self.transition > 0 and self.transition < 1:
            # Transition effect
            old_alpha = int(255 * (1 - self.transition))
            new_alpha = int(255 * self.transition)

            # Old character
            old_text = font.render(self.current_char, True, char_color)
            old_text.set_alpha(old_alpha)
            old_rect = old_text.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))

            for offset in [6, 4, 2]:
                glow = font.render(self.current_char, True, glow_color)
                glow.set_alpha(old_alpha // (offset + 1))
                surface.blit(glow, (old_rect.x - offset//2, old_rect.y - offset//2))
            surface.blit(old_text, old_rect)

            # New character
            new_text = font.render(self.target_char, True, char_color)
            new_text.set_alpha(new_alpha)
            new_rect = new_text.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))

            for offset in [6, 4, 2]:
                glow = font.render(self.target_char, True, glow_color)
                glow.set_alpha(new_alpha // (offset + 1))
                surface.blit(glow, (new_rect.x - offset//2, new_rect.y - offset//2))
            surface.blit(new_text, new_rect)
        else:
            # Normal display
            char_str = self.target_char

            # Glow layers
            for offset, alpha in [(8, 30), (5, 50), (3, 80)]:
                glow = font.render(char_str, True, glow_color)
                glow.set_alpha(int(alpha * pulse))
                glow_rect = glow.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
                surface.blit(glow, (glow_rect.x - offset//2, glow_rect.y - offset//2))

            # Main character - just one solid render to avoid eye strain
            text = font.render(char_str, True, char_color)
            text_rect = text.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
            surface.blit(text, text_rect)

    def _apply_color_variation(self, base_color):
        """Apply individual tube color variation for realism"""
        r, g, b = base_color[:3]
        # Apply brightness variation
        r = int(min(255, r * self.color_variation))
        g = int(min(255, g * self.color_variation))
        b = int(min(255, b * self.color_variation))
        # Apply hue shift
        r = max(0, min(255, r + self.hue_shift))
        g = max(0, min(255, g + self.hue_shift // 2))
        return (r, g, b)

    def _draw_3d_wire_text_simple(self, surface, font, text_str, text_rect, base_color, pulse):
        """Simplified 3D wire effect - just 2 shadow layers in 4 directions"""
        # Dark shadow (outer edge)
        shadow_color = tuple(int(c * 0.3) for c in base_color[:3])
        shadow_text = font.render(text_str, True, shadow_color)
        shadow_text.set_alpha(int(200 * pulse))

        # Draw shadow in 4 cardinal directions
        shadow_offset = 2
        surface.blit(shadow_text, (text_rect.x + shadow_offset, text_rect.y))  # Right
        surface.blit(shadow_text, (text_rect.x - shadow_offset, text_rect.y))  # Left
        surface.blit(shadow_text, (text_rect.x, text_rect.y + shadow_offset))  # Down
        surface.blit(shadow_text, (text_rect.x, text_rect.y - shadow_offset))  # Up

        # Mid-tone (inner edge)
        midtone_color = tuple(int(c * 0.6) for c in base_color[:3])
        midtone_text = font.render(text_str, True, midtone_color)
        midtone_text.set_alpha(int(220 * pulse))

        # Draw midtone in 4 cardinal directions (smaller offset)
        midtone_offset = 1
        surface.blit(midtone_text, (text_rect.x + midtone_offset, text_rect.y))
        surface.blit(midtone_text, (text_rect.x - midtone_offset, text_rect.y))
        surface.blit(midtone_text, (text_rect.x, text_rect.y + midtone_offset))
        surface.blit(midtone_text, (text_rect.x, text_rect.y - midtone_offset))

        # Bright center
        center_color = tuple(min(255, int(c * 1.1 * pulse)) for c in base_color[:3])
        center_text = font.render(text_str, True, center_color)
        center_text.set_alpha(255)
        surface.blit(center_text, text_rect)

    def _draw_3d_wire_text(self, surface, font, text_str, text_rect, base_color, pulse):
        """Draw text with 3D wire appearance: darker edges, bright center (static gradient)"""
        # Apply pulse to ALL layers uniformly - creates overall brightness variation
        # while maintaining the static dark-to-bright gradient

        # Draw dark edge layers with static gradient (edges of rounded wire)
        # Each layer gets progressively brighter toward center
        edge_colors = [
            tuple(int(c * 0.20) for c in base_color[:3]),  # Darkest outer edge
            tuple(int(c * 0.35) for c in base_color[:3]),  # Dark edge
            tuple(int(c * 0.50) for c in base_color[:3]),  # Mid-dark
            tuple(int(c * 0.70) for c in base_color[:3]),  # Mid-light
            tuple(int(c * 0.85) for c in base_color[:3]),  # Light edge
        ]

        # Draw concentric darker layers (static structure, pulse affects all equally)
        for i, edge_color in enumerate(edge_colors):
            # Apply pulse uniformly to maintain gradient structure
            pulsed_color = tuple(int(c * pulse) for c in edge_color)
            edge_text = font.render(text_str, True, pulsed_color)
            edge_text.set_alpha(255)  # Full alpha, color already adjusted by pulse

            # Offset decreases as we get closer to center
            offset = len(edge_colors) - i
            # Draw in 8 directions for smooth rounded appearance
            surface.blit(edge_text, (text_rect.x + offset, text_rect.y))          # Right
            surface.blit(edge_text, (text_rect.x - offset, text_rect.y))          # Left
            surface.blit(edge_text, (text_rect.x, text_rect.y + offset))          # Down
            surface.blit(edge_text, (text_rect.x, text_rect.y - offset))          # Up
            surface.blit(edge_text, (text_rect.x + offset, text_rect.y + offset))  # Down-Right
            surface.blit(edge_text, (text_rect.x - offset, text_rect.y - offset))  # Up-Left
            surface.blit(edge_text, (text_rect.x + offset, text_rect.y - offset))  # Up-Right
            surface.blit(edge_text, (text_rect.x - offset, text_rect.y + offset))  # Down-Left

        # Draw bright center (hottest part of the wire) - also affected by pulse
        center_color = tuple(min(255, int(c * 1.2 * pulse)) for c in base_color[:3])
        center_text = font.render(text_str, True, center_color)
        center_text.set_alpha(255)  # Full alpha, color already adjusted by pulse
        surface.blit(center_text, text_rect)

def draw_rivet(surface, x, y, size=6):
    """Draw a metal rivet"""
    pygame.draw.circle(surface, RIVET_COLOR, (x, y), size)
    pygame.draw.circle(surface, (150, 152, 150), (x, y), size, 1)
    pygame.draw.circle(surface, (60, 62, 60), (x - 1, y - 1), size // 2)

def draw_metal_panel(surface, rect, with_rivets=True):
    """Draw a Soviet-style metal panel"""
    # Main panel
    pygame.draw.rect(surface, PANEL_LIGHT, rect)

    # Beveled edges
    pygame.draw.line(surface, (70, 75, 72), (rect.left, rect.top), (rect.right, rect.top), 2)
    pygame.draw.line(surface, (70, 75, 72), (rect.left, rect.top), (rect.left, rect.bottom), 2)
    pygame.draw.line(surface, (25, 28, 26), (rect.right, rect.top), (rect.right, rect.bottom), 2)
    pygame.draw.line(surface, (25, 28, 26), (rect.left, rect.bottom), (rect.right, rect.bottom), 2)

    # Rivets in corners
    if with_rivets:
        margin = 12
        draw_rivet(surface, rect.left + margin, rect.top + margin)
        draw_rivet(surface, rect.right - margin, rect.top + margin)
        draw_rivet(surface, rect.left + margin, rect.bottom - margin)
        draw_rivet(surface, rect.right - margin, rect.bottom - margin)

def draw_warning_stripe(surface, x, y, width, height):
    """Draw hazard warning stripes"""
    stripe_width = 20
    for i in range(0, width + height, stripe_width * 2):
        points = []
        if i < width:
            points.append((x + i, y))
            if i + stripe_width < width:
                points.append((x + i + stripe_width, y))
            else:
                points.append((x + width, y))
                points.append((x + width, y + (i + stripe_width - width)))
        else:
            points.append((x + width, y + (i - width)))
            points.append((x + width, y + (i - width) + stripe_width))

        if i < height:
            points.append((x, y + i + stripe_width))
            points.append((x, y + i))
        else:
            points.append((x + (i - height), y + height))
            points.append((x + (i - height) + stripe_width, y + height))

        if len(points) >= 3:
            pygame.draw.polygon(surface, (50, 50, 0), points)

def draw_radiation_symbol(surface, x, y, size, color):
    """Draw radiation warning symbol"""
    # Center circle
    pygame.draw.circle(surface, color, (x, y), size // 5)

    # Three blades
    for i in range(3):
        angle = (i * 120 + 90) * math.pi / 180
        # Blade
        blade_points = []
        for offset in [-25, 0, 25]:
            blade_angle = angle + offset * math.pi / 180
            px = x + math.cos(blade_angle) * size
            py = y + math.sin(blade_angle) * size
            blade_points.append((px, py))

        inner_angle = angle
        px1 = x + math.cos(inner_angle - 0.3) * size * 0.3
        py1 = y + math.sin(inner_angle - 0.3) * size * 0.3
        px2 = x + math.cos(inner_angle + 0.3) * size * 0.3
        py2 = y + math.sin(inner_angle + 0.3) * size * 0.3

        blade_points.append((px2, py2))
        blade_points.append((px1, py1))

        pygame.draw.polygon(surface, color, blade_points)

def draw_scan_lines(surface, glitch_effect):
    """Draw CRT-style scan lines with cleaning effect and glitch artifacts"""
    scan_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    # Horizontal scan lines - darken the display
    for y in range(0, HEIGHT, 4):
        pygame.draw.line(scan_surface, (0, 0, 0, 30), (0, y), (WIDTH, y))

    # Moving scan line - with dual-pass cleaning (gentle on content, aggressive on background)
    y = glitch_effect.scan_line_offset

    # First pass: Aggressive background cleaning
    # Clean empty areas much faster to prevent effect accumulation
    # Balanced RGB subtraction to prevent any color bias
    aggressive_clean = pygame.Surface((WIDTH, 6), pygame.SRCALPHA)
    aggressive_clean.fill((17, 17, 17, 255))  # Balanced neutral grey subtraction
    surface.blit(aggressive_clean, (0, max(0, y - 2)), special_flags=pygame.BLEND_RGB_SUB)

    # Second pass: Add back minimal CRT phosphor glow to background
    # Extremely faint - almost invisible, just keeps it from being pure black
    # Darker grey spectrum - most of screen should be near black
    green_restore = pygame.Surface((WIDTH, 8), pygame.SRCALPHA)
    green_restore.fill((0, 0, 0, 255))  # No restoration - let it go darker/greyer
    surface.blit(green_restore, (0, max(0, y - 3)), special_flags=pygame.BLEND_RGB_ADD)

    # Third pass: Bright visible scan line (separate from background glow)
    # 60% chance: bright green scan, 40% chance: other colors
    if random.random() < 0.6:
        # Bright green scan line (most common - authentic CRT)
        flash_color = random.choice([
            (50, 140, 90, 80),   # Bright green CRT glow
            (60, 150, 100, 75),  # Very bright green scan
            (40, 130, 80, 70),   # Medium green
        ])
        pygame.draw.line(scan_surface, flash_color, (0, y), (WIDTH, y), 4)
    else:
        # Occasional color variety
        flash_color = random.choice([
            (70, 140, 110, 60),  # Cyan tint
            (90, 120, 60, 55),   # Yellow-green
            (60, 100, 120, 55),  # Blue-green
        ])
        pygame.draw.line(scan_surface, flash_color, (0, y), (WIDTH, y), 3)

    # Draw scan line glitch artifacts left behind by the scan
    for glitch in glitch_effect.scan_line_glitches:
        glitch_rect = pygame.Rect(glitch['x'], glitch['y'], glitch['width'], glitch['height'])
        glitch_color = glitch['color'] + (int(glitch['alpha']),)
        pygame.draw.rect(scan_surface, glitch_color, glitch_rect)

    surface.blit(scan_surface, (0, 0))

def draw_static(surface, fade=1.0):
    """Draw TV static effect with fade-out"""
    if fade <= 0:
        return
    static_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for _ in range(200):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        size = random.randint(1, 3)
        # Fade out the alpha as fade decreases
        alpha = int(random.randint(50, 200) * fade)
        color = (random.randint(200, 255), random.randint(200, 255), random.randint(200, 255), alpha)
        pygame.draw.circle(static_surface, color, (x, y), size)
    surface.blit(static_surface, (0, 0))

def draw_vhs_tracking(surface, offset):
    """Draw VHS tracking error effect"""
    if offset == 0:
        return
    # Create horizontal displacement bands
    num_bands = random.randint(3, 8)
    for _ in range(num_bands):
        y = random.randint(0, HEIGHT - 50)
        band_height = random.randint(10, 50)
        band_rect = pygame.Rect(0, y, WIDTH, band_height)
        band_surface = surface.subsurface(band_rect).copy()
        surface.blit(band_surface, (offset, y))

def draw_chromatic_aberration(surface, shift):
    """Draw RGB color separation effect"""
    if shift == 0:
        return
    # This creates a red/cyan separation effect
    temp_surface = surface.copy()

    # Red channel shifted
    red_surface = pygame.Surface((WIDTH, HEIGHT))
    red_surface.fill((0, 0, 0))
    red_surface.blit(temp_surface, (shift, 0))
    red_surface.set_colorkey((0, 0, 0))

    # Cyan channel shifted opposite direction
    cyan_surface = pygame.Surface((WIDTH, HEIGHT))
    cyan_surface.fill((0, 0, 0))
    cyan_surface.blit(temp_surface, (-shift, 0))
    cyan_surface.set_colorkey((0, 0, 0))

    surface.blit(red_surface, (0, 0), special_flags=pygame.BLEND_ADD)
    surface.blit(cyan_surface, (0, 0), special_flags=pygame.BLEND_ADD)

def draw_desaturate(surface, fade=1.0):
    """Convert display to black and white with fade-out - fast grayscale effect"""
    if fade <= 0:
        return

    # Create a copy to work with
    temp_surface = surface.copy()

    # Apply desaturation to the copy
    gray_surface = pygame.Surface((WIDTH, HEIGHT))
    gray_surface.fill((128, 128, 128))
    gray_surface.set_alpha(255)
    temp_surface.blit(gray_surface, (0, 0), special_flags=pygame.BLEND_MULT)
    gray_surface.set_alpha(128)
    temp_surface.blit(gray_surface, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    # Now blend the desaturated version back with original based on fade
    # At fade=1.0: full desaturation, at fade=0.0: original colors
    temp_surface.set_alpha(int(255 * fade))
    surface.blit(temp_surface, (0, 0))

def draw_bloom(surface, intensity, fade=1.0):
    """Add intense glow/bloom effect with fade-out"""
    if intensity == 0 or fade <= 0:
        return
    # Create brightened version
    bloom_surface = surface.copy()
    bloom_surface = pygame.transform.smoothscale(bloom_surface, (WIDTH // 2, HEIGHT // 2))
    bloom_surface = pygame.transform.smoothscale(bloom_surface, (WIDTH, HEIGHT))

    # Blend multiple layers with increasing brightness, faded by fade parameter
    for i in range(intensity):
        alpha = int((40 + (i * 15)) * fade)
        bloom_surface.set_alpha(alpha)
        surface.blit(bloom_surface, (0, 0), special_flags=pygame.BLEND_ADD)

def draw_screen_tear(surface, tear_offset):
    """Vertical screen tearing effect like failing display"""
    if tear_offset == 0:
        return
    # Create random vertical tears
    num_tears = random.randint(2, 5)
    for _ in range(num_tears):
        tear_x = random.randint(0, WIDTH - 100)
        tear_width = random.randint(30, 100)
        tear_rect = pygame.Rect(tear_x, 0, tear_width, HEIGHT)

        # Copy and shift the torn section
        torn_section = surface.subsurface(tear_rect).copy()
        y_offset = random.choice([tear_offset, -tear_offset])
        surface.blit(torn_section, (tear_x, y_offset))

def draw_data_stream(surface, x, y, width, font, frame_count):
    """Draw Soviet-style streaming data terminal"""
    # System metrics in Russian
    metrics = [
        f"СИС: {(frame_count % 100):02d}%",
        f"ЦПУ: {50 + int(math.sin(frame_count * 0.1) * 30)}%",
        f"ПАМ: {60 + int(math.cos(frame_count * 0.15) * 20)}%",
    ]

    y_offset = y
    for metric in metrics:
        text = font.render(metric, True, PHOSPHOR_GREEN)
        text.set_alpha(180)
        surface.blit(text, (x, y_offset))
        y_offset += 20

def draw_bar_graph(surface, x, y, width, height, value, label, font):
    """Draw Soviet-style bar graph with label"""
    # Label
    label_text = font.render(label, True, PHOSPHOR_DIM)
    label_text.set_alpha(150)
    surface.blit(label_text, (x, y))

    # Bar background
    bar_y = y + 18
    bar_height = 8
    pygame.draw.rect(surface, (10, 20, 15), (x, bar_y, width, bar_height))

    # Bar fill with gradient
    fill_width = int(width * value)
    for i in range(fill_width):
        intensity = 0.6 + (i / width) * 0.4
        bar_color = (0, int(180 * intensity), int(70 * intensity))
        pygame.draw.line(surface, bar_color, (x + i, bar_y), (x + i, bar_y + bar_height - 1))

    # Bar frame
    pygame.draw.rect(surface, PHOSPHOR_DIM, (x, bar_y, width, bar_height), 1)

def draw_weather_nixie(surface, center_x, y, weather_data, weather_tubes, glitch_effect, symbol_font, temp_font, prev_weather_str=None):
    """Draw weather information with proper Nixie tube styling"""
    if weather_data.temperature_c is None:
        return weather_tubes, prev_weather_str

    # Get weather symbol and temperature
    symbol = weather_data.get_weather_symbol()
    temp_str = f"{weather_data.temperature_c}°C"
    weather_str = f"{symbol} {temp_str}"

    # Debug logging
    with open('/tmp/weather_debug.txt', 'a') as f:
        f.write(f"[{datetime.now()}] draw_weather_nixie: weather_str='{weather_str}', prev='{prev_weather_str}', tubes={len(weather_tubes) if weather_tubes else 0}\n")

    # Create or update tubes if weather changed
    if not weather_tubes or weather_str != prev_weather_str:
        with open('/tmp/weather_debug.txt', 'a') as f:
            f.write(f"[{datetime.now()}] RECREATING TUBES: '{prev_weather_str}' -> '{weather_str}'\n")

        weather_tubes = []

        # Calculate sizing similar to date tubes
        char_width = temp_font.get_height() * 0.75
        char_spacing = char_width + 10
        total_width = len(weather_str) * char_spacing
        start_x = center_x - total_width // 2

        for i, char in enumerate(weather_str):
            tube = NixieTube(
                int(start_x + i * char_spacing),
                y,
                int(char_width),
                temp_font.get_height(),
                is_text=True
            )
            tube.set_char(char)
            weather_tubes.append(tube)

        prev_weather_str = weather_str

    # Update and draw tubes
    for tube in weather_tubes:
        tube.update()
        tube.draw(surface, temp_font, glitch_effect)

    return weather_tubes, prev_weather_str

def draw_error_message(surface, message, alpha, font):
    """Draw Soviet-style error message"""
    if not message or alpha <= 0:
        return

    error_text = font.render(message, True, USSR_RED)
    error_text.set_alpha(alpha)

    # Display between date (at 75% height) and bottom of screen
    # Position at 90% down to give plenty of clearance
    error_rect = error_text.get_rect(center=(WIDTH // 2, HEIGHT - HEIGHT // 10))

    # Red warning background
    bg_surface = pygame.Surface((error_rect.width + 40, error_rect.height + 20), pygame.SRCALPHA)
    pygame.draw.rect(bg_surface, (100, 0, 0, alpha // 2), (0, 0, error_rect.width + 40, error_rect.height + 20))
    pygame.draw.rect(bg_surface, (255, 0, 0, alpha), (0, 0, error_rect.width + 40, error_rect.height + 20), 3)
    surface.blit(bg_surface, (error_rect.left - 20, error_rect.top - 10))

    # Glow effect
    for offset in [4, 2]:
        glow = font.render(message, True, (255, 100, 0))
        glow.set_alpha(alpha // 3)
        surface.blit(glow, (error_rect.x - offset, error_rect.y - offset))

    surface.blit(error_text, error_rect)

def main():
    # Font setup - using monospace bold for that digital readout look
    time_digit_size = min(WIDTH, HEIGHT) // 3
    date_char_size = min(WIDTH, HEIGHT) // 18
    title_size = min(WIDTH, HEIGHT) // 25
    label_size = min(WIDTH, HEIGHT) // 40

    # Use monospace fonts for authentic digital display feel
    time_font = pygame.font.SysFont('couriernew', time_digit_size, bold=True)
    date_font = pygame.font.SysFont('couriernew', date_char_size, bold=True)
    title_font = pygame.font.SysFont('couriernew', title_size, bold=True)
    label_font = pygame.font.SysFont('couriernew', label_size)

    # Create Nixie tubes for HH:MM:SS plus colon separators
    # Scale down for smaller screens (1024x600)
    time_tube_width = time_digit_size * 0.6  # Slightly narrower
    time_tube_height = time_digit_size
    time_tube_spacing = time_tube_width + 15  # Tighter spacing
    colon_tube_width = time_tube_width * 0.4  # Narrower tubes for colons

    # Calculate total width including colons: 6 digits + 2 colons
    total_time_width = (time_tube_spacing * 6) + (colon_tube_width + 15) * 2
    time_start_x = (WIDTH - total_time_width) // 2
    time_y_pos = HEIGHT // 2 - time_tube_height // 2

    # Create tubes with colons in proper positions
    # Layout: H H : M M : S S
    time_tubes = []
    colon_tubes = []

    current_x = time_start_x

    for i in range(6):
        # Add digit tube
        time_tubes.append(NixieTube(int(current_x), time_y_pos, int(time_tube_width), time_tube_height))
        current_x += time_tube_spacing

        # Add colon tube after 2nd and 4th digits
        if i == 1 or i == 3:
            colon_tube = NixieTube(int(current_x), time_y_pos, int(colon_tube_width), time_tube_height)
            colon_tube.set_char(':')
            colon_tubes.append(colon_tube)
            current_x += colon_tube_width + 15

    # Date tubes
    date_tubes = []
    prev_date_str = ""

    # Weather tubes
    weather_tubes = []
    prev_weather_str = None

    # Glitch effect manager
    glitch = GlitchEffect()

    # Weather data manager
    weather = WeatherData()
    # Set initial default values immediately so display works
    weather.temperature_c = 8
    weather.weather_condition = "light rain"
    weather.last_update = time.time()
    # Then fetch real data in background
    weather.fetch_weather(blocking=False)

    # Animation variables
    frame_count = 0
    voltage_flicker = 0

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False

        # Get current time and date
        now = datetime.now()
        time_str = now.strftime("%H%M%S")

        # Update time tubes
        for i, tube in enumerate(time_tubes):
            tube.set_digit(int(time_str[i]))
            tube.update()

        # Update colon tubes
        for tube in colon_tubes:
            tube.update()

        # Format date string
        day_name = RUSSIAN_DAYS[now.weekday()]
        month_name = RUSSIAN_MONTHS[now.month - 1]
        date_str = f"{day_name} {now.day:02d} {month_name} {now.year}"

        # Create date tubes if date changed
        if date_str != prev_date_str:
            prev_date_str = date_str
            date_tubes = []

            # Calculate proper character width based on font
            char_width = date_char_size * 0.75  # Even wider for better spacing
            char_spacing = char_width + 10  # More gap between characters
            total_width = len(date_str) * char_spacing
            date_start_x = (WIDTH - total_width) // 2
            date_y_pos = HEIGHT * 3 // 4

            for i, char in enumerate(date_str):
                tube = NixieTube(
                    int(date_start_x + i * char_spacing),
                    date_y_pos,
                    int(char_width),
                    date_char_size,
                    is_text=True
                )
                tube.set_char(char)
                date_tubes.append(tube)

        # Update date tubes and glitch
        for tube in date_tubes:
            tube.update()
        glitch.update()
        frame_count += 1
        voltage_flicker = math.sin(frame_count * 0.1) * 5

        # Update weather periodically
        if weather.should_update():
            weather.fetch_weather()

        # === DRAWING ===

        # Background gradient - neutral grey with subtle variation
        for y in range(0, HEIGHT, 2):
            color_factor = y / HEIGHT
            color = (
                int(BACKGROUND_COLOR[0] + color_factor * 12),
                int(BACKGROUND_COLOR[1] + color_factor * 12),
                int(BACKGROUND_COLOR[2] + color_factor * 12)
            )
            pygame.draw.line(screen, color, (0, y), (WIDTH, y))

        # Weather display above time clock - using Nixie tubes
        # Try multiple fonts for best Unicode symbol support (umbrella, snowflake, etc.)
        # Noto Sans and Symbola have excellent unicode coverage
        weather_font = pygame.font.SysFont('notosans,symbola,dejavusans,freesans,segoeuisymbol,arial', min(WIDTH, HEIGHT) // 15, bold=True)
        weather_y = HEIGHT // 6  # Position above time

        # Debug: Log weather state periodically
        if frame_count % 30 == 0:  # Every second
            with open('/tmp/weather_debug.txt', 'a') as f:
                symbol = weather.get_weather_symbol()
                f.write(f"[{datetime.now()}] DISPLAY: condition='{weather.weather_condition}', temp={weather.temperature_c}, symbol='{symbol}'\n")

        weather_tubes, prev_weather_str = draw_weather_nixie(screen, WIDTH // 2, weather_y, weather,
                                           weather_tubes, glitch, weather_font, weather_font, prev_weather_str)

        # Top left - Data stream
        data_x = WIDTH // 40
        data_y = HEIGHT // 20
        draw_data_stream(screen, data_x, data_y, 150, label_font, frame_count)

        # Top right - Bar graphs
        graph_x = WIDTH - WIDTH // 4
        graph_y = HEIGHT // 20
        graph_width = WIDTH // 5

        # Calculate animated values
        signal_strength = 0.7 + math.sin(frame_count * 0.08) * 0.2
        power_level = 0.85 + math.cos(frame_count * 0.12) * 0.10

        draw_bar_graph(screen, graph_x, graph_y, graph_width, 8, signal_strength, "СИГНАЛ", label_font)
        draw_bar_graph(screen, graph_x, graph_y + 35, graph_width, 8, power_level, "ЭНЕРГИЯ", label_font)

        # Draw time Nixie tubes (including colons in their own tubes)
        colon_font = pygame.font.SysFont('couriernew', time_digit_size // 2, bold=True)

        for tube in time_tubes:
            tube.draw(screen, time_font, glitch)

        # Draw colon tubes with their own housing
        for tube in colon_tubes:
            tube.draw(screen, colon_font, glitch)

        # Draw date Nixie tubes
        for tube in date_tubes:
            tube.draw(screen, date_font, glitch)

        # Removed radiation symbol to make display less threatening

        # Serial number and CCCP marking - position on sides to avoid gauge overlap
        serial_text = label_font.render(f"№ {now.year}-{now.month:02d}-СЧС-001", True, METAL_GRAY)
        screen.blit(serial_text, (WIDTH // 40, HEIGHT - 25))

        # CCCP marking on right side
        cccp_text = label_font.render("СДЕЛАНО В СССР", True, USSR_RED)
        cccp_rect = cccp_text.get_rect()
        screen.blit(cccp_text, (WIDTH - cccp_rect.width - WIDTH // 40, HEIGHT - 25))

        # Scan lines and effects
        draw_scan_lines(screen, glitch)

        # VHS tracking glitch
        vhs_offset = glitch.get_vhs_offset()
        if vhs_offset != 0:
            draw_vhs_tracking(screen, vhs_offset)

        # Chromatic aberration - DISABLED (uses BLEND_ADD and causes accumulation)
        # chroma_shift = glitch.get_chromatic_shift()
        # if chroma_shift > 0:
        #     draw_chromatic_aberration(screen, chroma_shift)

        # Static effect with fade-out
        static_fade = glitch.get_static_fade()
        # Only draw if fade is above threshold (prevent lingering static)
        if static_fade > 0.05:
            draw_static(screen, static_fade)

        # Desaturate effect (black and white) with fade-out - DISABLED (was getting stuck with light background)
        # desaturate_fade = glitch.get_desaturate_fade()
        # # Only draw if fade is above threshold (prevent lingering desaturation)
        # if desaturate_fade > 0.05:
        #     draw_desaturate(screen, desaturate_fade)

        # Bloom effect (intense glow) with fade-out - DISABLED (was getting stuck)
        # bloom_fade, bloom_intensity = glitch.get_bloom_fade()
        # # Only draw if fade is above threshold (prevent lingering bloom at very low values)
        # if bloom_fade > 0.05 and bloom_intensity > 0:
        #     draw_bloom(screen, bloom_intensity, bloom_fade)

        # Screen tear effect (vertical tearing)
        tear_offset = glitch.get_screen_tear_offset()
        if tear_offset > 0:
            draw_screen_tear(screen, tear_offset)

        # Screen shake effect - only apply if actually shaking to avoid breaking background
        if glitch.screen_shake_x != 0 or glitch.screen_shake_y != 0:
            display_surface = screen.copy()
            screen.fill(BACKGROUND_COLOR)
            screen.blit(display_surface, (glitch.screen_shake_x, glitch.screen_shake_y))

        # Error message overlay - draw LAST so it's always on top
        if glitch.error_message and glitch.error_alpha > 100:  # Only show if alpha is high enough (prevent lingering)
            draw_error_message(screen, glitch.error_message, glitch.error_alpha, title_font)

        # Update display
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
