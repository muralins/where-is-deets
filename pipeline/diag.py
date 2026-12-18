"""Find a working image-generation config (model x location x size).

The 4K @ global combo returns 429 RESOURCE_EXHAUSTED after a long hang. Probe a
small matrix with NO retries and a bounded per-call timeout, then report which
combo actually returns image bytes.
"""
import time
from google import genai
from google.genai import types

PROMPT = (
    "A flat 2D cartoon mascot of a single plump golden french fry character with a "
    "happy face wearing tiny blue sunglasses, full body, centered on a plain "
    "near-white background, bright colors, clean bold outline. No text."
)

COMBOS = [
    ("gemini-3.1-flash-image", "global", "2K"),
    ("gemini-3.1-flash-image", "global", "1K"),
    ("gemini-3.1-flash-image", "us-central1", "2K"),
    ("gemini-3.1-flash-image", "us-central1", "4K"),
    ("gemini-3-pro-image-preview", "global", "2K"),
]

for model, loc, size in COMBOS:
    t0 = time.time()
    try:
        client = genai.Client(
            vertexai=True, project="mattrobn-sandbox", location=loc,
            http_options=types.HttpOptions(timeout=150000),
        )
        resp = client.models.generate_content(
            model=model, contents=PROMPT,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
                image_config=types.ImageConfig(aspect_ratio="1:1", image_size=size),
            ),
        )
        got = 0
        for p in resp.parts:
            if getattr(p, "inline_data", None) and p.inline_data.data:
                got = len(p.inline_data.data)
                break
        print(f"OK   {model} | {loc} | {size} -> {got} bytes in {time.time()-t0:.0f}s", flush=True)
    except Exception as e:  # noqa: BLE001
        print(f"FAIL {model} | {loc} | {size} -> {str(e)[:160]} ({time.time()-t0:.0f}s)", flush=True)
