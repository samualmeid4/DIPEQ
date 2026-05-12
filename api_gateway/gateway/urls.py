from django.urls import path
from rest_framework.routers import SimpleRouter
from . import views

router = SimpleRouter()
router.register(r'programas', views.ProgramaViewSet, basename='programas')
router.register(r'docentes', views.DocenteViewSet, basename='docentes')
router.register(r'dashboard', views.DashboardGlobalViewSet, basename='dashboard')

urlpatterns = [
    # Dashboard HTML principal
    path('', views.dashboard, name='dashboard'),
] + router.urls