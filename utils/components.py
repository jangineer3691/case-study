from django_components import registry

import dataclasses
import inspect
from typing import get_type_hints

def get_registry():
    return registry

def get_components():
    components = []
    for c in registry.all():
        component = registry.get(c)
        components.append({
            "name": component.__name__,
            "slug": c,
            "class": component,
            "classifier": component.__name__,
            "stereotype": component.Meta.stereotype if hasattr(component, "Meta") and hasattr(component.Meta, "stereotype") else None,
        })
    return components

def get_component(name):
    return registry.get(name)



def _type_name(tp):
    return tp.__name__ if inspect.isclass(tp) else str(tp).replace("typing.", "")


def describe_schema(cls):
    """Return [{name, type, required, default}] for a NamedTuple/dataclass/TypedDict."""
    if cls is None:
        return []
    try:
        hints = get_type_hints(cls)
    except Exception:
        hints = getattr(cls, "__annotations__", {})

    rows = []
    if dataclasses.is_dataclass(cls):
        for f in dataclasses.fields(cls):
            has_default = (
                f.default is not dataclasses.MISSING
                or f.default_factory is not dataclasses.MISSING
            )
            default = f.default if f.default is not dataclasses.MISSING else None
            rows.append({"name": f.name, "type": _type_name(hints.get(f.name, "")),
                         "required": not has_default,
                         "default": default if has_default else ""})
    elif hasattr(cls, "_fields"):  # NamedTuple
        defaults = getattr(cls, "_field_defaults", {})
        for name in cls._fields:
            rows.append({"name": name, "type": _type_name(hints.get(name, "")),
                         "required": name not in defaults,
                         "default": defaults.get(name, "")})
    else:  # TypedDict / plain annotated class
        required = getattr(cls, "__required_keys__", set(hints))
        for name, tp in hints.items():
            rows.append({"name": name, "type": _type_name(tp),
                         "required": name in required, "default": ""})
    return rows


def _first_attr(cls, *names):
    for name in names:
        if hasattr(cls, name):
            return getattr(cls, name)
    return None


def describe_component(component_cls):
    defaults = _first_attr(component_cls, "Defaults")

    def with_defaults(rows):
        for row in rows:
            if defaults is not None and hasattr(defaults, row["name"]):
                row["default"] = getattr(defaults, row["name"])
        return rows

    blocks = [
        ("Args", with_defaults(describe_schema(_first_attr(component_cls, "ComponentArgs", "Args")))),
        ("Kwargs", with_defaults(describe_schema(_first_attr(component_cls, "ComponentKwargs", "Kwargs")))),
        ("Slots", with_defaults(describe_schema(_first_attr(component_cls, "ComponentSlots", "Slots")))),
    ]
    return {
        "name": component_cls.__name__,
        "doc": getattr(component_cls, "documentation", "") or inspect.getdoc(component_cls) or "",
        "blocks": blocks,
    }