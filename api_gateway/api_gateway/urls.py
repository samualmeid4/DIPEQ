from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

from gateway.forms import EmailOrUsernameAuthenticationForm

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        'accounts/login/',
        auth_views.LoginView.as_view(
            authentication_form=EmailOrUsernameAuthenticationForm,
        ),
        name='login',
    ),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    # Dashboard e API REST do gateway
    path('', include('gateway.urls')),
    path('api/', include('gateway.urls')),
]


