"""Local Media Intelligence: FFprobe metadata, silence detection, beats, and local transcripts."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from typing import Any


_SILENCE_START_RE = re.compile(r"silence_start:\s*([0-9]+(?:\.[0-9]+)?)")
_SILENCE_END_RE = re.compile(
    r"silence_end:\s*([0-9]+(?:\.[0-9]+)?)\s*\|\s*silence_duration:\s*([0-9]+(?:\.[0-9]+)?)"
)


@dataclass(frozen=True)
class MediaProbe:
    """Video and audio technical metadata extracted via ``ffprobe``."""

    path: str
    duration_s: float
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str
    sample_rate: int
    audio_channels: int
    file_size_bytes: int

    def to_dict(self) -> dict[str, Any]:
        """Serialize probe fields to a plain dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class SilenceInterval:
    """Detected dead-air span produced by FFmpeg ``silencedetect``."""

    start: float
    end: float
    duration: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize silence span to a plain dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class EnergyBeat:
    """Editorial beat marker aligned to speech onsets and story-arc phases."""

    time_s: float
    role: str
    label: str
    energy_score: float

    def to_dict(self) -> dict[str, Any]:
        """Serialize beat marker to a plain dictionary."""
        return asdict(self)


@dataclass(frozen=True)
class WordToken:
    """Single word with millisecond-accurate start/end timestamps."""

    word: str
    start: float
    end: float
    confidence: float = 0.98

    def to_dict(self) -> dict[str, Any]:
        """Serialize token to a plain dictionary."""
        return asdict(self)


