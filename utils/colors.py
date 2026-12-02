
from pathlib import Path
import re
from django.conf import settings
import webcolors

def hex_to_rgb(hex_color):
    hex_color = hex_color.strip().lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def closest_color_name(rgb_tuple):
    min_distance = None
    closest_name = None

    for name in webcolors.names("css3"):
        r, g, b = webcolors.name_to_rgb(name)
        distance = (rgb_tuple[0] - r) ** 2 + (rgb_tuple[1] - g) ** 2 + (rgb_tuple[2] - b) ** 2

        if min_distance is None or distance < min_distance:
            min_distance = distance
            closest_name = name

    return closest_name


def get_color_name(rgb_tuple):
    try:
        return webcolors.rgb_to_name(rgb_tuple, spec="css3")
    except ValueError:
        return closest_color_name(rgb_tuple)
    
def load_colors_from_css():
    css_path = Path(settings.BASE_DIR) / "static" / "assets" / "css" / "colors.css"
    content = css_path.read_text(encoding="utf-8")

    matches = re.findall(r"--(color-\d+)\s*:\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\s*;", content)

    colors = []
    for name, hex_color in matches:
        r, g, b = hex_to_rgb(hex_color)
        colors.append({
            "number": name.split("-")[-1],
            "css": name,
            "name": closest_color_name((r, g, b)),
            "hex": hex_color,
            "rgb": f"rgb({r}, {g}, {b})",
            "r": r,
            "g": g,
            "b": b,
            "bg_class": f"bg-{name}",
            "text_class": f"text-{name}",
            "border_class": f"border-{name}",
        })

    return colors