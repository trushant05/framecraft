# AGENTS.md — FrameCraft Engineering & Agent Guide

**FrameCraft** is a local-first agentic video editing and motion-graphics ecosystem built for **Dell Pro Max Mobile (NVIDIA RTX PRO 5000, 24 GB VRAM)** running **Perplexity Portable Computer (`PPLX 27B`)**.

## Repository Map

- `skills/*/SKILL.md` — 6 modular Design & Motion-Graphics skills (`framecraft`, `editorial-director`, `kinetic-typography`, `motion-graphics`, `color-and-sound`, `adobe-bridge`).
- `src/framecraft/` — Zero-pip-dependency Python 3.10+ package (`cli.py`, `core.py`, `skills.py`, `ingest.py`, `timeline.py`, `motion_spec.py`, `exporters/`, `drivers/`, `webapp.py`).
- `adobe/` — Premiere Pro UXP plugin (`adobe/premiere-uxp/`) and standalone After Effects ExtendScript (`adobe/after-effects/apply_motion_spec.jsx`).
- `remotion/` — Remotion v4 React/TypeScript starter studio synced to `motion_spec.json`.
- `docker/` — Multi-target Pixi `Dockerfile` (`runtime` `:8090`, `docs` `:8000`) and `docker-compose.yml`.
- `docs/` — Pure-black Obsidian Sphinx Book Theme documentation (`#A78BFA` violet accent).
- `brief/` — Contest 1-page brief (`one_page_brief.md` and print-ready `one_page_brief.html`).

## Safety & Verification Rules

- Keep all CLI outputs compact JSON (`<450` tokens) for `PPLX 27B`.
- Keep `--mode sim --backend open` 100% deterministic with zero Adobe CC or cloud dependencies.
- Keep mutating `--mode hardware` and `export-adobe --dispatch` operations gated behind `--confirm`.
- Verify changes before committing:

```bash
bash scripts/smoke_test.sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
sphinx-build -b html -E -a -W --keep-going docs docs/_build/html
```
