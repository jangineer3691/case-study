from core.forms.generic import build_generic_modelform
from .models import Term

TermForm = build_generic_modelform(Term)
