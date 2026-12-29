from .definitions import CRISP

PREDEFINED_PROCESSES = {
    "crisp-dm": CRISP,
}

def resolve(slug: str):
    if slug not in PREDEFINED_PROCESSES:
        raise ValueError(f"Process '{slug}' not predefined.")
    return PREDEFINED_PROCESSES.get(slug)