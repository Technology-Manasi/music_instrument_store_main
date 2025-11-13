from django import template

register = template.Library()

@register.filter
def round_filter(value):
    """Rounds a floating-point number to the nearest integer."""
    return int(round(value))