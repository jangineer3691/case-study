# templatetags/number_filters.py
from django import template

register = template.Library()

@register.filter
def dots(value):
    return f"{value:,}".replace(",", ".")