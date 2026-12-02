from ..base import Atom
from django_components import register, Default


import json
from pathlib import Path

def load_icons(file_path):
    json_path = Path(file_path)

    with json_path.open("r", encoding="utf-8") as f:
        icons = json.load(f)
        return icons


@register('icon')
class Icon(Atom):

    template_file = 'icon.html'
    component_name = 'icon'
    css_file = 'icon.css'
    
    

    class Variants:
        FILE = 'file'
        CIRCLE = 'circle'
        SQUARE = 'square'
        AIRPLANE = 'airplane'
    
    class Defaults:
        extra_class:str = ''
        size:str = 'M'
        hover:bool = False
        fill:bool = False

    class Sizes:
        xxxs = 0.125
        xxs = 0.25
        xs = 0.5
        s = 1.0
        m = 1.5
        l = 2.0
        xl = 4.0
        xxl = 8.0
        xxxl = 16.0

    

    def get_template_data(self, args, kwargs, slots, context):
        fill =  hasattr(args, 'fill') or kwargs.get('fill', self.Defaults.fill)
        size = kwargs.get('size', self.Defaults.size)
        hover = kwargs.get('hover', self.Defaults.hover)
        return {
            'extra_class': kwargs.get('extra_class', self.Defaults.extra_class),
            'size': f"{self.Sizes.__dict__.get(size)}rem",
            'color': kwargs.get('color'),
            'fill': fill,
            'hover': hover,
            'number': kwargs.get('number'),
            'variant': kwargs.get('variant'),
            'tooltip': kwargs.get('tooltip'),
            'placement': kwargs.get('placement')

        }