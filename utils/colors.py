
from pathlib import Path
import re
from django.conf import settings
from numpy import number
import webcolors
import pandas as pd


GROUPS = {
    "blue": 0,
    "green": 1,
    "orange": 2,
    "pink": 3,
    "violet": 4,
    "purple": 5,
    "turquoise": 6,
    "positive": 7,
    "neutral": 8,
    "negative": 9,

}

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

colors_df = pd.DataFrame(load_colors_from_css())


def create_color_scale_continous():
    colors = create_color_scale_discret()

    if len(colors) == 1:
        return [[0, colors[0]], [1, colors[0]]]

    return [
        [i / (len(colors) - 1), color]
        for i, color in enumerate(colors)
    ]


def create_color_scale_discret():
    colors = sorted(load_colors_from_css(), key=lambda color: int(color["number"]))

    if not colors:
        raise ValueError("No colors found in colors.css")

    return [color["hex"] for color in colors]

def get_color_palette(start:int=0, step:int=1):
    return colors_df.iloc[start+1:start+10*step+1:step]["hex"]



def get_color_palette_by_group(group:str, step:int=1):
    start = GROUPS[group]
    return colors_df[start+1:start+10*step+1:step]

def get_color_by_number(number):
    colors = load_colors_from_css()
    for color in colors:
        if color["number"] == str(number):
            return color["hex"]
    return None