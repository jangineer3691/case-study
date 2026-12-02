from turtle import st

from ..base import Molecule
from django_components import register, Default

@register("figure")
class Figure(Molecule):
    '''
    Generic Figure Component Molecule for basic entity representation as information item.
    Based on HTML Figure Element <figure> extended by Bootstrap Class <figure> as stereotype.
    '''

    template_file = "figure.html"
    css_file = "figure.css"
    js_file = "figure.js"
    bootstrap = "https://getbootstrap.com/docs/5.2/components/figures/"
    component_name = 'figure'


    class Defaults:
        extra_class:str = ""
        image_class: str = "rounded"
        fluid: bool = True
        height: int = None
        width: int = None




    def get_template_data(self, args, kwargs, slots, context):

        return {
            "slots": slots,
            "id": kwargs.get("id"),
            "src": kwargs.get("src"),
            "alt": kwargs.get("alt"),
            "caption": kwargs.get("caption"),
            "blockquote": kwargs.get("blockquote"),
            "extra_class":kwargs.get("extra_class", self.Defaults.extra_class),
            "image_class": kwargs.get("image_class", self.Defaults.image_class),
            "height": kwargs.get("height", self.Defaults.height),
            "width": kwargs.get("width", self.Defaults.width),
            "fluid": kwargs.get("fluid", self.Defaults.fluid),
        }
    
