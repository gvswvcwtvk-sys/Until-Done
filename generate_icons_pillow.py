#!/usr/bin/env python3
"""
Generate PWA icons using Pillow (PIL) - no external dependencies needed beyond PIL
"""
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow", "--break-system-packages"])
    from PIL import Image, ImageDraw, ImageFilter

# Icon sizes needed for PWA
SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# Create output directory
output_dir = os.path.join(os.path.dirname(__file__), 'icons')
os.makedirs(output_dir, exist_ok=True)

def create_icon(size):
    """Create a PWA icon matching the app's design"""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Colors from the app
    bg_dark = (6, 10, 20)      # #060a14
    bg_blue = (23, 49, 127)    # #17317f
    blue_light = (91, 148, 255) # #5b94ff
    blue_main = (61, 123, 255)  # #3d7bff
    blue_bright = (122, 166, 255) # #7aa6ff
    white = (255, 255, 255)

    center = size // 2
    radius = size // 2

    # Draw radial gradient background (approximated with concentric circles)
    for r in range(radius, 0, -1):
        # Interpolate between dark and blue
        ratio = r / radius
        # Dark at edges, blue in middle, dark at center
        if ratio > 0.7:
            # Outer dark
            color = bg_dark
        elif ratio > 0.3:
            # Middle blue gradient
            t = (ratio - 0.3) / 0.4
            color = tuple(int(bg_dark[i] + (bg_blue[i] - bg_dark[i]) * t) for i in range(3))
        else:
            # Center dark
            t = ratio / 0.3
            color = tuple(int(bg_blue[i] + (bg_dark[i] - bg_blue[i]) * t) for i in range(3))
        draw.ellipse([center - r, center - r, center + r, center + r], fill=color + (255,))

    # Outer ring (background)
    ring_radius = int(size * 0.39)
    ring_width = max(2, int(size * 0.047))
    draw.ellipse(
        [center - ring_radius, center - ring_radius, center + ring_radius, center + ring_radius],
        outline=(255, 255, 255, 20), width=ring_width
    )

    # Progress ring (gradient arc - approximate with blue)
    draw.ellipse(
        [center - ring_radius, center - ring_radius, center + ring_radius, center + ring_radius],
        outline=blue_bright, width=ring_width
    )

    # Center circle
    center_radius = int(size * 0.1875)
    # Gradient fill for center (approximate)
    for r in range(center_radius, 0, -1):
        ratio = r / center_radius
        color = tuple(int(blue_bright[i] + (blue_main[i] - blue_bright[i]) * ratio) for i in range(3))
        draw.ellipse([center - r, center - r, center + r, center + r], fill=color + (255,))

    # Inner glow ring
    glow_radius = int(size * 0.14)
    draw.ellipse(
        [center - glow_radius, center - glow_radius, center + glow_radius, center + glow_radius],
        outline=(*blue_bright, 150), width=max(1, int(size * 0.004))
    )

    # Check mark (done symbol)
    # Scale check mark to size
    check_scale = size / 512
    check_points = [
        (int(180 * check_scale), int(256 * check_scale)),
        (int(240 * check_scale), int(316 * check_scale)),
        (int(332 * check_scale), int(212 * check_scale))
    ]

    # Draw check mark with thick stroke
    stroke_width = max(3, int(16 * check_scale))
    if len(check_points) >= 3:
        draw.line([check_points[0], check_points[1]], fill=white, width=stroke_width, joint="curve")
        draw.line([check_points[1], check_points[2]], fill=white, width=stroke_width, joint="curve")

    return img

# Generate icons for all sizes
for size in SIZES:
    icon = create_icon(size)
    output_path = os.path.join(output_dir, f'icon-{size}.png')
    icon.save(output_path, 'PNG')
    print(f"Generated {output_path} ({size}x{size})")

# Also create maskable icon (512x512)
maskable = create_icon(512)
maskable_path = os.path.join(output_dir, 'maskable-icon-512.png')
maskable.save(maskable_path, 'PNG')
print(f"Generated {maskable_path} (512x512)")

# Create Apple touch icon (180x180)
apple_icon = create_icon(180)
apple_path = os.path.join(output_dir, 'apple-touch-icon.png')
apple_icon.save(apple_path, 'PNG')
print(f"Generated {apple_path} (180x180)")

# Create favicon (32x32)
favicon = create_icon(32)
favicon_path = os.path.join(output_dir, 'favicon-32.png')
favicon.save(favicon_path, 'PNG')
print(f"Generated {favicon_path} (32x32)")

print("\nAll icons generated successfully!")