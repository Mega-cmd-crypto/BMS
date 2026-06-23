"""
Barcode Generator Module
Generates barcode images using python-barcode library, with a Pillow fallback.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class BarcodeGenerator:
    """Generates barcode images from barcode strings."""

    def __init__(self):
        self._check_library()

    def _check_library(self) -> None:
        try:
            import barcode  # noqa: F401
            logger.info("python-barcode library available")
        except ImportError:
            logger.warning("python-barcode not installed; using Pillow fallback for barcode images")

    def generate_barcode_image(self, barcode_value: str, output_path: str) -> tuple[bool, str]:
        """
        Generate a barcode image (PNG) for the given barcode value.

        Args:
            barcode_value: The numeric/string barcode value
            output_path: Where to save the PNG (without extension)

        Returns:
            (success, message_or_path)
        """
        try:
            from barcode import Code128
            from barcode.writer import ImageWriter

            Path(output_path).parent.mkdir(parents=True, exist_ok=True)

            bc = Code128(barcode_value, writer=ImageWriter())
            options = {
                "module_height": 15.0,
                "module_width": 0.4,
                "quiet_zone": 6.5,
                "font_size": 12,
                "text_distance": 5.0,
                "background": "white",
                "foreground": "black",
                "write_text": True,
                "dpi": 200,
            }
            saved_path = bc.save(output_path, options=options)
            logger.info("Barcode image saved: %s", saved_path)
            return True, saved_path

        except ImportError:
            return self._fallback_generate(barcode_value, output_path)
        except Exception as e:
            logger.error("Barcode generation error: %s", e)
            return False, str(e)

    def _fallback_generate(self, barcode_value: str, output_path: str) -> tuple[bool, str]:
        """Fallback: generate a simple text-based barcode image using Pillow."""
        try:
            from PIL import Image, ImageDraw

            width, height = 420, 130
            img = Image.new("RGB", (width, height), color="white")
            draw = ImageDraw.Draw(img)

            bar_width = 3
            gap = 1
            x = 20
            seed = sum(ord(c) for c in barcode_value)
            for i, char in enumerate(barcode_value):
                val = (ord(char) * (i + 1) + seed) % 5
                bar_h = 60 + val * 8
                draw.rectangle([x, 10, x + bar_width, 10 + bar_h], fill="black")
                x += bar_width + gap
                if x > width - 20:
                    break

            draw.text((width // 2, height - 22), barcode_value, fill="black", anchor="mm")

            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            png_path = output_path + ".png"
            img.save(png_path)
            return True, png_path

        except ImportError:
            return False, "Neither python-barcode nor Pillow is available."

    def get_barcode_pixmap(self, barcode_value: str):
        """
        Generate a barcode and return as QPixmap for display.

        Returns:
            QPixmap or None
        """
        try:
            import tempfile
            from PyQt6.QtGui import QPixmap

            with tempfile.NamedTemporaryFile(suffix="", delete=False) as tf:
                tmp_path = tf.name

            success, result = self.generate_barcode_image(barcode_value, tmp_path)
            if success:
                png_path = result if result.endswith(".png") else result + ".png"
                if Path(png_path).exists():
                    pixmap = QPixmap(png_path)
                    try:
                        os.unlink(png_path)
                    except Exception:
                        pass
                    return pixmap
            return None

        except Exception as e:
            logger.error("get_barcode_pixmap error: %s", e)
            return None
