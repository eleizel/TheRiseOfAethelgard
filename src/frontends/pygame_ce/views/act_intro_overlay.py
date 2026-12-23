"""Parchment chronicle overlay with typewriter lore reveal and illuminated drop cap."""

from __future__ import annotations

import array
import math
import random
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pygame

from src.data.story.act_intros import ActIntro
from src.frontends.pygame_ce.audio_track_loader import is_audio_available
from src.frontends.pygame_ce.font_utils import get_custom_font
from src.frontends.pygame_ce.music_engine import MusicContext

if TYPE_CHECKING:
    from src.frontends.pygame_ce.music_engine import DynamicMusicEngine

_ASSETS_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent / "assets"
_PARCHMENT_ASSET_PATH = _ASSETS_ROOT / "ui" / "act_parchment_scroll.png"
_VOICEOVER_DIR = _ASSETS_ROOT / "voiceovers" / "act_intros"
_VOICEOVER_EXTENSIONS = (".ogg", ".mp3", ".wav")
_QUILL_SFX_CANDIDATES = (
    _ASSETS_ROOT / "sfx" / "quill_write.ogg",
    _ASSETS_ROOT / "sfx" / "quill_write.wav",
)


class ActIntroOverlay:
    """Modal parchment overlay that reveals an Act's chronicle character-by-character."""

    CHARS_PER_SECOND: float = 38.0
    FADE_IN_DURATION: float = 0.45
    FADE_OUT_DURATION: float = 0.35
    DUCKING_FACTOR: float = 0.10

    def __init__(
        self,
        music_engine: DynamicMusicEngine | None = None,
        restore_context_resolver: Callable[[], MusicContext] | None = None,
        user_settings_manager: Any = None,
    ) -> None:
        self.music_engine = music_engine
        self._restore_context_resolver = restore_context_resolver
        self.user_settings_manager = user_settings_manager
        self.active: bool = False
        self.intro: ActIntro | None = None
        self._full_text: str = ""
        self._revealed_chars: float = 0.0
        self._phase: str = "idle"  # idle | fade_in | typing | waiting | fade_out
        self._alpha: float = 0.0
        self._cursor_blink: float = 0.0
        self._pause_timer: float = 0.0
        self._last_revealed_int: int = 0
        self._sfx_char_counter: int = 0
        self._raw_parchment: pygame.Surface | None = None
        self._raw_parchment_loaded: bool = False
        self._scaled_parchment: tuple[int, int, pygame.Surface] | None = None
        self._quill_sound: pygame.mixer.Sound | None = None
        self._quill_sound_initialized: bool = False
        self._audio_ducked: bool = False
        self._active_chars_per_sec: float = self.CHARS_PER_SECOND
        self._voiceover_cache: dict[str, pygame.mixer.Sound | None] = {}
        self._voiceover_channel: pygame.mixer.Channel | None = None

    def start(self, intro: ActIntro) -> None:
        """Begin displaying an Act introduction on the parchment scroll."""
        self.intro = intro
        self._full_text = "\n\n".join(intro.paragraphs)
        self._revealed_chars = 0.0
        self._last_revealed_int = 0
        self._sfx_char_counter = 0
        self._pause_timer = 0.0
        self._cursor_blink = 0.0
        self._alpha = 0.0
        self._phase = "fade_in"
        self.active = True
        self._active_chars_per_sec = self.CHARS_PER_SECOND
        self._begin_audio()
        vo_duration = self._start_voiceover(intro)
        if vo_duration is not None and vo_duration > 2.0 and len(self._full_text) > 0:
            pause_sum = sum(
                0.14 if c == "\n" else (0.09 if c in ".!?" else 0.0)
                for c in self._full_text
            )
            typing_budget = max(3.0, vo_duration - self.FADE_IN_DURATION - pause_sum - 0.8)
            self._active_chars_per_sec = max(10.0, len(self._full_text) / typing_budget)

    def is_complete(self) -> bool:
        """Return True once all characters of the lore text are revealed."""
        return int(self._revealed_chars) >= len(self._full_text)

    def skip_or_close(self) -> None:
        """Reveal remaining text on 1st press, or start fade-out on 2nd press."""
        if not self.active or self._phase == "fade_out":
            return
        if not self.is_complete() or self._phase == "fade_in":
            self._alpha = 1.0
            self._revealed_chars = float(len(self._full_text))
            self._last_revealed_int = len(self._full_text)
            self._pause_timer = 0.0
            self._phase = "waiting"
        elif self._phase == "waiting":
            self._phase = "fade_out"
            self._stop_voiceover(fade_ms=int(self.FADE_OUT_DURATION * 1000))

    def force_close(self) -> None:
        """Begin closing the parchment overlay immediately (e.g., on Escape)."""
        if not self.active or self._phase == "fade_out":
            return
        self._phase = "fade_out"
        self._stop_voiceover(fade_ms=int(self.FADE_OUT_DURATION * 1000))

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Consume all input while active; returns True if handled."""
        if not self.active:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
                self.skip_or_close()
            elif event.key == pygame.K_ESCAPE:
                self.force_close()
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.skip_or_close()
            return True
        return True

    def update(self, dt: float) -> None:
        """Advance fade transitions, typewriter reveal, and cursor blink."""
        if not self.active:
            return
        dt = max(0.0, dt)
        self._cursor_blink += dt

        if self._phase == "fade_in":
            self._alpha = min(1.0, self._alpha + dt / self.FADE_IN_DURATION)
            if self._alpha >= 1.0:
                self._phase = "typing"
            return

        if self._phase == "typing":
            if self._pause_timer > 0.0:
                self._pause_timer = max(0.0, self._pause_timer - dt)
                return

            self._revealed_chars = min(
                float(len(self._full_text)),
                self._revealed_chars + self._active_chars_per_sec * dt,
            )
            current_int = int(self._revealed_chars)
            if current_int > self._last_revealed_int and current_int > 0:
                vo_playing = self._is_voiceover_playing()
                for idx in range(self._last_revealed_int, current_int):
                    ch = self._full_text[idx]
                    if not ch.isspace() and not vo_playing:
                        self._sfx_char_counter += 1
                        if self._sfx_char_counter % 3 == 1:
                            self._play_quill_sfx()
                last_char = self._full_text[current_int - 1]
                self._last_revealed_int = current_int
                if last_char == "\n":
                    self._pause_timer = 0.14
                elif last_char in ".!?":
                    self._pause_timer = 0.09

            if self.is_complete():
                self._phase = "waiting"
            return

        if self._phase == "fade_out":
            self._alpha = max(0.0, self._alpha - dt / self.FADE_OUT_DURATION)
            if self._alpha <= 0.0:
                self.active = False
                self._phase = "idle"
                self.intro = None
                self._end_audio()

    def _begin_audio(self) -> None:
        if self.music_engine is None:
            return
        self.music_engine.set_music_ducking(self.DUCKING_FACTOR)
        self.music_engine.set_context(MusicContext.WELCOME)
        self._audio_ducked = True

    def _end_audio(self) -> None:
        self._stop_voiceover(fade_ms=0)
        if self.music_engine is None or not self._audio_ducked:
            return
        self.music_engine.clear_music_ducking()
        target_ctx = (
            self._restore_context_resolver()
            if self._restore_context_resolver is not None
            else MusicContext.EXPLORATION
        )
        self.music_engine.set_context(target_ctx)
        self._audio_ducked = False

    def _is_voiceover_playing(self) -> bool:
        if self._voiceover_channel is None:
            return False
        try:
            return bool(self._voiceover_channel.get_busy())
        except Exception:
            return False

    def _load_voiceover(self, intro_id: str) -> pygame.mixer.Sound | None:
        if intro_id in self._voiceover_cache:
            return self._voiceover_cache[intro_id]
        if not is_audio_available():
            self._voiceover_cache[intro_id] = None
            return None

        for ext in _VOICEOVER_EXTENSIONS:
            candidate = _VOICEOVER_DIR / f"{intro_id}{ext}"
            if candidate.exists():
                try:
                    snd = pygame.mixer.Sound(str(candidate))
                    self._voiceover_cache[intro_id] = snd
                    return snd
                except Exception:
                    pass

        self._voiceover_cache[intro_id] = None
        return None

    def _stop_voiceover(self, fade_ms: int = 0) -> None:
        ch = self._voiceover_channel
        self._voiceover_channel = None
        if ch is None:
            return
        try:
            if fade_ms > 0:
                ch.fadeout(fade_ms)
            else:
                ch.stop()
        except Exception:
            pass

    def _start_voiceover(self, intro: ActIntro) -> float | None:
        self._stop_voiceover(fade_ms=120)
        if self.user_settings_manager is not None:
            vo_vol = float(self.user_settings_manager.effective_voice_volume())
            if vo_vol <= 0.0:
                return None
        elif self.music_engine is not None:
            settings = self.music_engine.settings_manager.settings
            if settings.sfx_muted or settings.sfx_volume <= 0.0:
                return None
            vo_vol = max(0.0, min(1.0, settings.sfx_volume))
        else:
            vo_vol = 0.95

        snd = self._load_voiceover(intro.id)
        if snd is None:
            return None

        try:
            snd.set_volume(vo_vol)
            self._voiceover_channel = snd.play()
            return float(snd.get_length())
        except Exception:
            self._voiceover_channel = None
            return None

    def _get_quill_sound(self) -> pygame.mixer.Sound | None:
        if self._quill_sound_initialized:
            return self._quill_sound
        self._quill_sound_initialized = True
        if not is_audio_available():
            return None

        for path in _QUILL_SFX_CANDIDATES:
            if path.exists():
                try:
                    self._quill_sound = pygame.mixer.Sound(str(path))
                    return self._quill_sound
                except Exception:
                    pass

        # Procedural fallback: short, soft filtered noise burst resembling quill-on-parchment
        try:
            sample_rate = 22050
            duration_s = 0.032
            n_samples = int(sample_rate * duration_s)
            rng = random.Random(1337)
            samples = array.array("h")
            prev = 0.0
            for i in range(n_samples):
                t = i / max(1, n_samples - 1)
                env = math.sin(math.pi * t) ** 1.4
                white = rng.uniform(-1.0, 1.0)
                # Gentle high-pass/band-pass feel by subtracting smoothed signal
                prev = prev * 0.65 + white * 0.35
                scratch = (white - prev) * env * 1400.0
                samples.append(max(-32767, min(32767, int(scratch))))
            self._quill_sound = pygame.mixer.Sound(buffer=samples.tobytes())
        except Exception:
            self._quill_sound = None
        return self._quill_sound

    def _play_quill_sfx(self) -> None:
        if self.music_engine is not None:
            settings = self.music_engine.settings_manager.settings
            if settings.sfx_muted or settings.sfx_volume <= 0.0:
                return
            sfx_vol = max(0.0, min(1.0, settings.sfx_volume)) * 0.22
        else:
            sfx_vol = 0.18

        snd = self._get_quill_sound()
        if snd is None:
            return
        try:
            snd.set_volume(sfx_vol)
            snd.play()
        except Exception:
            pass

    def _load_raw_parchment(self) -> pygame.Surface | None:
        if self._raw_parchment_loaded:
            return self._raw_parchment
        self._raw_parchment_loaded = True
        if _PARCHMENT_ASSET_PATH.exists():
            try:
                loaded = pygame.image.load(str(_PARCHMENT_ASSET_PATH))
                self._raw_parchment = loaded.convert_alpha() if pygame.display.get_surface() else loaded
            except Exception:
                self._raw_parchment = None
        return self._raw_parchment

    def _get_parchment_surface(self, width: int, height: int) -> pygame.Surface:
        """Return cached scaled parchment PNG, or a procedural fallback if missing."""
        if self._scaled_parchment is not None:
            cw, ch, surf = self._scaled_parchment
            if cw == width and ch == height:
                return surf

        raw = self._load_raw_parchment()
        if raw is not None:
            scaled = pygame.transform.smoothscale(raw, (width, height))
            self._scaled_parchment = (width, height, scaled)
            return scaled

        surf = self._build_fallback_parchment(width, height)
        self._scaled_parchment = (width, height, surf)
        return surf

    @staticmethod
    def _build_fallback_parchment(width: int, height: int) -> pygame.Surface:
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        roller_h = 22
        body = pygame.Rect(14, roller_h // 2, width - 28, height - roller_h)
        for y_off in range(body.height):
            t = y_off / max(1, body.height - 1)
            edge = abs(t - 0.5) * 2.0
            r = int(234 - 22 * (edge ** 1.6))
            g = int(214 - 26 * (edge ** 1.6))
            b = int(172 - 30 * (edge ** 1.6))
            pygame.draw.line(surf, (r, g, b, 250), (body.left, body.top + y_off), (body.right - 1, body.top + y_off))
        outer = body.inflate(-28, -28)
        pygame.draw.rect(surf, (118, 82, 44, 210), outer, width=2, border_radius=4)
        for ry in (0, height - roller_h):
            pygame.draw.rect(surf, (88, 56, 30, 255), pygame.Rect(6, ry, width - 12, roller_h), border_radius=7)
        return surf

    def draw(self, screen: pygame.Surface) -> None:
        """Render the solid black backdrop, parchment scroll, illuminated drop cap, and text."""
        if not self.active or self.intro is None:
            return

        screen_w, screen_h = screen.get_size()
        alpha = max(0.0, min(1.0, self._alpha))

        # 1. Solid black theatrical backdrop (hides exploration map completely)
        screen.fill((5, 4, 8))

        # 2. Centered parchment scroll
        scroll_w = min(900, max(380, int(screen_w * 0.75)))
        scroll_h = min(560, max(280, int(screen_h * 0.80)))
        scroll_x = (screen_w - scroll_w) // 2
        scroll_y = (screen_h - scroll_h) // 2

        parchment = self._get_parchment_surface(scroll_w, scroll_h).copy()

        # 3. Fonts & palette
        label_font = get_custom_font("CinzelDecorative-Bold", max(13, int(scroll_h * 0.032)), fallback_bold=True)
        title_font = get_custom_font("CinzelDecorative-Bold", max(20, int(scroll_h * 0.055)), fallback_bold=True)
        dropcap_font = get_custom_font("CinzelDecorative-Bold", max(32, int(scroll_h * 0.095)), fallback_bold=True)
        body_font = get_custom_font("MedievalSharp", max(15, int(scroll_h * 0.036)), fallback_bold=False)
        prompt_font = get_custom_font("MedievalSharp", max(13, int(scroll_h * 0.028)), fallback_bold=False)

        ink_dark = (43, 29, 18)
        ink_muted = (112, 76, 42)
        gold_accent = (154, 112, 46)
        crimson_ink = (146, 36, 36)

        y_cursor = max(44, int(scroll_h * 0.085))
        label_surf = label_font.render(self.intro.header_label, True, ink_muted)
        parchment.blit(label_surf, ((scroll_w - label_surf.get_width()) // 2, y_cursor))
        y_cursor += label_surf.get_height() + 4

        title_surf = title_font.render(self.intro.title, True, ink_dark)
        parchment.blit(title_surf, ((scroll_w - title_surf.get_width()) // 2, y_cursor))
        y_cursor += title_surf.get_height() + 10

        # Decorative divider with central diamond
        div_half = min(220, scroll_w // 3)
        cx = scroll_w // 2
        pygame.draw.line(parchment, gold_accent, (cx - div_half, y_cursor), (cx - 10, y_cursor), 2)
        pygame.draw.line(parchment, gold_accent, (cx + 10, y_cursor), (cx + div_half, y_cursor), 2)
        diamond = [(cx, y_cursor - 5), (cx + 5, y_cursor), (cx, y_cursor + 5), (cx - 5, y_cursor)]
        pygame.draw.polygon(parchment, gold_accent, diamond)
        y_cursor += 20

        # 4. Illuminated drop cap + pre-wrapped paragraphs
        body_x = max(56, int(scroll_w * 0.08))
        max_body_w = scroll_w - body_x * 2
        revealed_count = int(self._revealed_chars)

        line_height = body_font.get_linesize() + 5
        drop_box_size = max(44, line_height * 2 + 4)
        drop_gap = 12
        indented_lines = 2

        paragraphs = self._layout_wrapped_paragraphs(
            self._full_text,
            body_font,
            max_body_w,
            first_para_indent_w=drop_box_size + drop_gap,
            indented_line_count=indented_lines,
        )

        # Render illuminated drop cap once at least 1 character is revealed
        if revealed_count >= 1 and self._full_text:
            first_char = self._full_text[0]
            drop_rect = pygame.Rect(body_x, y_cursor + 2, drop_box_size, drop_box_size)
            pygame.draw.rect(parchment, (226, 202, 152, 235), drop_rect, border_radius=4)
            pygame.draw.rect(parchment, gold_accent, drop_rect, width=2, border_radius=4)
            pygame.draw.rect(parchment, crimson_ink, drop_rect.inflate(-6, -6), width=1, border_radius=2)
            dc_surf = dropcap_font.render(first_char, True, crimson_ink)
            parchment.blit(
                dc_surf,
                (
                    drop_rect.centerx - dc_surf.get_width() // 2,
                    drop_rect.centery - dc_surf.get_height() // 2 - 1,
                ),
            )

        consumed = 1  # Index 0 is rendered as the illuminated drop cap above
        for p_idx, p_lines in enumerate(paragraphs):
            for l_idx, line in enumerate(p_lines):
                if consumed >= revealed_count:
                    break

                is_indented = p_idx == 0 and l_idx < indented_lines
                line_x = body_x + (drop_box_size + drop_gap if is_indented else 0)
                line_len = len(line)
                visible_len = min(line_len, revealed_count - consumed)
                visible_str = line[:visible_len]
                if visible_str:
                    line_surf = body_font.render(visible_str, True, ink_dark)
                    parchment.blit(line_surf, (line_x, y_cursor))

                is_last_line = l_idx == len(p_lines) - 1
                sep_len = 2 if (is_last_line and p_idx < len(paragraphs) - 1) else (0 if is_last_line else 1)
                consumed += line_len + sep_len
                y_cursor += line_height

            if consumed >= revealed_count:
                break
            if p_idx < len(paragraphs) - 1:
                y_cursor += line_height // 2

        # 5. Footer prompt
        prompt_text = (
            "Press SPACE / ENTER to continue"
            if self.is_complete()
            else "Press SPACE / ENTER to skip"
        )
        pulse = 0.65 + 0.35 * math.sin(self._cursor_blink * 3.5)
        prompt_surf = prompt_font.render(prompt_text, True, ink_muted)
        prompt_surf.set_alpha(int(255 * pulse))
        parchment.blit(
            prompt_surf,
            ((scroll_w - prompt_surf.get_width()) // 2, scroll_h - max(42, int(scroll_h * 0.085))),
        )

        if alpha < 1.0:
            parchment.set_alpha(int(255 * alpha))
        screen.blit(parchment, (scroll_x, scroll_y))

    @staticmethod
    def _layout_wrapped_paragraphs(
        full_text: str,
        font: pygame.font.Font,
        max_width: int,
        first_para_indent_w: int = 0,
        indented_line_count: int = 0,
    ) -> list[list[str]]:
        """Pre-wrap full_text into paragraphs, skipping index 0 (rendered as illuminated drop cap)."""
        if not full_text:
            return []

        raw_paragraphs = full_text.split("\n\n")
        paragraphs: list[list[str]] = []

        for p_idx, para in enumerate(raw_paragraphs):
            # First character of paragraph 0 is rendered inside the illuminated drop-cap box
            text_for_wrap = para[1:] if p_idx == 0 and len(para) > 0 else para
            words = text_for_wrap.split(" ") if text_for_wrap else []
            lines: list[str] = []
            current: list[str] = []

            for word in words:
                line_idx = len(lines)
                avail_w = (
                    max(80, max_width - first_para_indent_w)
                    if (p_idx == 0 and line_idx < indented_line_count)
                    else max_width
                )
                candidate = " ".join(current + [word])
                w, _ = font.size(candidate)
                if w <= avail_w or not current:
                    current.append(word)
                else:
                    lines.append(" ".join(current))
                    current = [word]
            if current:
                lines.append(" ".join(current))
            paragraphs.append(lines)
        return paragraphs
