from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from PIL import Image, ImageDraw, ImageFont
from ..assets import models as asset_models
from ..assets.service import resolve_asset_url


CANVAS_WIDTH = 1200
CANVAS_HEIGHT = 1600


@dataclass
class Slot:
    x: int
    y: int
    w: int
    h: int


@dataclass
class LayoutSpec:
    title: str
    image_slot: Slot | None
    text_slot: Slot | None
    media_regions: dict[str, tuple[float, float, float, float]]


def normalize_embed_url(url: str) -> str:
    if "youtube.com/watch" in url:
        video_id = url.split("v=", 1)[-1].split("&", 1)[0]
        return f"https://www.youtube.com/embed/{video_id}"
    if "youtu.be/" in url:
        video_id = url.split("youtu.be/", 1)[-1].split("?", 1)[0]
        return f"https://www.youtube.com/embed/{video_id}"
    if "vimeo.com/" in url and "player.vimeo.com" not in url:
        video_id = url.split("vimeo.com/", 1)[-1].split("?", 1)[0]
        return f"https://player.vimeo.com/video/{video_id}"
    return url


LAYOUTS: dict[str, LayoutSpec] = {
    "front-cover-page": LayoutSpec(
        title="Front Cover",
        image_slot=Slot(120, 220, 960, 1040),
        text_slot=Slot(120, 1280, 960, 240),
        media_regions={},
    ),
    "season-showcase": LayoutSpec(
        title="Season's Showcase",
        image_slot=Slot(80, 220, 1040, 700),
        text_slot=Slot(80, 980, 1040, 520),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.44)},
    ),
    "latest-trends": LayoutSpec(
        title="Latest Trends",
        image_slot=Slot(80, 220, 1040, 700),
        text_slot=Slot(80, 980, 1040, 520),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.44)},
    ),
    "edito-conservative": LayoutSpec(
        title="Edito · Conservative",
        image_slot=Slot(80, 220, 360, 360),
        text_slot=Slot(480, 220, 640, 1200),
        media_regions={"portrait": (0.07, 0.14, 0.25, 0.23)},
    ),
    "edito-creative": LayoutSpec(
        title="Edito · Creative",
        image_slot=Slot(80, 220, 360, 360),
        text_slot=Slot(480, 220, 640, 1200),
        media_regions={"portrait": (0.07, 0.14, 0.25, 0.23)},
    ),
    "toc-left": LayoutSpec(
        title="Contents",
        image_slot=None,
        text_slot=Slot(80, 220, 1040, 1200),
        media_regions={},
    ),
    "toc-right": LayoutSpec(
        title="Contents",
        image_slot=None,
        text_slot=Slot(80, 220, 1040, 1200),
        media_regions={},
    ),
    "showcase-cover": LayoutSpec(
        title="SHOWCASE",
        image_slot=Slot(80, 220, 1040, 900),
        text_slot=Slot(80, 1160, 1040, 360),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.56)},
    ),
    "showcase-detail": LayoutSpec(
        title="SHOWCASE Detail",
        image_slot=Slot(80, 880, 1040, 520),
        text_slot=Slot(80, 220, 1040, 580),
        media_regions={"gallery": (0.06, 0.56, 0.88, 0.32)},
    ),
    "events-cover": LayoutSpec(
        title="EVENTS",
        image_slot=Slot(80, 220, 1040, 900),
        text_slot=Slot(80, 1160, 1040, 360),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.56)},
    ),
    "events-detail": LayoutSpec(
        title="EVENTS Detail",
        image_slot=Slot(80, 880, 1040, 520),
        text_slot=Slot(80, 220, 1040, 580),
        media_regions={"gallery": (0.06, 0.56, 0.88, 0.32)},
    ),
    "designs-cover": LayoutSpec(
        title="DESIGNS",
        image_slot=Slot(80, 220, 1040, 900),
        text_slot=Slot(80, 1160, 1040, 360),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.56)},
    ),
    "designs-detail": LayoutSpec(
        title="DESIGNS Detail",
        image_slot=Slot(80, 880, 1040, 520),
        text_slot=Slot(80, 220, 1040, 580),
        media_regions={"gallery": (0.06, 0.56, 0.88, 0.32)},
    ),
    "portfolio-cover": LayoutSpec(
        title="PORTFOLIO",
        image_slot=Slot(80, 220, 1040, 900),
        text_slot=Slot(80, 1160, 1040, 360),
        media_regions={"heroImage": (0.06, 0.14, 0.88, 0.56)},
    ),
    "portfolio-detail": LayoutSpec(
        title="PORTFOLIO Detail",
        image_slot=Slot(80, 880, 1040, 520),
        text_slot=Slot(80, 220, 1040, 580),
        media_regions={"gallery": (0.06, 0.56, 0.88, 0.32)},
    ),
    "editor-letter": LayoutSpec(
        title="Editor Letter",
        image_slot=Slot(80, 220, 360, 360),
        text_slot=Slot(80, 620, 1040, 900),
        media_regions={"portrait": (0.07, 0.14, 0.25, 0.23)},
    ),
    "next-issue-teaser": LayoutSpec(
        title="Coming Up Next",
        image_slot=Slot(80, 220, 1040, 900),
        text_slot=Slot(80, 1160, 1040, 360),
        media_regions={
            "trailer": (0.0, 0.0, 1.0, 1.0),
            "trailerEmbed": (0.0, 0.0, 1.0, 1.0),
            "nextCover": (0.65, 0.65, 0.28, 0.28),
        },
    ),
}


