
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout as auth_logout
from .forms import UsuarioForm
from django.views.decorators.http import require_POST


def cadastrar_usuario(request):

    if request.method == 'POST':
        form = UsuarioForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Conta criada com sucesso!'
            )

            return redirect('login')

    else:
        form = UsuarioForm()

    return render(
        request,
        'usuarios/cadastro.html',
        {'form': form}
    )

def login_usuario(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)
            return redirect('home')

        else:
            return render(request, 'usuarios/login.html', {
                'erro': 'Usuário ou senha incorretos.'
            })

    return render(request, 'usuarios/login.html')

@require_POST
def sair(request):
    auth_logout(request)
    return redirect('home')