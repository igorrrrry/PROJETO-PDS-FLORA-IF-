
from django.core.exceptions import PermissionDenied


def usuario_admin(user):
    if user.is_authenticated and user.groups.filter(name='Admins').exists():
        return True

    raise PermissionDenied


def usuario_aluno(user):
    if user.is_authenticated and user.groups.filter(name='Alunos').exists():
        return True

    raise PermissionDenied
