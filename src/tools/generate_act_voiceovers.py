"""Generate deep epic male voiceovers for all Act introductions via edge-tts + ffmpeg.

Usage:
    uv run python -m src.tools.generate_act_voiceovers
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Final

from src.data.story.act_intros import ACT_INTRO_ORDER, ACT_INTROS, ActIntro

_PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
_OUTPUT_DIR: Final[Path] = _PROJECT_ROOT / "assets" / "voiceovers" / "act_intros"

_SPOKEN_HEADERS: Final[dict[str, str]] = {
    "ACT I": "Act One.",
    "ACT II": "Act Two.",
    "ACT III": "Act Three.",
    "ACT IV": "Act Four.",
    "ACT V": "Act Five.",
    "EPILOGUE": "Epilogue.",
}

DEFAULT_VOICE: Final[str] = "en-GB-RyanNeural"
DEFAULT_PITCH: Final[str] = "-14Hz"
DEFAULT_RATE: Final[str] = "-10%"
_FFMPEG_FILTER: Final[str] = (
    "equalizer=f=115:t=q:w=1.2:g=3.5,"
    "equalizer=f=6500:t=q:w=2.0:g=-2.0,"
    "aecho=0.8:0.88:38:0.10,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=180,"
    "loudnorm=I=-15:TP=-1.5:LRA=10"
)


def build_spoken_script(intro: ActIntro) -> str:
    """Build natural English narration text from an ActIntro."""
    spoken_header = _SPOKEN_HEADERS.get(intro.header_label, f"{intro.header_label}.")
    return f"{spoken_header} {intro.title}.\n\n" + "\n\n".join(intro.paragraphs)


def _find_edge_tts_cmd() -> list[str]:
    if shutil.which("edge-tts"):
        return ["edge-tts"]
    if shutil.which("uvx"):
        return ["uvx", "edge-tts"]
    raise RuntimeError("Neither 'edge-tts' nor 'uvx' was found on PATH.")


def generate_voiceover(
    intro: ActIntro,
    output_dir: Path = _OUTPUT_DIR,
    voice: str = DEFAULT_VOICE,
    pitch: str = DEFAULT_PITCH,
    rate: str = DEFAULT_RATE,
) -> Path:
    """Synthesize and master a single ActIntro voiceover to OGG Vorbis."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_ogg = output_dir / f"{intro.id}.ogg"
    script = build_spoken_script(intro)

    ffmpeg_exe = shutil.which("ffmpeg")
    if not ffmpeg_exe:
        raise RuntimeError("ffmpeg executable not found on PATH.")

    edge_cmd = _find_edge_tts_cmd()

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        txt_file = tmp_path / f"{intro.id}.txt"
        raw_mp3 = tmp_path / f"{intro.id}_raw.mp3"
        txt_file.write_text(script, encoding="utf-8")

        tts_args = [
            *edge_cmd,
            "--voice",
            voice,
            f"--pitch={pitch}",
            f"--rate={rate}",
            "-f",
            str(txt_file),
            "--write-media",
            str(raw_mp3),
            "--no-progress",
        ]
        subprocess.run(tts_args, check=True)

        ffmpeg_args = [
            ffmpeg_exe,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(raw_mp3),
            "-af",
            _FFMPEG_FILTER,
            "-c:a",
            "libvorbis",
            "-q:a",
            "5",
            "-ar",
            "44100",
            str(out_ogg),
        ]
        subprocess.run(ffmpeg_args, check=True)

    return out_ogg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Act intro voiceover OGG assets.")
    parser.add_argument(
        "--act",
        choices=ACT_INTRO_ORDER,
        default=None,
        help="Generate only a single Act intro (default: all 6).",
    )
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    parser.add_argument("--pitch", default=DEFAULT_PITCH)
    parser.add_argument("--rate", default=DEFAULT_RATE)
    args = parser.parse_args(argv)

    targets = (args.act,) if args.act else ACT_INTRO_ORDER
    for intro_id in targets:
        intro = ACT_INTROS[intro_id]
        out_path = generate_voiceover(
            intro,
            voice=args.voice,
            pitch=args.pitch,
            rate=args.rate,
        )
        size_kb = out_path.stat().st_size / 1024.0
        print(f"Generated {out_path.relative_to(_PROJECT_ROOT)} ({size_kb:.1f} KB)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
