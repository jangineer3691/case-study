from ..base import Atom, Molecule
from django_components import register
from typing import TypedDict, NotRequired
from typing import NamedTuple, Optional

import uuid

@register("list")
class List(Atom):
    '''Basic List Molecule'''
    template_file = "list.html"
    documentation = "A list molecule to display a list of items in either ordered or unordered style"

    
    class Args(NamedTuple):
        ordered: bool = False

    class Kwargs(NamedTuple):
        id: Optional[str] = None
        items: list = []
        extra_class: str = ""
        item_class: str = ""
        ordered: bool = False
    """
    class ComponentKwargs(TypedDict, total=False):
            items: list
            id:str
            extra_class: str
            item_class: str
            
        
        class ComponentArgs(TypedDict,total=False):
            ordered:str
            variant:str
    
    """
    
        

    class Defaults:
        extra_class = ""
        item_class = ""
        ordered = False
        items = []

  
    def is_ordered(self, args):
        return ('ordered' in args)

    def get_template_data(self, args:Args ,kwargs:Kwargs, slots, context):
        data = kwargs._asdict()
        data["id"] = kwargs.id or f"list    -{uuid.uuid4().hex[:8]}"
        data["slots"] = slots
        return data
    
@register("list-group")
class ListGroup(Molecule):
    template_file = "list_group.html"
    documentation = "A list group molecule to display a list of items in a grouped style"

    class Defaults:
        extra_class = ""
        item_class = "list-group-item"
        item_extra_class = ""
        id = None
        ordered = False
        

    def get_template_data(self, args, kwargs, slots, context):

        return {
            "id": kwargs.get("id"),
            "extra_class": kwargs.get("extra_class"),
            "item_class": kwargs.get("item_class"),
            "items": kwargs.get("items"),
            "ordered": kwargs.get("ordered"),
        }