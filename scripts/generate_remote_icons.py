"""Generate the original Twinkly MCP remote icons under the repository MIT license."""

import struct
import zlib
from pathlib import Path

BACKGROUND = bytes((17, 18, 26))
PALETTE = {
    ".": BACKGROUND,
    "b": bytes((47, 105, 208)),
    "c": bytes((72, 196, 230)),
    "w": bytes((202, 247, 255)),
}
PIXELS = (
    "b..c",
    ".bc.",
    ".wc.",
    "w..b",
)
ASSETS = Path(__file__).resolve().parents[1] / "src/twinkly_mcp/remote_assets"


def png_chunk(kind: bytes, data: bytes) -> bytes:
    """Encode a PNG chunk with its length and checksum."""
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))


def draw_icon(size: int) -> bytes:
    """Render the LED grid as a square RGB PNG."""
    unit = size // 32
    tile_width = 4 * unit
    gap = unit
    grid_width = len(PIXELS) * tile_width + (len(PIXELS) - 1) * gap
    margin = (size - grid_width) // 2
    trailing_margin = size - grid_width - margin
    indent = BACKGROUND * margin
    padding = BACKGROUND * trailing_margin
    spacer = BACKGROUND * gap
    blank_row = b"\x00" + BACKGROUND * size
    rows = bytearray(blank_row * margin)
    for index, pattern in enumerate(PIXELS):
        lit_tiles = spacer.join(PALETTE[pixel] * tile_width for pixel in pattern)
        rows.extend((b"\x00" + indent + lit_tiles + padding) * tile_width)
        if index < len(PIXELS) - 1:
            rows.extend(blank_row * gap)
    rows.extend(blank_row * trailing_margin)
    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(rows))
        + png_chunk(b"IEND", b"")
    )


def main() -> None:
    """Write both installation icons used by the phone remote."""
    for size in (192, 512):
        (ASSETS / f"icon-{size}.png").write_bytes(draw_icon(size))


if __name__ == "__main__":
    main()
