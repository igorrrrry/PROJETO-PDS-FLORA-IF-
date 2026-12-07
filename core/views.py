from django.shortcuts import render, redirect
from django.utils.text import slugify
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from usuarios.permissions import usuario_admin
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator


from .models import Especie, FotoAluno
from .forms import EspecieForm
def administrador(user):
    return user.is_authenticated and user.is_staff



def home(request):
    return render(request, 'core/home.html')

def curiosidades(request):
    return render(request, 'core/curiosidades.html')

def especie(request):
    pesquisa = request.GET.get('pesquisa', '')

    especies = Especie.objects.all().order_by('nome')
    especie = especies
    if pesquisa:
        especies = especies.filter(nome__icontains=pesquisa)
        especie = especies

    paginator = Paginator(especies, 6)
    pagina = request.GET.get('page')
    especies = paginator.get_page(pagina)
    return render(request, 'core/especie.html', {'especies': especies, 'pesquisa': pesquisa, 'especie' : especie})

def sobre(request):
    return render (request, 'core/sobre.html')

def detalhe_especie(request, slug):

    especie = Especie.objects.get(slug=slug)

    usuario_aluno_ou_admin = (
        request.user.is_authenticated
        and request.user.groups.filter(
            name__in=['Alunos', 'Admins']
        ).exists()
    )
    if request.method == 'POST':

        foto = request.FILES.get('foto')

        nome_aluno = request.POST.get(
            'nome_aluno',
            ''
            )

        descricao = request.POST.get(
            'descricao',
            ''
            )

        if foto:
            FotoAluno.objects.create(
                especie=especie,
                foto=foto,
                nome_aluno=nome_aluno,
                descricao=descricao
            )
        return redirect('detalhe_especie',slug=especie.slug)

    fotos = especie.fotos_alunos.filter(aprovada=True).order_by('-data_envio')

    return render(request,'core/detalhe_especie.html',{'especie': especie,'fotos': fotos,   'usuario_aluno_ou_admin': usuario_aluno_ou_admin,}
)

@login_required
@user_passes_test(usuario_admin)
def gerenciar_fotos(request):

    fotos = FotoAluno.objects.select_related(
        'especie'
    ).order_by('-data_envio')
    foto = fotos
    paginator = Paginator(fotos, 6)
    fotos = paginator.get_page(request.GET.get('page'))

    return render(
        request,
        'core/gerenciamento(adm)/fotos_alunos.html',
        {
            'fotos': fotos,
            'foto' : foto
        }
    )


@login_required
@user_passes_test(usuario_admin)
@require_POST
def aprovar_foto(request, id):

    foto = FotoAluno.objects.filter(id=id).first()

    if foto is None:
        messages.error(request, 'Foto não encontrada!')
        return redirect('gerenciar_fotos')

    foto.aprovada = True
    foto.save()

    messages.success(request, 'Foto aprovada com sucesso!')

    return redirect('gerenciar_fotos')


@login_required
@user_passes_test(usuario_admin)
@require_POST
def rejeitar_foto(request, id):

    foto = FotoAluno.objects.filter(id=id).first()

    if foto is None:
        messages.error(request, 'Foto não encontrada!')
        return redirect('gerenciar_fotos')

    if foto.foto:
        foto.foto.delete(save=False)

    foto.delete()

    messages.success(request, 'Foto rejeitada com sucesso!')

    return redirect('gerenciar_fotos')

@login_required
@user_passes_test(usuario_admin)
def painel_admin(request):

    total_especies = Especie.objects.count()
    total_fotos = FotoAluno.objects.count()
    fotos_pendentes = FotoAluno.objects.filter(
        aprovada=False
    ).count()

    return render(
        request,
        'core/gerenciamento(adm)/inicial.html',
        {
            'total_especies': total_especies,
            'total_fotos': total_fotos,
            'fotos_pendentes': fotos_pendentes,
        }
    )


# =====================================
# READ - LISTAR ESPÉCIES
# =====================================
@login_required
@user_passes_test(usuario_admin)
def listar_especies(request):

    pesquisa = request.GET.get('pesquisa', '')

    especies = Especie.objects.all().order_by('nome')
    especie = especies
    if pesquisa:
        especies = especies.filter(nome__icontains=pesquisa)
        especie = especies

    paginator = Paginator(especies, 6)
    pagina = request.GET.get('page')
    especies = paginator.get_page(pagina)

    return render(
        request,
        'core/gerenciamento(adm)/listar.html',
        {
            'especies': especies,
            'pesquisa': pesquisa,
            'especie' :especie,
        }
    )


# =====================================
# CREATE - CADASTRAR ESPÉCIE
# =====================================
@login_required
@user_passes_test(usuario_admin)
def cadastrar_especie(request):

    if request.method == 'POST':
        form = EspecieForm(request.POST, request.FILES)

        if form.is_valid():
            especie = form.save(commit=False)

            base_slug = slugify(especie.nome) or 'especie'
            slug = base_slug
            contador = 1

            while Especie.objects.filter(slug=slug).exists():
                slug = f'{base_slug}-{contador}'
                contador += 1

            especie.slug = slug
            especie.save()

            messages.success(request, 'Espécie cadastrada com sucesso!')
            return redirect('listar_especies')

    else:
        form = EspecieForm()

    return render(
        request,
        'core/gerenciamento(adm)/cadastrar.html',
        {'form': form}
    )


# =====================================
# UPDATE - EDITAR ESPÉCIE
# =====================================
@login_required
@user_passes_test(usuario_admin)
def editar_especie(request, id):

    especie = Especie.objects.filter(id=id).first()

    if especie is None:
        messages.error(request, 'Espécie não encontrada!')
        return redirect('listar_especies')

    if request.method == 'POST':
        form = EspecieForm(
            request.POST,
            request.FILES,
            instance=especie
        )

        if form.is_valid():
            especie = form.save(commit=False)

            base_slug = slugify(especie.nome) or 'especie'
            slug = base_slug
            contador = 1

            while Especie.objects.filter(
                slug=slug
            ).exclude(id=especie.id).exists():
                slug = f'{base_slug}-{contador}'
                contador += 1

            especie.slug = slug
            especie.save()

            messages.success(request, 'Espécie atualizada com sucesso!')
            return redirect('listar_especies')

    else:
        form = EspecieForm(instance=especie)

    return render(
        request,
        'core/gerenciamento(adm)/editar.html',
        {
            'form': form,
            'especie': especie,
        }
    )

@login_required
@user_passes_test(usuario_admin)
def excluir_especie(request, id):
    especie = Especie.objects.filter(id=id).first()
    if especie is None:
        messages.error(request, 'Espécie não encontrada!')
        return redirect('listar_especies')

    if request.method == 'POST':
        nome = especie.nome
        especie.delete()
        messages.success(request,f'A espécie {nome} foi excluída com sucesso!')
        return redirect('listar_especies')
    return render(request,'core/gerenciamento(adm)/excluir.html',{'especie': especie})