def build_media_regions(template_id: str, field_values: list[dict[str, Any]]) -> list[dict[str, Any]]:
    layout = LAYOUTS.get(template_id)
    if not layout:
        return []

    regions = []
    for fv in field_values:
        field_id = fv.get("fieldId")
        if field_id not in layout.media_regions:
            continue
        value = fv.get("value")
        kind = fv.get("kind")
        if not value:
            continue
        src = value
        media_type = None
        if kind in ("image", "video-file"):
            src = resolve_asset_url(value)
            media_type = "image" if kind == "image" else "video-file"
        elif kind == "video-embed":
            src = normalize_embed_url(value)
            media_type = "video-embed"
        if not media_type:
            continue
        x, y, w, h = layout.media_regions[field_id]
        regions.append({
            "id": field_id,
            "type": media_type,
            "src": src,
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "autoplay": False,
            "muted": True,
            "loop": False,
        })
    return regions


def render_template_page(
    db,
    template_id: str,
    title: str,
    field_values: list[dict[str, Any]],
) -> Image.Image:
    layout = LAYOUTS.get(template_id)
    canvas = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), color=(250, 248, 244))
    draw = ImageDraw.Draw(canvas)
    font_title = ImageFont.load_default()
    font_body = ImageFont.load_default()

    header_color = (38, 30, 22)
    draw.rectangle([(0, 0), (CANVAS_WIDTH, 140)], fill=header_color)
    draw.text((60, 42), title, fill=(248, 242, 233), font=font_title)

    subtitle = layout.title if layout else template_id.replace("-", " ").title()
    draw.text((60, 170), subtitle, fill=(20, 20, 20), font=font_body)

    values_by_id = {fv.get("fieldId"): fv.get("value") for fv in field_values}

    image_value = None
    for fv in field_values:
        if fv.get("kind") in ("image", "video-file"):
            image_value = fv.get("value")
            break

    if layout and layout.image_slot and image_value:
        asset_path = None
        if isinstance(image_value, str) and image_value.startswith("asset:"):
            asset_id = int(image_value.split(":", 1)[1])
            asset = db.query(asset_models.Asset).filter(asset_models.Asset.id == asset_id).first()
            asset_path = asset.storage_url if asset else None
        if asset_path:
            try:
                with Image.open(asset_path) as asset_img:
                    asset_img = asset_img.convert("RGB")
                    asset_img.thumbnail((layout.image_slot.w, layout.image_slot.h))
                    x = layout.image_slot.x + (layout.image_slot.w - asset_img.width) // 2
                    y = layout.image_slot.y + (layout.image_slot.h - asset_img.height) // 2
                    canvas.paste(asset_img, (x, y))
            except Exception:
                pass
        else:
            draw.rectangle(
                [
                    (layout.image_slot.x, layout.image_slot.y),
                    (layout.image_slot.x + layout.image_slot.w, layout.image_slot.y + layout.image_slot.h),
                ],
                outline=(120, 110, 100),
                width=2,
            )
            draw.text(
                (layout.image_slot.x + 16, layout.image_slot.y + 16),
                "Media placeholder",
                fill=(80, 72, 64),
                font=font_body,
            )

    text_blocks = [str(v) for v in values_by_id.values() if v]
    if layout and layout.text_slot and text_blocks:
        y = layout.text_slot.y
        x = layout.text_slot.x
        max_width = layout.text_slot.w
        for block in text_blocks[:4]:
            words = block.split()
            line = ""
            for word in words:
                candidate = (line + " " + word).strip()
                if draw.textlength(candidate, font=font_body) > max_width:
                    draw.text((x, y), line, fill=(45, 39, 32), font=font_body)
                    y += 22
                    line = word
                else:
                    line = candidate
            if line:
                draw.text((x, y), line, fill=(45, 39, 32), font=font_body)
                y += 26
            y += 10

    return canvas
