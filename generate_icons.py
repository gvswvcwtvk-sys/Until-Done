#!/usr/bin/env python3
"""
Generate PWA icons from SVG using cairosvg
"""
import os
import sys

# Install cairosvg if needed
try:
    import cairosvg
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "cairosvg", "--break-system-packages"])
    import cairosvg

# Icon sizes needed for PWA
SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# Read the SVG
svg_path = os.path.join(os.path.dirname(__file__), 'icons', 'icon.svg')
with open(svg_path, 'r') as f:
    svg_content = f.read()

# Create output directory
output_dir = os.path.join(os.path.dirname(__file__), 'icons')
os.makedirs(output_dir, exist_ok=True)

# Generate PNG for each size
for size in SIZES:
    output_path = os.path.join(output_dir, f'icon-{size}.png')
    cairosvg.svg2png(
        bytestring=svg_content.encode('utf-8'),
        write_to=output_path,
        output_width=size,
        output_height=size
    )
    print(f"Generated {output_path} ({size}x{size})")

# Also create a maskable icon (512x512 with padding)
# Maskable icons need safe zone (40% of size = 204px radius from center)
# Our icon already has content centered, so the 512 version works as maskable too
maskable_path = os.path.join(output_dir, 'maskable-icon-512.png')
cairosvg.svg2png(
    bytestring=svg_content.encode('utf-8'),
    write_to=maskable_path,
    output_width=512,
    output_height=512
)
print(f"Generated {maskable_path} (512x512)")

print("\nAll icons generated successfully!")