def find_binary(name: str) -> str | None:
    """Locate an executable on ``PATH`` or common macOS/Linux/Pixi install prefixes."""
    found = shutil.which(name)
    if found:
        return found
    for prefix in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"):
        candidate = Path(prefix) / name
        if candidate.exists() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def probe_ffmpeg_filters(ffmpeg_bin: str | None = None) -> set[str]:
    """Return the set of filter names supported by the local ``ffmpeg`` binary."""
    exe = ffmpeg_bin or find_binary("ffmpeg")
    if not exe:
        return set()
    proc = subprocess.run(
        [exe, "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        check=False,
    )
    filters: set[str] = set()
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 3 and len(parts[0]) <= 4 and "->" in parts[2]:
            filters.add(parts[1])
    return filters


def _parse_fps(rate_str: str | None) -> float:
    """Convert FFprobe rational frame rate strings like ``30000/1001`` to float."""
    if not rate_str or rate_str in ("0/0", "N/A"):
        return 30.0
    if "/" in rate_str:
        num, _, den = rate_str.partition("/")
        try:
            den_f = float(den)
            return round(float(num) / den_f, 3) if den_f else 30.0
        except ValueError:
            return 30.0
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return 30.0


def probe_media(media_path: Path) -> MediaProbe:
    """Run ``ffprobe`` on a media file and extract normalized stream metadata."""
    ffprobe_bin = find_binary("ffprobe")
    if not ffprobe_bin:
        raise RuntimeError("ffprobe not found on PATH; install ffmpeg or run via pixi.")
    resolved = Path(media_path).expanduser().resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"Media file not found: {resolved}")

    proc = subprocess.run(
        [
            ffprobe_bin,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(resolved),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    streams = payload.get("streams", [])
    fmt = payload.get("format", {})

    vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
    astream = next((s for s in streams if s.get("codec_type") == "audio"), {})

    duration_s = float(fmt.get("duration") or vstream.get("duration") or astream.get("duration") or 0.0)
    return MediaProbe(
        path=str(resolved),
        duration_s=round(duration_s, 3),
        width=int(vstream.get("width") or 0),
        height=int(vstream.get("height") or 0),
        fps=_parse_fps(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate")),
        video_codec=str(vstream.get("codec_name") or "none"),
        audio_codec=str(astream.get("codec_name") or "none"),
        sample_rate=int(astream.get("sample_rate") or 48000),
        audio_channels=int(astream.get("channels") or 2),
        file_size_bytes=resolved.stat().st_size,
    )


def detect_silences(
    media_path: Path,
    noise_db: float = -30.0,
    min_duration_s: float = 0.45,
    total_duration_s: float | None = None,
) -> list[SilenceInterval]:
    """Detect quiet intervals using FFmpeg's ``silencedetect`` audio filter."""
    ffmpeg_bin = find_binary("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg or run via pixi.")

    proc = subprocess.run(
        [
            ffmpeg_bin,
            "-hide_banner",
            "-i",
            str(media_path),
            "-af",
            f"silencedetect=noise={noise_db}dB:d={min_duration_s}",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    silences: list[SilenceInterval] = []
    pending_start: float | None = None
    for line in proc.stderr.splitlines():
        m_start = _SILENCE_START_RE.search(line)
        if m_start:
            pending_start = float(m_start.group(1))
            continue
        m_end = _SILENCE_END_RE.search(line)
        if m_end:
            end_s = float(m_end.group(1))
            dur_s = float(m_end.group(2))
            start_s = pending_start if pending_start is not None else max(0.0, end_s - dur_s)
            silences.append(
                SilenceInterval(
                    start=round(start_s, 3),
                    end=round(end_s, 3),
                    duration=round(end_s - start_s, 3),
                )
            )
            pending_start = None

    if pending_start is not None and total_duration_s is not None and total_duration_s > pending_start:
        dur = total_duration_s - pending_start
        if dur >= min_duration_s * 0.8:
            silences.append(
                SilenceInterval(
                    start=round(pending_start, 3),
                    end=round(total_duration_s, 3),
                    duration=round(dur, 3),
                )
            )
    return silences


def detect_energy_beats(
    duration_s: float,
    silences: list[SilenceInterval],
) -> list[EnergyBeat]:
    """Derive narrative story-arc beat markers from speech resumption boundaries."""
    onsets: list[float] = [0.0]
    for s in silences:
        if s.end < duration_s - 0.25:
            onsets.append(round(s.end, 3))

    roles = ["hook", "problem", "proof", "payoff"]
    beats: list[EnergyBeat] = []
    for idx, t_s in enumerate(onsets):
        role = roles[min(idx, len(roles) - 1)]
        if idx == len(onsets) - 1 and idx >= 2:
            role = "payoff"
        beats.append(
            EnergyBeat(
                time_s=round(t_s, 3),
                role=role,
                label=f"{role.title()} Beat {idx + 1}",
                energy_score=round(0.95 - min(idx * 0.06, 0.25), 2),
            )
        )
    return beats


def transcribe_words(
    media_path: Path,
    transcript_path: Path | None = None,
    duration_s: float = 8.0,
    silences: list[SilenceInterval] | None = None,
) -> tuple[list[WordToken], str]:
    """Load word-level timestamps from sidecar JSON, local ``faster-whisper``, or speech fallback.

    Runs 100% locally with zero network API calls.
    """
    resolved = Path(media_path).expanduser().resolve()
    candidates: list[Path] = []
    if transcript_path:
        candidates.append(Path(transcript_path).expanduser().resolve())
    candidates.append(resolved.with_suffix(".transcript.json"))
    candidates.append(resolved.parent / f"{resolved.stem}.transcript.json")

    for cand in candidates:
        if cand.exists():
            raw = json.loads(cand.read_text(encoding="utf-8"))
            items = raw.get("words", raw) if isinstance(raw, dict) else raw
            words = [
                WordToken(
                    word=str(w["word"]).strip(),
                    start=round(float(w["start"]), 3),
                    end=round(float(w["end"]), 3),
                    confidence=round(float(w.get("confidence", 0.99)), 3),
                )
                for w in items
                if str(w.get("word", "")).strip()
            ]
            return words, "sidecar-json"

    # Optional local faster-whisper integration (runs fully offline on RTX PRO 5000 / CPU)
    try:
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]

        model_size = os.environ.get("FRAMECRAFT_WHISPER_MODEL", "base")
        device = os.environ.get("FRAMECRAFT_WHISPER_DEVICE", "auto")
        model = WhisperModel(model_size, device=device)
        segments, _info = model.transcribe(str(resolved), word_timestamps=True)
        words_fw: list[WordToken] = []
        for seg in segments:
            for w in getattr(seg, "words", None) or []:
                token = str(getattr(w, "word", "")).strip()
                if token:
                    words_fw.append(
                        WordToken(
                            word=token,
                            start=round(float(w.start), 3),
                            end=round(float(w.end), 3),
                            confidence=round(float(getattr(w, "probability", 0.95)), 3),
                        )
                    )
        if words_fw:
            return words_fw, "faster-whisper"
    except Exception:
        pass

    # Deterministic speech-cadence fallback when no transcript or Whisper model is present
    active_spans: list[tuple[float, float]] = []
    cursor = 0.0
    for s in silences or []:
        if s.start > cursor + 0.2:
            active_spans.append((cursor, s.start))
        cursor = max(cursor, s.end)
    if duration_s > cursor + 0.2:
        active_spans.append((cursor, duration_s))
    if not active_spans:
        active_spans = [(0.1, max(0.5, duration_s - 0.1))]

    default_phrase = [
        "FrameCraft",
        "local",
        "AI",
        "video",
        "studio",
        "editing",
        "fast",
        "on",
        "RTX",
        "Pro.",
    ]
    tokens: list[WordToken] = []
    word_idx = 0
    for span_start, span_end in active_spans:
        span_dur = max(0.3, span_end - span_start)
        count = max(2, min(5, int(span_dur * 2.5)))
        step = span_dur / count
        for i in range(count):
            w_start = round(span_start + i * step, 3)
            w_end = round(span_start + (i + 0.88) * step, 3)
            tokens.append(
                WordToken(
                    word=default_phrase[word_idx % len(default_phrase)],
                    start=w_start,
                    end=w_end,
                    confidence=0.85,
                )
            )
            word_idx += 1
    return tokens, "energy-fallback"


def generate_sample_footage(
    output_dir: Path,
    duration_s: float = 8.0,
    fps: int = 30,
) -> dict[str, Any]:
    """Synthesize a real 1920x1080 sample A-roll MP4, music bed, and word transcript via FFmpeg.

    Includes intentional silence pauses so ``silencedetect`` and automatic jump-cutting
    are genuinely exercised end-to-end without requiring external footage.
    """
    ffmpeg_bin = find_binary("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg or run via pixi.")

    out_dir = Path(output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    video_path = out_dir / "sample_aroll.mp4"
    music_path = out_dir / "sample_music.wav"
    transcript_path = out_dir / "sample_aroll.transcript.json"

    filters = probe_ffmpeg_filters(ffmpeg_bin)
    dur_s = max(4.0, float(duration_s))

    # Build a crisp Obsidian dark studio visual card with subtle violet animated accent sweep
    vf_parts = [
        "drawbox=x=0:y=0:w=iw:h=ih:color=#07070B@1.0:t=fill",
        "drawbox=x=120:y=120:w=1680:h=840:color=#11111A@1.0:t=fill",
        "drawbox=x=120:y=120:w=1680:h=8:color=#A78BFA@1.0:t=fill",
        "drawbox=x=120:y=952:w=1680:h=4:color=#272736@1.0:t=fill",
        # Animated studio waveform / level accent bars synced to the 3 speech windows
        "drawbox=x=200:y=380:w=420:h=160:color=#181826@1.0:t=fill:enable='between(t,0.05,1.75)'",
        "drawbox=x=200:y=380:w=10:h=160:color=#A78BFA@1.0:t=fill:enable='between(t,0.05,1.75)'",
        "drawbox=x=750:y=380:w=420:h=160:color=#181826@1.0:t=fill:enable='between(t,2.55,4.65)'",
        "drawbox=x=750:y=380:w=10:h=160:color=#38BDF8@1.0:t=fill:enable='between(t,2.55,4.65)'",
        "drawbox=x=1300:y=380:w=420:h=160:color=#181826@1.0:t=fill:enable='between(t,5.45,7.45)'",
        "drawbox=x=1300:y=380:w=10:h=160:color=#76B900@1.0:t=fill:enable='between(t,5.45,7.45)'",
    ]
    if "drawtext" in filters:
        vf_parts.append(
            "drawtext=text='FRAMECRAFT STUDIO // RAW A-ROLL CAMERA':x=180:y=175:"
            "fontsize=38:fontcolor=#F4F4F6"
        )
        vf_parts.append(
            "drawtext=text='DELL PRO MAX MOBILE  |  RTX PRO 5000 24GB  |  PPLX 27B LOCAL':"
            "x=180:y=232:fontsize=24:fontcolor=#A78BFA"
        )
        vf_parts.append(
            "drawtext=text='ACT 1  HOOK':x=235:y=442:fontsize=34:fontcolor=#F4F4F6:"
            "enable='between(t,0.05,1.75)'"
        )
        vf_parts.append(
            "drawtext=text='ACT 2  PROOF':x=785:y=442:fontsize=34:fontcolor=#F4F4F6:"
            "enable='between(t,2.55,4.65)'"
        )
        vf_parts.append(
            "drawtext=text='ACT 3  PAYOFF':x=1335:y=442:fontsize=34:fontcolor=#F4F4F6:"
            "enable='between(t,5.45,7.45)'"
        )
    vf_chain = ",".join(vf_parts)

    # Synthesize 3 speech-cadence harmonic bursts with real dead-air silences between them:
    # Active windows: [0.05..1.75], [2.55..4.65], [5.45..7.45]
    # Silence gaps:   [1.75..2.55] (0.80s), [4.65..5.45] (0.80s), [7.45..8.00] (0.55s)
    audio_expr = (
        "(between(t,0.05,1.75)+between(t,2.55,4.65)+between(t,5.45,7.45))*"
        "(0.28*sin(2*PI*220*t)+0.16*sin(2*PI*440*t)+0.08*sin(2*PI*660*t))*"
        "(0.65+0.35*sin(2*PI*4.5*t))"
    )

    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"color=c=#07070B:s=1920x1080:r={fps}:d={dur_s}",
            "-f",
            "lavfi",
            "-i",
            f"aevalsrc=exprs='{audio_expr}':s=48000:d={dur_s}",
            "-vf",
            vf_chain,
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "22",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-ac",
            "2",
            "-shortest",
            str(video_path),
        ],
        check=True,
    )

    # Synthesize a gentle continuous ambient background music bed for sidechain ducking
    music_expr = "0.14*sin(2*PI*130.81*t)+0.10*sin(2*PI*196.0*t)+0.07*sin(2*PI*261.63*t)"
    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "lavfi",
            "-i",
            f"aevalsrc=exprs='{music_expr}':s=48000:d={dur_s}",
            "-ac",
            "2",
            str(music_path),
        ],
        check=True,
    )

    # Emit synced millisecond word-level transcript matching the 3 speech bursts
    sample_words = [
        # Act 1: Hook [0.10 .. 1.68]
        {"word": "Meet", "start": 0.10, "end": 0.32, "confidence": 0.99},
        {"word": "FrameCraft", "start": 0.34, "end": 0.72, "confidence": 0.99},
        {"word": "editing", "start": 0.75, "end": 1.05, "confidence": 0.98},
        {"word": "locally", "start": 1.08, "end": 1.38, "confidence": 0.99},
        {"word": "on", "start": 1.40, "end": 1.50, "confidence": 0.99},
        {"word": "RTX.", "start": 1.52, "end": 1.70, "confidence": 0.99},
        # Act 2: Proof [2.62 .. 4.58]
        {"word": "Zero", "start": 2.62, "end": 2.88, "confidence": 0.99},
        {"word": "cloud", "start": 2.90, "end": 3.16, "confidence": 0.99},
        {"word": "credits,", "start": 3.18, "end": 3.48, "confidence": 0.98},
        {"word": "auto", "start": 3.52, "end": 3.74, "confidence": 0.99},
        {"word": "jump", "start": 3.76, "end": 3.98, "confidence": 0.99},
        {"word": "cuts,", "start": 4.00, "end": 4.22, "confidence": 0.98},
        {"word": "Reels", "start": 4.25, "end": 4.44, "confidence": 0.99},
        {"word": "safe.", "start": 4.46, "end": 4.60, "confidence": 0.99},
        # Act 3: Payoff [5.52 .. 7.38]
        {"word": "Export", "start": 5.52, "end": 5.82, "confidence": 0.99},
        {"word": "to", "start": 5.84, "end": 5.96, "confidence": 0.99},
        {"word": "Premiere", "start": 5.98, "end": 6.32, "confidence": 0.99},
        {"word": "Pro", "start": 6.34, "end": 6.52, "confidence": 0.99},
        {"word": "or", "start": 6.54, "end": 6.66, "confidence": 0.99},
        {"word": "render", "start": 6.68, "end": 6.96, "confidence": 0.99},
        {"word": "NVENC", "start": 6.98, "end": 7.22, "confidence": 0.99},
        {"word": "MP4.", "start": 7.24, "end": 7.40, "confidence": 0.99},
    ]
    transcript_payload = {
        "schema_version": "framecraft.transcript.v1",
        "language": "en",
        "source_media": str(video_path),
        "words": sample_words,
    }
    transcript_path.write_text(json.dumps(transcript_payload, indent=2), encoding="utf-8")

    probe = probe_media(video_path)
    return {
        "media_path": str(video_path),
        "music_path": str(music_path),
        "transcript_path": str(transcript_path),
        "duration_s": probe.duration_s,
        "resolution": f"{probe.width}x{probe.height}",
        "fps": probe.fps,
        "word_count": len(sample_words),
        "file_size_bytes": probe.file_size_bytes,
    }


def ingest_media(
    media_path: Path,
    output_dir: Path | None = None,
    noise_db: float = -30.0,
    min_silence_s: float = 0.45,
    transcript_path: Path | None = None,
    music_path: Path | None = None,
) -> dict[str, Any]:
    """Run local media intelligence and persist ``ingest_manifest.json``."""
    resolved = Path(media_path).expanduser().resolve()
    probe = probe_media(resolved)
    silences = detect_silences(
        resolved,
        noise_db=noise_db,
        min_duration_s=min_silence_s,
        total_duration_s=probe.duration_s,
    )
    beats = detect_energy_beats(probe.duration_s, silences)
    words, transcript_engine = transcribe_words(
        resolved,
        transcript_path=transcript_path,
        duration_s=probe.duration_s,
        silences=silences,
    )

    resolved_music: str | None = None
    if music_path and Path(music_path).exists():
        resolved_music = str(Path(music_path).expanduser().resolve())
    else:
        sibling_music = resolved.parent / "sample_music.wav"
        if sibling_music.exists():
            resolved_music = str(sibling_music)

    manifest: dict[str, Any] = {
        "schema_version": "framecraft.ingest.v1",
        "media": probe.to_dict(),
        "music_path": resolved_music,
        "silence_config": {"noise_db": noise_db, "min_duration_s": min_silence_s},
        "silences": [s.to_dict() for s in silences],
        "total_silence_s": round(sum(s.duration for s in silences), 3),
        "beats": [b.to_dict() for b in beats],
        "transcript_engine": transcript_engine,
        "words": [w.to_dict() for w in words],
    }

    out_dir = Path(output_dir).expanduser().resolve() if output_dir else resolved.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "ingest_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_path"] = str(manifest_path)
    return manifest
