from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import DocenteViewSet, egressos_agregados

router = SimpleRouter()
router.register(r'docentes', DocenteViewSet, basename='suap-docentes')

urlpatterns = [
    path('egressos/', egressos_agregados, name='suap-egressos-list'),
] + router.urls