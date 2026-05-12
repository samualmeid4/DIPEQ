"""HATEOAS — URIs absolutas para o mock SUAP."""

from django.urls import reverse


def abs_reverse(request, viewname, *, kwargs=None):
    if kwargs:
        path = reverse(viewname, kwargs=kwargs)
    else:
        path = reverse(viewname)
    return request.build_absolute_uri(path)


def links_self(request):
    return request.build_absolute_uri(request.get_full_path())


def links_docente(request, lattes_id):
    return {
        'self': abs_reverse(request, 'suap-docentes-detail', kwargs={'pk': lattes_id}),
        'producoes': abs_reverse(
            request, 'suap-docentes-producoes', kwargs={'pk': lattes_id}
        ),
        'projetos': abs_reverse(
            request, 'suap-docentes-projetos', kwargs={'pk': lattes_id}
        ),
        'egressos': abs_reverse(
            request, 'suap-docentes-egressos', kwargs={'pk': lattes_id}
        ),
    }
