"""Permite login com nome de usuário OU e-mail (mesma senha)."""

from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()


class EmailOrUsernameBackend(ModelBackend):
    """
    Tenta primeiro o fluxo padrão (username + senha).
    Se falhar, trata o valor digitado como e-mail (case-insensitive).
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        username = username.strip()

        user = super().authenticate(
            request, username=username, password=password, **kwargs
        )
        if user is not None:
            return user

        try:
            user_obj = User.objects.get(email__iexact=username)
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            return None

        if user_obj.check_password(password) and self.user_can_authenticate(user_obj):
            return user_obj
        return None
