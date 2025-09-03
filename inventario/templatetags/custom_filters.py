
from django.template import Library

register = Library()

@register.filter(name='get_item')
def get_item(dictionary, key):
    """
    Permite acceder a un valor de diccionario usando una variable como clave.
    Ahora comprueba si el diccionario es válido antes de buscar.
    """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None