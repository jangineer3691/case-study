from ..base import Organism
from typing import NamedTuple, Optional
from django_components import register, Default, SlotInput

import uuid

from pprint import pprint as pp

@register('section')
class Section(Organism):

    template_name = 'section.html'
    css_file = 'section.css'
    js_file = 'section.js'
    html_tag: str = "section"
    bootstrap_tag: str = "container"

    class Args(NamedTuple):
        fluid: bool = False
        divider: bool = True

    class Kwargs(NamedTuple):
        id: Optional[str] = None
        title: Optional[str] = None
        subtitle: Optional[str] = None
        content: Optional[str] = None
        extra_class: str = ""
        container_class: str = ""
        header_class: str = ""
        divider_class: str = ""
        footer_class: str = ""
        row_class: str = "g-1"
        col_class: str = ""
        body_class: str = ""
        title_class: str = ""
        subtitle_class: str = ""
        icon_class: str = ""
        fluid: bool = False
        divider: bool = True

    
    class Slots(NamedTuple):
        default: Optional[SlotInput] = None
        header: Optional[SlotInput] = None
        body: Optional[SlotInput] = None
        left: Optional[SlotInput] = None
        center: Optional[SlotInput] = None
        right: Optional[SlotInput] = None
        footer: Optional[SlotInput] = None

    def get_template_data(self, args:Args, kwargs:Kwargs, slots:Slots, context):
        data = kwargs._asdict()
        data["slots"] = slots
        data["fluid"] = args.fluid
        data["divider"] = args.divider
        data["id"] = kwargs.id or f"section-{uuid.uuid4().hex[:8]}"
        data["fluid"] = kwargs.fluid
        data["divider"] = kwargs.divider
        return data