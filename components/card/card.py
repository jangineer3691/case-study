from ..base import Molecule
from django_components import register, Default

@register("card")
class Card(Molecule):
    '''
    Generic Card Component Molecule for baisic entity representation as information item.
    Based on HTML Section Element <div> extended by Bootstrap Class <card> as stereotype.
    '''

    template_file = "card.html"
    css_file = "card.css"
    js_file = "card.js"
    bootstrap = "https://getbootstrap.com/docs/5.2/components/card/"
    component_name = 'card'


    class Defaults:
        extra_class=""
        body_class=""
        image_class="card-img-top"


    def get_template_data(self, args, kwargs, slots, context):

        return {
            "id": kwargs.get("id"),
            "slots": slots,
            "title": kwargs.get("title"),
            "subtitle": kwargs.get("subtitle"),
            "text": kwargs.get("text"),
            "link": kwargs.get("link"),
            "url": kwargs.get("url"),
            "tooltip": kwargs.get("tooltip"),
            "extra_class":kwargs.get("extra_class"),
            "extra_style":kwargs.get("extra_style"),
            "header_class":kwargs.get("header_class"),
            "body_class":kwargs.get("body_class"),
            "footer_class":kwargs.get("footer_class"),
            "title_class":kwargs.get("title_class"),
            "text_class":kwargs.get("text_class"),
            "image_class": kwargs.get("image_class"),
            "image_src": kwargs.get("image_src"),
            "image_alt": kwargs.get("image_alt"),
            

            

        }
    
@register("content-card-list")
class ListCard(Molecule):
    '''
    Generic Card List Component Molecule for baisic entity representation as information item.
    Based on HTML Section Element <div> extended by Bootstrap Class <card> as stereotype.
    '''

    template_file = "list_card.html"
    #css_file = "card_list.css"
    #js_file = "card_list.js"
    bootstrap = "https://getbootstrap.com/docs/5.2/components/card/"
    component_name = 'content-card-list'


    class Defaults:
        extra_class=""


    def get_context_data(self, title, items, id, add_form_url_name):
        return {
            "title": title,
            "items": items,
            "card_id": id,
            "add_form_url_name": add_form_url_name,
        }