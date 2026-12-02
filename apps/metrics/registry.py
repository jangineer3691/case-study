# metrics/registry.py
import importlib


def resolve_callable(dotted_path: str):
    """Import 'module.sub:ClassOrFunc' or 'module.sub.ClassOrFunc'."""
    if ":" in dotted_path:
        module_path, attr = dotted_path.split(":")
    else:
        module_path, attr = dotted_path.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, attr)