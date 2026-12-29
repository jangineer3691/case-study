from ..base import Molecule

from django_components import register, Default


@register('grid')
class Grid(Molecule):

    template_name = 'grid.html'
    css_file = 'grid.css'

    class Variants:
        BOX = 'box'
        CARD = 'card'
        IMG = 'image'
        ICON = 'icon'

    class Defaults:
        extra_class:str = ""
        container_class:str = ""
        row_class:str = ""
        col_class:str = ""
        item_class:str = "text-center"
        cols:int = 3
        variant:str = 'box'
        icon_class:str = ""
        icon_size:str = "xl"
        icon_color:str = ""
        fluid:bool = False

    


    def get_template_data(self, args, kwargs, slots, context):
        data = super().get_template_data(args, kwargs, slots, context)
        extra_class = kwargs.get('extra_class', self.Defaults.extra_class)
        container_class = kwargs.get('container_class', self.Defaults.container_class)
        row_class = kwargs.get('row_class', self.Defaults.row_class)
        col_class = kwargs.get('col_class', self.Defaults.col_class)
        item_class = kwargs.get('item_class', self.Defaults.item_class)
        cols = kwargs.get('cols', self.Defaults.cols)
        variant = kwargs.get('variant', self.Defaults.variant)

        data = {
            "id": kwargs.get("id"),
            "items": kwargs.get("items", []),
            "extra_class": extra_class,
            "container_class": container_class,
            "row_class": row_class,
            "col_class": col_class,
            "item_class": item_class,
            "cols": cols,
            "variant": variant,
            "icon_class": kwargs.get('icon_class', self.Defaults.icon_class),
            "icon_size": kwargs.get('icon_size', self.Defaults.icon_size),
            "icon_color": kwargs.get('icon_color', self.Defaults.icon_color),
            "fluid": kwargs.get('fluid', self.Defaults.fluid),
        }
        #print(f"Grid Component Data: {data}")
        return data