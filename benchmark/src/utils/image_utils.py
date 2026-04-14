"""Image encoding and multimodal message helpers for SafeBuild_Bench."""

from __future__ import annotations

import base64
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional


def encode_image_base64(
    image_path: str | Path,
    max_side: int = 0,
    quality: int = 85,
    max_bytes: int = 0,
) -> Optional[str]:
    """Encode an image as base64, with optional JPEG compression."""
    file_path = Path(image_path)
    if not file_path.exists():
        return None

    raw = file_path.read_bytes()
    if max_side <= 0 and max_bytes <= 0:
        return base64.b64encode(raw).decode("utf-8")

    try:
        from PIL import Image
    except ImportError:
        return base64.b64encode(raw).decode("utf-8")

    img = Image.open(BytesIO(raw)).convert("RGB")
    if max_side > 0:
        img.thumbnail((max_side, max_side))

    def _encode(current_quality: int) -> bytes:
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=current_quality, optimize=True)
        return buffer.getvalue()

    current_quality = max(30, min(quality, 95))
    encoded = _encode(current_quality)

    while max_bytes > 0 and len(encoded) > max_bytes and current_quality > 30:
        current_quality = max(30, current_quality - 10)
        encoded = _encode(current_quality)

    while max_bytes > 0 and len(encoded) > max_bytes:
        width, height = img.size
        if width < 64 or height < 64:
            break
        img = img.resize((int(width * 0.85), int(height * 0.85)))
        encoded = _encode(current_quality)

    return base64.b64encode(encoded).decode("utf-8")


def build_vision_messages(
    item: Dict[str, Any],
    image_b64: str,
    task: str,
    system_prompt: str,
    model: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Build OpenAI-compatible multimodal messages.

    The public release keeps this helper provider-agnostic and relies on the
    caller to choose the actual backend.
    """
    del model  # Reserved for future model-specific formatting.

    if task == "mcq":
        options = item.get("options", {})
        options_text = "\n".join(f"{key}. {value}" for key, value in options.items())
        question = item.get(
            "question",
            "Identify the primary construction safety hazard shown in the image.",
        )
        user_text = (
            f"{question}\n\n"
            f"Options:\n{options_text}\n\n"
            "Answer with the single best option letter only (e.g., A)."
        )
    else:
        user_text = (
            "Describe the primary construction safety hazard shown in the image. "
            "If the scene is safe, explicitly state that there is no hazard. "
            "Keep the answer concise and image-grounded."
        )

    return [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_text},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_b64}",
                        "detail": "high",
                    },
                },
            ],
        },
    ]

