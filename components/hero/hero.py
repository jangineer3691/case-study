from ..base import Organism

from django_components import register, Default


@register('hero')
class Hero(Organism):

    template_name = 'hero.html'
    css_file = 'hero.css'

    class Variants:
        A = 'a'

    class Defaults:
        extra_class:str = "py-5"
        container_class:str = ""
        title_class:str = ""
        content_class:str = ""
        image_class:str = "shadow"
        wrapper_class:str = ""
        primary_button_class:str = ""
        secondary_button_class:str = ""
        fluid:bool = False
        divider:bool = False

    


    def get_template_data(self,args,kwargs,slots,context):

        return {
            "id": kwargs.get("id"),
            "title": kwargs.get("title"),
            "content": kwargs.get("content"),
            "primary_button_text": kwargs.get("primary_button_text"),
            "primary_button_url": kwargs.get("primary_button_url"),
            "secondary_button_text": kwargs.get("secondary_button_text"),
            "secondary_button_url": kwargs.get("secondary_button_url"),
            "image": kwargs.get("image"),
            "bg_image": kwargs.get("bg_image"), 
            "extra_class": kwargs.get("extra_class", self.Defaults.extra_class),
            "container_class": kwargs.get("container_class", self.Defaults.container_class),
            "title_class": kwargs.get("title_class", self.Defaults.title_class),
            "content_class": kwargs.get("content_class", self.Defaults.content_class),
            "image_class": kwargs.get("image_class", self.Defaults.image_class),
            "primary_button_class": kwargs.get("primary_button_class", self.Defaults.primary_button_class),
            "wrapper_class": kwargs.get("wrapper_class", self.Defaults.wrapper_class),
            "secondary_button_class": kwargs.get("secondary_button_class", self.Defaults.secondary_button_class),
            "fluid": kwargs.get("fluid", self.Defaults.fluid),
            "divider": kwargs.get("divider", self.Defaults.divider),
             

        }