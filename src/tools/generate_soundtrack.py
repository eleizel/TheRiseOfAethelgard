"""Generate a classic JRPG orchestral soundtrack via Gemini API (Lyria 3.5) + ffmpeg.

Usage:
    uv run --with "google-genai>=3.5.0" python -m src.tools.generate_soundtrack --track combat_01 --output-dir assets/music/preview --keep-mp3
    uv run --with "google-genai>=3.5.0" python -m src.tools.generate_soundtrack --all --workers 3
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Final

_PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
_DEFAULT_OUTPUT_DIR: Final[Path] = _PROJECT_ROOT / "assets" / "music"
DEFAULT_MODEL: Final[str] = "lyria-3.5"

_WARM_MIX_GUARD: Final[str] = (
    "Warm, velvety concert-hall orchestral mix anchored in rich low-mid cello, viola, and "
    "French horn harmonies; smooth mellow highs, never shrill, never harsh or piercing. "
    "Purely acoustic and symphonic classic JRPG instrumentation, NO distorted electric guitars, "
    "NO modern heavy metal drums. "
    "Strictly instrumental only, no vocals, no singing, no lyrics, no spoken words."
)

_WARM_EQ_FILTER: Final[str] = (
    "equalizer=f=220:t=q:w=1.0:g=1.8,"
    "equalizer=f=3600:t=q:w=1.4:g=-2.8,"
    "treble=g=-3.0:f=7500:t=s"
)


@dataclass(frozen=True)
class TrackSpec:
    """Metadata and musical direction prompt for a single soundtrack piece."""

    id: str
    context: str
    title: str
    prompt: str


SOUNDTRACK_CATALOG: Final[dict[str, TrackSpec]] = {
    "welcome_01": TrackSpec(
        id="welcome_01",
        context="welcome",
        title="Crown of Aethelgard (Main Overture)",
        prompt=(
            "Noble classic fantasy JRPG orchestral overture at 76 BPM in D major. "
            "[Intro] Warm solo grand piano and mellow concert harp arpeggios, intimate and timeless. "
            "[Theme A] Expressive cello and warm oboe carry a memorable heroic melody. "
            "[Theme B] Lush velvety full string section and noble French horns swell into a sweeping, "
            "cinematic crescendo with soft orchestral cymbals and deep timpani. "
            "[Outro] Resolves gently back to warm grand piano and harp. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "welcome_02": TrackSpec(
        id="welcome_02",
        context="welcome",
        title="Prelude of the Wellsprings",
        prompt=(
            "Ethereal classic fantasy JRPG title screen prelude at 80 BPM in A major. "
            "[Intro] Flowing warm concert harp arpeggios and soft grand piano. "
            "[Main Section] Lyrical cello and warm wooden alto flute duet over velvety sustained "
            "string harmonies and mellow French horns, evoking ancient legends and dawn light. "
            "[Outro] Peaceful harmonic fade on harp and warm strings. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "town_01": TrackSpec(
        id="town_01",
        context="town",
        title="Sunlit Oakhaven",
        prompt=(
            "Warm pastoral fantasy JRPG village chamber music at 92 BPM in G major. "
            "[Intro] Fingerpicked nylon-string acoustic guitar and warm concert harp accompaniment. "
            "[Main Theme] Nostalgic, gentle melody played by warm wooden alto flute and mellow oboe, "
            "supported by rich cello counterpoint and soft pizzicato strings. "
            "Cozy, sunlit medieval village warmth. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "town_02": TrackSpec(
        id="town_02",
        context="town",
        title="Hearth and Lanterns",
        prompt=(
            "Gentle medieval fantasy tavern and town square acoustic piece at 90 BPM in D major. "
            "[Intro] Warm acoustic guitar and soft upright bass. "
            "[Main Theme] Comforting lyrical viola and cello duet trading phrases with gentle "
            "acoustic mandolin and warm chamber strings. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "exploration_01": TrackSpec(
        id="exploration_01",
        context="exploration",
        title="Winds Over Briarwood",
        prompt=(
            "Sweeping classic JRPG frontier adventure orchestral theme at 112 BPM in E minor shifting to G major. "
            "[Intro] Rhythmic nylon-string acoustic guitar and mellow harp pulse with soft travel snare. "
            "[Theme A] Expressive oboe and warm mid-register strings melody full of wonder and determination. "
            "[Theme B] Rich viola, cello, and noble French horn harmonies. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "exploration_02": TrackSpec(
        id="exploration_02",
        context="exploration",
        title="Road to Amberfell",
        prompt=(
            "Melodic classic fantasy RPG overworld journey theme at 116 BPM in D Dorian. "
            "[Intro] Warm acoustic guitar ostinato and marching cello pizzicato strings. "
            "[Theme A] Adventurous mid-range wooden flute and French horn melody over warm string harmonies. "
            "[Bridge] Reflective warm grand piano and cello interlude before returning to the main theme. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "dungeon_01": TrackSpec(
        id="dungeon_01",
        context="dungeon",
        title="Rooted Hollows",
        prompt=(
            "Mysterious subterranean ruins and ancient forest dungeon theme at 86 BPM in C minor. "
            "[Intro] Deep bowed cello ostinato and muted harp notes. "
            "[Main Section] Haunting warm grand piano and mellow bass clarinet motif over dark pizzicato "
            "strings and subtle warm low analog synth pad undertone. Tense, atmospheric, and ancient. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "dungeon_02": TrackSpec(
        id="dungeon_02",
        context="dungeon",
        title="Sanctum of Broken Light",
        prompt=(
            "Solemn, suspenseful classic JRPG cathedral crypt and ancient temple theme at 84 BPM in D minor. "
            "[Intro] Resonant warm low pipe organ pedal and soft distant timpani. "
            "[Main Section] Melancholic solo viola and warm echoing piano motif with mellow cello "
            "and dark woodwind harmonies building quiet tension. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "combat_01": TrackSpec(
        id="combat_01",
        context="combat",
        title="Oath and Steel",
        prompt=(
            "Energetic heroic classic JRPG orchestral battle theme at 148 BPM in D minor. "
            "[Intro] Urgent cello and viola ostinato, deep resonant timpani, and noble French horn fanfare. "
            "[Main Theme A] Memorable heroic melody led by full rich string ensemble and warm French horns "
            "over nimble grand piano arpeggios, crisp orchestral snare, and driving bass. "
            "[Heroic Bridge] Dramatic orchestral bridge with trombones and cello counterpoint. "
            "[Climax Theme B] Full velvety symphonic reprise resolving cleanly for looping. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "combat_02": TrackSpec(
        id="combat_02",
        context="combat",
        title="Blades of the Frontier",
        prompt=(
            "Brisk classic JRPG chamber-orchestral battle theme at 152 BPM in E minor. "
            "[Intro] Driving staccato cellos, violas, and warm grand piano chords. "
            "[Main Theme A] Adventurous melody carried by warm oboe, alto flute, and full strings over "
            "melodic bass, orchestral snare, and deep timpani. "
            "[Bridge] Warm brass counter-melody bridge. "
            "[Climax] Energetic, rich orchestral climax. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "boss_01": TrackSpec(
        id="boss_01",
        context="boss",
        title="Warden of the Blight",
        prompt=(
            "Dramatic grand symphonic JRPG boss battle theme at 154 BPM in F minor. "
            "[Intro] Thunderous deep timpani, rich warm pipe organ chords, and urgent low-mid string ostinato. "
            "[Main Theme A] Tragic heroic melody on full cellos, violins, and powerful French horns and "
            "trombones with virtuosic grand piano passages. "
            "[Bridge] Tense cello and organ breakdown surging into a grand symphonic brass climax. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
    "boss_02": TrackSpec(
        id="boss_02",
        context="boss",
        title="Emissary of the Void",
        prompt=(
            "Epic final-act symphonic JRPG boss battle theme at 158 BPM in C minor. "
            "[Intro] Dramatic low pipe organ motif answered by warm orchestral brass (French horns, "
            "trombones, tuba) and deep timpani. "
            "[Main Theme A] Relentless sweeping string ensemble, emotive grand piano runs, and rich "
            "orchestral counterpoint. "
            "[Climax] Monumental, warm symphonic peak. "
            f"{_WARM_MIX_GUARD}"
        ),
    ),
}


def _load_gemini_api_key() -> str:
    """Resolve GEMINI_API_KEY from environment or ~/.env without ever logging its value."""
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    for env_path in (Path.home() / ".env", _PROJECT_ROOT / ".env"):
        if not env_path.is_file():
            continue
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.lstrip("\ufeff").strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            if key.strip() == "GEMINI_API_KEY":
                cleaned = value.strip().strip('"').strip("'")
                if cleaned:
                    return cleaned

    raise RuntimeError(
        "GEMINI_API_KEY not found in environment, ~/.env, or project .env."
    )


def _find_ffmpeg_tools() -> tuple[str, str]:
    ffmpeg_exe = shutil.which("ffmpeg")
    if not ffmpeg_exe:
        raise RuntimeError("ffmpeg executable not found on PATH.")
    ffprobe_exe = shutil.which("ffprobe")
    if not ffprobe_exe:
        candidate = Path(ffmpeg_exe).with_name(
            "ffprobe.exe" if sys.platform == "win32" else "ffprobe"
        )
        if candidate.is_file():
            ffprobe_exe = str(candidate)
    if not ffprobe_exe:
        raise RuntimeError("ffprobe executable not found on PATH.")
    return ffmpeg_exe, ffprobe_exe


def _probe_duration(ffprobe_exe: str, media_path: Path) -> float:
    proc = subprocess.run(
        [
            ffprobe_exe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(media_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    payload = json.loads(proc.stdout)
    return float(payload["format"]["duration"])


def _extract_audio_bytes(interaction: object) -> bytes:
    output_audio = getattr(interaction, "output_audio", None)
    if output_audio is not None and getattr(output_audio, "data", None):
        data = output_audio.data
        return base64.b64decode(data) if isinstance(data, str) else bytes(data)

    for step in getattr(interaction, "steps", None) or []:
        for item in getattr(step, "content", None) or []:
            if getattr(item, "type", None) == "audio" and getattr(item, "data", None):
                data = item.data
                return base64.b64decode(data) if isinstance(data, str) else bytes(data)

    status = getattr(interaction, "status", "unknown")
    text = getattr(interaction, "output_text", None)
    raise RuntimeError(
        f"Lyria response contained no audio payload (status={status}, output_text={text!r})."
    )


def generate_track(
    spec: TrackSpec,
    output_dir: Path = _DEFAULT_OUTPUT_DIR,
    model: str = DEFAULT_MODEL,
    keep_mp3: bool = False,
    max_attempts: int = 3,
) -> tuple[Path, Path | None, float]:
    """Generate and master a single soundtrack track to OGG Vorbis (and optional MP3)."""
    from google import genai  # Lazy import so game runtime does not require google-genai

    api_key = _load_gemini_api_key()
    ffmpeg_exe, ffprobe_exe = _find_ffmpeg_tools()

    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    last_exc: Exception | None = None
    audio_bytes: bytes | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            interaction = client.interactions.create(
                model=model,
                input=spec.prompt,
            )
            audio_bytes = _extract_audio_bytes(interaction)
            break
        except Exception as exc:
            last_exc = exc
            if attempt < max_attempts:
                delay = 3 * (2 ** (attempt - 1))
                print(
                    f"  [retry {attempt}/{max_attempts - 1}] {spec.id} failed ({exc}); "
                    f"waiting {delay}s...",
                    flush=True,
                )
                time.sleep(delay)

    if audio_bytes is None:
        raise RuntimeError(f"Failed to generate {spec.id} after {max_attempts} attempts: {last_exc}")

    output_dir.mkdir(parents=True, exist_ok=True)
    out_ogg = output_dir / f"{spec.id}.ogg"
    out_mp3 = (output_dir / f"{spec.id}.mp3") if keep_mp3 else None

    with tempfile.TemporaryDirectory() as tmp_dir:
        raw_path = Path(tmp_dir) / f"{spec.id}_raw.mp3"
        raw_path.write_bytes(audio_bytes)
        duration = _probe_duration(ffprobe_exe, raw_path)
        fade_out_start = max(0.0, duration - 1.5)
        filter_chain = (
            f"{_WARM_EQ_FILTER},"
            "loudnorm=I=-16:TP=-1.5:LRA=11,"
            "afade=t=in:st=0:d=0.25,"
            f"afade=t=out:st={fade_out_start:.3f}:d=1.5"
        )

        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                str(raw_path),
                "-af",
                filter_chain,
                "-c:a",
                "libvorbis",
                "-q:a",
                "6",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(out_ogg),
            ],
            check=True,
        )

        if out_mp3 is not None:
            subprocess.run(
                [
                    ffmpeg_exe,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-i",
                    str(raw_path),
                    "-af",
                    filter_chain,
                    "-c:a",
                    "libmp3lame",
                    "-q:a",
                    "2",
                    "-ar",
                    "44100",
                    "-ac",
                    "2",
                    str(out_mp3),
                ],
                check=True,
            )

    return out_ogg, out_mp3, duration


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate JRPG soundtrack assets via Lyria 3.5.")
    parser.add_argument(
        "--track",
        action="append",
        choices=tuple(SOUNDTRACK_CATALOG.keys()),
        help="Track ID to generate (repeatable).",
    )
    parser.add_argument(
        "--context",
        choices=("welcome", "town", "exploration", "dungeon", "combat", "boss"),
        help="Generate all tracks for a given context.",
    )
    parser.add_argument("--all", action="store_true", help="Generate all 12 soundtrack tracks.")
    parser.add_argument("--list", action="store_true", help="List available track IDs and exit.")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--output-dir", type=Path, default=_DEFAULT_OUTPUT_DIR)
    parser.add_argument("--workers", type=int, default=1, help="Parallel generation workers.")
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip tracks whose target .ogg already exists.",
    )
    parser.add_argument(
        "--keep-mp3",
        action="store_true",
        help="Also save a mastered MP3 alongside the OGG file.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for spec in SOUNDTRACK_CATALOG.values():
            print(f"{spec.id:16s} [{spec.context:11s}] {spec.title}")
        return 0

    selected_ids: list[str] = []
    if args.all:
        selected_ids = list(SOUNDTRACK_CATALOG.keys())
    else:
        if args.track:
            selected_ids.extend(args.track)
        if args.context:
            selected_ids.extend(
                spec.id for spec in SOUNDTRACK_CATALOG.values() if spec.context == args.context
            )

    if not selected_ids:
        parser.error("Specify --track, --context, --all, or --list.")

    unique_ids = list(dict.fromkeys(selected_ids))
    if args.skip_existing:
        unique_ids = [
            tid for tid in unique_ids if not (args.output_dir / f"{tid}.ogg").is_file()
        ]
        if not unique_ids:
            print("All selected tracks already exist.")
            return 0

    def _run_one(track_id: str) -> str:
        spec = SOUNDTRACK_CATALOG[track_id]
        print(f"Generating {spec.id} ({spec.title}) with {args.model}...", flush=True)
        out_ogg, out_mp3, duration = generate_track(
            spec=spec,
            output_dir=args.output_dir,
            model=args.model,
            keep_mp3=args.keep_mp3,
        )
        size_kb = out_ogg.stat().st_size / 1024.0
        msg = f"  -> {out_ogg} ({duration:.1f}s, {size_kb:.1f} KB)"
        if out_mp3 is not None:
            msg += f" + {out_mp3.name}"
        return msg

    workers = max(1, args.workers)
    if workers == 1 or len(unique_ids) == 1:
        for track_id in unique_ids:
            print(_run_one(track_id), flush=True)
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_run_one, tid): tid for tid in unique_ids}
            for fut in as_completed(futures):
                print(fut.result(), flush=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
