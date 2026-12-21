"""Design & Motion-Graphics Skill Library discovery and preset registries."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import os
from pathlib import Path
from typing import Any


SAFE_ZONE_PROFILES: dict[str, dict[str, Any]] = {
    "16:9": {
        "aspect": "16:9",
        "platform": "YouTube",
        "width": 1920,
        "height": 1080,
        "margins": {"top": 54, "bottom": 108, "left": 96, "right": 96},
        "safe_rect": {"x": 96, "y": 54, "width": 1728, "height": 918},
    },
    "9:16": {
        "aspect": "9:16",
        "platform": "Instagram Reels",
        "width": 1080,
        "height": 1920,
        "margins": {"top": 250, "bottom": 380, "left": 60, "right": 140},
        "safe_rect": {"x": 60, "y": 250, "width": 880, "height": 1290},
    },
}

CAPTION_PRESETS: dict[str, dict[str, Any]] = {
    "hormozi-bold": {
        "name": "hormozi-bold",
        "description": "High-retention uppercase 2-3 word kinetic captions with violet active-word highlight.",
        "font_family": "DejaVu Sans",
        "bold": True,
        "uppercase": True,
        "words_per_chunk": 3,
        "font_size_16x9": 62,
        "font_size_9x16": 66,
        "primary_hex": "#FFFFFF",
        "highlight_hex": "#A78BFA",
        "outline_hex": "#050505",
        "outline_px": 4,
        "box_bg_rgba": "rgba(5,5,5,0.0)",
        "pop_scale": 1.10,
    },
    "apple-keynote": {
        "name": "apple-keynote",
        "description": "Clean sentence-case editorial captions inside a subtle dark obsidian pill.",
        "font_family": "DejaVu Sans",
        "bold": False,
        "uppercase": False,
        "words_per_chunk": 5,
        "font_size_16x9": 48,
        "font_size_9x16": 50,
        "primary_hex": "#F4F4F6",
        "highlight_hex": "#C4B5FD",
        "outline_hex": "#050505",
        "outline_px": 2,
        "box_bg_rgba": "rgba(5,5,5,0.74)",
        "pop_scale": 1.02,
    },
    "tech-minimal": {
        "name": "tech-minimal",
        "description": "Monospace developer captions highlighting CLI commands, models, and metrics.",
        "font_family": "DejaVu Sans Mono",
        "bold": False,
        "uppercase": False,
        "words_per_chunk": 4,
        "font_size_16x9": 44,
        "font_size_9x16": 46,
        "primary_hex": "#E4E4EC",
        "highlight_hex": "#A78BFA",
        "outline_hex": "#050505",
        "outline_px": 2,
        "box_bg_rgba": "rgba(11,11,14,0.82)",
        "pop_scale": 1.04,
    },
}

COLOR_PRESETS: dict[str, dict[str, str]] = {
    "obsidian-tech": {
        "name": "obsidian-tech",
        "description": "Deep neutral blacks, crisp midtone contrast, subtle cool-violet shadow rolloff.",
        "ffmpeg_vf": "eq=contrast=1.08:brightness=-0.02:saturation=1.10,colorbalance=bs=0.04:bm=0.02",
    },
    "clean-studio": {
        "name": "clean-studio",
        "description": "Balanced natural daylight studio look with mild contrast lift.",
        "ffmpeg_vf": "eq=contrast=1.04:brightness=0.01:saturation=1.05",
    },
    "high-contrast-reel": {
        "name": "high-contrast-reel",
        "description": "Punchy mobile-OLED saturation and contrast tuned for 9:16 Reels feeds.",
        "ffmpeg_vf": "eq=contrast=1.14:brightness=-0.01:saturation=1.18",
    },
}

MOTION_COMPONENTS: list[str] = [
    "lower_third",
    "glass_stat_callout",
    "split_screen",
    "code_terminal_reveal",
    "progress_bar",
    "punch_in_zoom",
    "sfx_cue",
]


@dataclass(frozen=True)
class SkillSummary:
    """Metadata summary parsed from a modular ``SKILL.md`` document."""

    slug: str
    name: str
    version: str
    description: str
    tags: list[str]
    presets: list[str]
    path: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize the skill summary to a JSON-compatible dictionary."""
        return asdict(self)


def default_skills_dir() -> Path:
    """Resolve the repository ``skills/`` directory."""
    env_dir = os.environ.get("FRAMECRAFT_SKILLS_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return Path(__file__).resolve().parents[2] / "skills"


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse simple YAML frontmatter without third-party dependencies."""
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text

    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key:
            meta.setdefault(current_list_key, []).append(stripped[2:].strip().strip('"').strip("'"))
            continue
        if ":" in stripped:
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if val == "":
                meta[key] = []
                current_list_key = key
            else:
                meta[key] = val
                current_list_key = None
    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def discover_skills(skills_dir: Path | None = None) -> list[SkillSummary]:
    """Scan ``skills/*/SKILL.md`` and return sorted skill summaries."""
    root = skills_dir or default_skills_dir()
    if not root.exists():
        return []
    summaries: list[SkillSummary] = []
    for skill_file in sorted(root.glob("*/SKILL.md")):
        slug = skill_file.parent.name
        text = skill_file.read_text(encoding="utf-8")
        meta, _ = _parse_frontmatter(text)
        summaries.append(
            SkillSummary(
                slug=slug,
                name=str(meta.get("name", slug)),
                version=str(meta.get("version", "0.1.0")),
                description=str(meta.get("description", "")),
                tags=list(meta.get("tags", [])) if isinstance(meta.get("tags"), list) else [],
                presets=list(meta.get("presets", [])) if isinstance(meta.get("presets"), list) else [],
                path=str(skill_file),
            )
        )
    return summaries


def get_skill(slug: str, skills_dir: Path | None = None) -> dict[str, Any] | None:
    """Load full markdown body and frontmatter metadata for a single skill slug."""
    root = skills_dir or default_skills_dir()
    skill_file = root / slug / "SKILL.md"
    if not skill_file.exists():
        return None
    text = skill_file.read_text(encoding="utf-8")
    meta, body = _parse_frontmatter(text)
    return {
        "slug": slug,
        "name": str(meta.get("name", slug)),
        "version": str(meta.get("version", "0.1.0")),
        "description": str(meta.get("description", "")),
        "tags": list(meta.get("tags", [])) if isinstance(meta.get("tags"), list) else [],
        "presets": list(meta.get("presets", [])) if isinstance(meta.get("presets"), list) else [],
        "path": str(skill_file),
        "markdown": body,
    }
