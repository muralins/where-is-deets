"""Fry-Spy image generation pipeline (Gemini on Vertex AI).

Two-step recipe (matches the house style in gemini-diagramming / Archway):

  Step 1  gemini-3.1-pro-preview (text)  -- turns a short scene brief + a
          creative-direction system prompt into a long, highly-structured
          image-generation prompt.
  Step 2  gemini-3.1-flash-image -- renders that prompt at 4K, 16:9.

"This is the way" per the project owner: 3.1-pro-preview for prompts,
3.1-flash-image-preview for the render. Models are overridable via env.

Everything is plain functions so it can be driven from generate.py, a notebook,
or ad-hoc. ADC is used for auth (gcloud application-default credentials).
"""

from __future__ import annotations

import io
import os
import time
import logging
from pathlib import Path
from typing import Iterable, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger("tacospy")

PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", "")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")

# The way: 3.1-pro-preview for prompt crafting, 3.1-flash-image-preview for render.
TEXT_MODEL = os.environ.get("FRYSPY_TEXT_MODEL", "gemini-3.1-pro-preview")
IMAGE_MODEL = os.environ.get("FRYSPY_IMAGE_MODEL", "gemini-3.1-flash-image")
VISION_MODEL = os.environ.get("FRYSPY_VISION_MODEL", "gemini-3.1-pro-preview")


def get_client():
    """Vertex AI genai client. Uses ADC; project/location from env or defaults.

    A bounded HTTP timeout prevents a stuck render from hanging for minutes
    (4K calls were hanging ~2.5min before a 429 — we render at 2K anyway).
    """
    from google import genai
    from google.genai import types

    return genai.Client(
        vertexai=True, project=PROJECT, location=LOCATION,
        http_options=types.HttpOptions(timeout=180000),
    )


def _retry(fn, *, tries: int = 4, base_delay: float = 5.0, op: str = "call"):
    """Retry transient API errors with exponential backoff."""
    last_exc = None
    for attempt in range(1, tries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - we want to retry on anything transient
            last_exc = exc
            msg = str(exc)
            # Don't waste retries on hard auth / not-found / invalid-arg errors.
            fatal = any(s in msg for s in ("PERMISSION_DENIED", "NOT_FOUND", "INVALID_ARGUMENT", "401", "403", "404"))
            if fatal or attempt == tries:
                LOGGER.error("[%s] failed (attempt %d/%d): %s", op, attempt, tries, msg[:300])
                raise
            delay = base_delay * (2 ** (attempt - 1))
            LOGGER.warning("[%s] attempt %d/%d failed (%s); retrying in %.0fs", op, attempt, tries, msg[:160], delay)
            time.sleep(delay)
    raise last_exc  # pragma: no cover


def craft_prompt(
    client,
    brief: str,
    creative_direction: str,
    *,
    model: str = TEXT_MODEL,
    temperature: float = 0.55,
) -> str:
    """Step 1 -- expand a scene brief into a full image prompt."""
    from google.genai import types

    user_message = (
        "## SCENE BRIEF\n\n"
        f"{brief}\n\n"
        "Based on this brief, write the single best image-generation prompt you can, "
        "following every rule in your system instructions. Output ONLY the prompt text."
    )

    def call():
        return client.models.generate_content(
            model=model,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=creative_direction,
                temperature=temperature,
            ),
        )

    resp = _retry(call, op="craft_prompt")
    text = (resp.text or "").strip()
    if len(text) < 120:
        raise ValueError(f"Step 1 produced a suspiciously short prompt ({len(text)} chars).")
    return text


def render_image(
    client,
    image_prompt: str,
    *,
    model: str = IMAGE_MODEL,
    aspect_ratio: str = "16:9",
    image_size: str = "2K",
    reference_images: Optional[Iterable[bytes]] = None,
) -> bytes:
    """Step 2 -- render the prompt to PNG bytes.

    reference_images: optional list of PNG bytes passed alongside the prompt
    (used to keep the hidden Magic Fry visually consistent across scenes).
    """
    from google.genai import types

    contents: list = [image_prompt]
    if reference_images:
        for ref in reference_images:
            contents.append(types.Part.from_bytes(data=ref, mime_type="image/png"))

    def call():
        return client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
                image_config=types.ImageConfig(aspect_ratio=aspect_ratio, image_size=image_size),
            ),
        )

    resp = _retry(call, op="render_image")

    # Preferred: raw inline bytes.
    for part in resp.parts:
        inline = getattr(part, "inline_data", None)
        if inline and inline.data:
            return inline.data
    # Fallback: SDK exposes a PIL image.
    for part in resp.parts:
        try:
            img = part.as_image()
            if img:
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                return buf.getvalue()
        except Exception:  # noqa: BLE001
            continue
    raise ValueError("Step 2 returned no image (check response_modalities / prompt safety).")


def save_master_and_preview(
    image_bytes: bytes,
    master_path: Path,
    preview_path: Path,
    *,
    preview_width: int = 1400,
) -> None:
    """Write the 4K master PNG and a downscaled JPEG preview (for quick review)."""
    from PIL import Image

    master_path.parent.mkdir(parents=True, exist_ok=True)
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    master_path.write_bytes(image_bytes)

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    w, h = img.size
    if w > preview_width:
        img = img.resize((preview_width, round(h * preview_width / w)), Image.LANCZOS)
    img.save(preview_path, format="JPEG", quality=82, optimize=True)


def generate_to_files(
    client,
    brief: str,
    creative_direction: str,
    master_path: Path,
    preview_path: Path,
    *,
    reference_images: Optional[Iterable[bytes]] = None,
    image_size: str = "2K",
    aspect_ratio: str = "16:9",
    dry_run: bool = False,
) -> Optional[str]:
    """End-to-end: craft -> (dry-run stops here) -> render -> save master + preview.

    Returns the crafted prompt (useful for logging / dry-run).
    """
    prompt = craft_prompt(client, brief, creative_direction)
    if dry_run:
        LOGGER.info("DRY RUN crafted prompt (%d chars):\n%s", len(prompt), prompt)
        return prompt
    image_bytes = render_image(
        client, prompt, reference_images=reference_images,
        image_size=image_size, aspect_ratio=aspect_ratio,
    )
    save_master_and_preview(image_bytes, master_path, preview_path)
    LOGGER.info("saved %s (%d KB) + preview", master_path.name, len(image_bytes) // 1024)
    return prompt
