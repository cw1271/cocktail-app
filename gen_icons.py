"""Generate PWA icons for Cocktail Vault."""
import struct, zlib

def create_png(width, height, pixels):
    """Create a simple PNG file from RGBA pixel data."""
    def chunk(chunk_type, data):
        c = chunk_type + data
        crc = struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
        return struct.pack('>I', len(data)) + c + crc

    header = b'\x89PNG\r\n\x1a\n'
    ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))

    raw = b''
    for y in range(height):
        raw += b'\x00'  # filter byte
        for x in range(width):
            idx = (y * width + x) * 4
            raw += bytes(pixels[idx:idx+4])

    idat = chunk(b'IDAT', zlib.compress(raw))
    iend = chunk(b'IEND', b'')
    return header + ihdr + idat + iend

def icon_pixels(size):
    """Draw a cocktail glass emoji-like icon."""
    pixels = bytearray(size * size * 4)
    cx, cy = size // 2, size // 2
    r = size // 2 - size // 10

    for y in range(size):
        for x in range(size):
            idx = (y * size + x) * 4
            dx, dy = x - cx, y - cy
            dist = (dx*dx + dy*dy) ** 0.5

            # Dark background circle
            if dist < r + 2:
                bg_r, bg_g, bg_b = 12, 10, 9  # #0c0a09
                pixels[idx:idx+3] = bg_r, bg_g, bg_b
                pixels[idx+3] = 255 if dist < r else 0

            # Gold ring
            ring_inner = r - size // 20
            if ring_inner < dist < r:
                pixels[idx:idx+3] = 200, 164, 92  # gold
                pixels[idx+3] = 200

            # Cocktail glass shape in center
            glass_top = cy - r // 2
            glass_bottom = cy + r // 3
            stem_top = glass_bottom
            stem_bottom = cy + r // 2 + r // 6
            base_left = cx - r // 3
            base_right = cx + r // 3

            rel_y = (y - glass_top) / (glass_bottom - glass_top) if glass_bottom != glass_top else 0
            glass_hw = int(r // 2 + rel_y * (r // 4))

            if glass_top <= y <= glass_bottom and abs(x - cx) <= glass_hw:
                # Glass body - amber liquid
                if y > cy:
                    pixels[idx:idx+3] = 212, 135, 78   # amber
                    pixels[idx+3] = 180
                else:
                    pixels[idx:idx+3] = 240, 220, 200  # cream/foam
                    pixels[idx+3] = 100

            # Stem
            if stem_top <= y <= stem_bottom and abs(x - cx) <= size // 20:
                pixels[idx:idx+3] = 200, 164, 92
                pixels[idx+3] = 220

            # Base
            if stem_bottom - 2 <= y <= stem_bottom + size // 16 and base_left <= x <= base_right:
                pixels[idx:idx+3] = 200, 164, 92
                pixels[idx+3] = 220

    return bytes(pixels)


for size in [192, 512]:
    px = icon_pixels(size)
    png = create_png(size, size, px)
    path = f'icons/icon-{size}.png'
    with open(path, 'wb') as f:
        f.write(png)
    print(f'Created {path} ({len(png)} bytes)')
