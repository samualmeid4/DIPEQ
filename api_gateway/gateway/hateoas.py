"""URLs absolutas para HATEOAS (RFC 8288 / estilo HAL)."""

from django.urls import reverse


def abs_reverse(request, viewname, *, kwargs=None, args=None, query=None):
    """
    Monta URI absoluta para uma view nomeada pelo DRF router.
    """
    if kwargs is not None:
        path = reverse(viewname, kwargs=kwargs)
    elif args is not None:
        path = reverse(viewname, args=args)
    else:
        path = reverse(viewname)
    if query:
        path = f'{path}?{query}'
    return request.build_absolute_uri(path)
