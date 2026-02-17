from django import template

register = template.Library()


@register.filter
def multiply(value, arg):
    """Multiply a number by the given argument."""
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return 0
