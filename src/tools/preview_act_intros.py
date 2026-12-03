"""CLI previewer for all 6 Act introduction parchment chronicles.

Usage:
    uv run python -m src.tools.preview_act_intros
    uv run python -m src.tools.preview_act_intros --act act2
"""

from __future__ import annotations

import argparse
import sys

import pygame

from src.data.story.act_intros import ACT_INTRO_ORDER, ACT_INTROS
from src.frontends.pygame_ce.music_engine import DynamicMusicEngine
from src.frontends.pygame_ce.views.act_intro_overlay import ActIntroOverlay


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Preview Act introduction parchment chronicles.")
    parser.add_argument(
        "--act",
        choices=ACT_INTRO_ORDER,
        default=None,
        help="Start previewing from a specific Act intro id (default: play all in order).",
    )
    args = parser.parse_args(argv)

    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
    pygame.display.set_caption("Act Intro Parchment Preview — The Rise of Aethelgard")
    clock = pygame.time.Clock()

    music_engine = DynamicMusicEngine()
    overlay = ActIntroOverlay(music_engine=music_engine)

    start_idx = ACT_INTRO_ORDER.index(args.act) if args.act else 0
    idx = start_idx
    overlay.start(ACT_INTROS[ACT_INTRO_ORDER[idx]])

    running = True
    while running:
        dt = min(0.05, clock.tick(60) / 1000.0)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    idx = (idx + 1) % len(ACT_INTRO_ORDER)
                    overlay.start(ACT_INTROS[ACT_INTRO_ORDER[idx]])
                    continue
                if event.key == pygame.K_LEFT:
                    idx = (idx - 1) % len(ACT_INTRO_ORDER)
                    overlay.start(ACT_INTROS[ACT_INTRO_ORDER[idx]])
                    continue
                if event.key == pygame.K_ESCAPE:
                    running = False
                    break
            overlay.handle_event(event)

        overlay.update(dt)
        if not overlay.active:
            if args.act:
                running = False
            else:
                idx += 1
                if idx >= len(ACT_INTRO_ORDER):
                    running = False
                else:
                    overlay.start(ACT_INTROS[ACT_INTRO_ORDER[idx]])

        screen.fill((5, 4, 8))
        overlay.draw(screen)
        pygame.display.flip()

    overlay._stop_voiceover()
    music_engine.clear_music_ducking()
    music_engine.stop()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
