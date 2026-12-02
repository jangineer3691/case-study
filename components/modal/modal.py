from ..base import Molecule
from django_components import register, Default

import uuid

@register("modal")
class Modal(Molecule):
    '''
    Generic Modal Component Molecule for basic entity representation as information item.
    Based on HTML Section Element <div> extended by Bootstrap Class <modal> as stereotype.
    '''

    template_file = "modal.html"
    css_file = "modal.css"
    js_file = "modal.js"
    bootstrap = "https://getbootstrap.com/docs/5.2/components/modal/"
    component_name = 'content-modal'


    class Defaults:
        id=str(uuid.uuid4())
        label=str(uuid.uuid4())
        extra_class=""
        extra_style=""
        body_class=""
        footer_class=""
        title_class=""
        header_class=""
        icon_class=""



    def get_template_data(self, args, kwargs, slots, context):

        return {
            
            "slots": slots,
            "title": kwargs.get("title"),
            "subtitle": kwargs.get("subtitle"),
            "text": kwargs.get("text"),
            "link": kwargs.get("link"),
            "tooltip": kwargs.get("tooltip"),
            "icon": kwargs.get("icon"),
            "id": kwargs.get("id", self.Defaults.id),
            "label": kwargs.get("label", self.Defaults.label),
            "extra_class":kwargs.get("extra_class", self.Defaults.extra_class),
            "extra_style":kwargs.get("extra_style", self.Defaults.extra_style),
            "header_class":kwargs.get("header_class", self.Defaults.header_class),
            "body_class":kwargs.get("body_class", self.Defaults.body_class),
            "footer_class":kwargs.get("footer_class", self.Defaults.footer_class),
            "title_class":kwargs.get("title_class", self.Defaults.title_class),
            "icon_class":kwargs.get("icon_class", self.Defaults.icon_class) ,
        }
    
