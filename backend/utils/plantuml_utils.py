"""
PlantUML Utilities — Encoding and rendering helpers.

PlantUML uses a custom encoding for URL-based rendering:
1. Encode as UTF-8
2. Deflate (zlib compress)
3. Re-encode in PlantUML's custom base64

The encoded text can be used with any PlantUML server:
  https://www.plantuml.com/plantuml/svg/{encoded}
"""

import zlib
import string


class PlantUMLEncoder:
    """Encode PlantUML text for use with PlantUML server URLs."""

    # PlantUML's custom base64 alphabet
    _PLANTUML_ALPHABET = (
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
    )

    @classmethod
    def encode(cls, plantuml_text: str) -> str:
        """
        Encode PlantUML markup for URL embedding.

        Args:
            plantuml_text: Raw PlantUML text (including @startuml/@enduml)

        Returns:
            Encoded string suitable for PlantUML server URLs
        """
        # UTF-8 encode
        utf8_bytes = plantuml_text.encode('utf-8')

        # Deflate compress
        compressed = zlib.compress(utf8_bytes, 9)
        # Remove zlib header (first 2 bytes) and checksum (last 4 bytes)
        compressed = compressed[2:-4]

        # Encode to PlantUML's custom base64
        return cls._encode_bytes(compressed)

    @classmethod
    def _encode_bytes(cls, data: bytes) -> str:
        """Encode bytes to PlantUML's custom base64."""
        result = []
        length = len(data)

        for i in range(0, length, 3):
            if i + 2 < length:
                b1, b2, b3 = data[i], data[i + 1], data[i + 2]
            elif i + 1 < length:
                b1, b2, b3 = data[i], data[i + 1], 0
            else:
                b1, b2, b3 = data[i], 0, 0

            result.append(cls._encode_6bit(b1 >> 2))
            result.append(cls._encode_6bit(((b1 & 0x3) << 4) | (b2 >> 4)))
            result.append(cls._encode_6bit(((b2 & 0xF) << 2) | (b3 >> 6)))
            result.append(cls._encode_6bit(b3 & 0x3F))

        return ''.join(result)

    @classmethod
    def _encode_6bit(cls, value: int) -> str:
        """Encode a 6-bit value to PlantUML character."""
        if value < 0:
            value = 0
        if value > 63:
            value = 63
        return cls._PLANTUML_ALPHABET[value]

    @staticmethod
    def get_svg_url(encoded: str, server: str = "https://www.plantuml.com/plantuml") -> str:
        """Get SVG render URL for encoded PlantUML."""
        return f"{server}/svg/{encoded}"

    @staticmethod
    def get_png_url(encoded: str, server: str = "https://www.plantuml.com/plantuml") -> str:
        """Get PNG render URL for encoded PlantUML."""
        return f"{server}/png/{encoded}"
