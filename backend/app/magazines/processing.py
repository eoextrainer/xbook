from pathlib import Path
from typing import Any
import fitz
from PIL import Image
from ..core.config import settings


def render_pdf_to_images(pdf_path: str, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    pages: list[dict[str, Any]] = []

    with fitz.open(pdf_path) as doc:
        for idx, page in enumerate(doc):
            zoom = 2
            matrix = fitz.Matrix(zoom, zoom)
            if page.rotation:
                matrix = matrix.preRotate(page.rotation)
            pix = page.get_pixmap(matrix=matrix, clip=page.mediabox, alpha=False)
            image_path = output_dir / f"page-{idx + 1}.jpg"
            pix.save(str(image_path))
            width, height = pix.width, pix.height
            relative_path = image_path.relative_to(Path(settings.MEDIA_ROOT))
            pages.append(
                {
                    "index": idx,
                    "imageUrl": f"/api/v1/media/{relative_path.as_posix()}",
                    "width": width,
                    "height": height,
                    "mediaRegions": [],
                }
            )
    return pages


def create_placeholder_manifest(title: str) -> dict[str, Any]:
    return {
        "id": "placeholder",
        "title": title,
        "pages": [],
        "settings": {
            "mode": "double",
            "rtl": False,
            "pageTurnDurationMs": 650,
            "shadowIntensity": 0.8,
            "enableSound": True,
        },
    }
