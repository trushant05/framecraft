# Multi-target Pixi-powered Dockerfile for FrameCraft (runtime Studio + Sphinx docs)
FROM ghcr.io/prefix-dev/pixi:latest AS base

LABEL maintainer="Trushant Adeshara <trushant@umich.edu>"
WORKDIR /app

COPY pixi.toml pyproject.toml README.md VERSION LICENSE ./
COPY src ./src
COPY skills ./skills
COPY adobe ./adobe
COPY remotion ./remotion
COPY scripts ./scripts

# --- Target 1: Local Runtime & Studio Web Editor (:8090) ---
FROM base AS runtime
RUN pixi install --environment default
RUN mkdir -p /app/media /app/outputs

EXPOSE 8090
CMD ["pixi", "run", "framecraft", "serve", "--host", "0.0.0.0", "--port", "8090", "--workspace", "/app/outputs/demo"]

# --- Target 2: Live Obsidian Sphinx Documentation (:8000) ---
FROM base AS docs
COPY docs ./docs
COPY brief ./brief
RUN pixi install --environment docs

EXPOSE 8000
CMD ["pixi", "run", "-e", "docs", "docs-serve"]
