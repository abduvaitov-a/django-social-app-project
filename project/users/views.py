from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from main.models import Article, ArticleComment
from main.views import articles_with_counts, is_ajax, paginate
from .forms import LoginForm, ProfileForm, RegistrationForm, UserUpdateForm
from .models import Follow


def login_page(request):
    if request.user.is_authenticated:
        return redirect('home-page')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'С возвращением, {user.first_name or user.username}!')

        # Если пользователя отправили на вход с другой страницы (?next=/news/create/) — вернём его туда.
        # Проверяем, что ссылка ведёт на наш сайт, а не на чужой (защита от open redirect).
        next_url = request.GET.get('next')
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect('home-page')

    return render(request, 'users/login.html', {'form': form})


def registration_page(request):
    if request.user.is_authenticated:
        return redirect('home-page')

    form = RegistrationForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)  # сразу входим, чтобы не заставлять вводить пароль ещё раз
        messages.success(request, 'Аккаунт создан. Добро пожаловать!')
        return redirect('edit-profile')

    return render(request, 'users/registration.html', {'form': form})


@require_POST
def user_logout(request):
    # Выход только через POST: иначе любая картинка/ссылка на чужом сайте могла бы разлогинить пользователя
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('home-page')


@login_required
def profile_page(request):
    """«Мой профиль» — это публичная страница текущего пользователя."""
    return redirect('author-page', username=request.user.username)


def author_page(request, username):
    author = get_object_or_404(User.objects.select_related('profile'), username=username)
    articles = articles_with_counts(Article.objects.filter(user=author))

    stats = {
        'articles': articles.count(),
        'views': articles.aggregate(total=Sum('views_quantity'))['total'] or 0,
        # liked_by.through — служебная таблица связи «статья ↔ пользователь, который лайкнул»
        'likes': Article.liked_by.through.objects.filter(article__user=author).count(),
        'comments': ArticleComment.objects.filter(article__user=author).count(),
        'followers': author.followers.count(),
        'following': author.following.count(),
    }
    is_following = (request.user.is_authenticated
                    and Follow.objects.filter(follower=request.user, author=author).exists())

    context = {
        'author': author,
        'articles': paginate(request, articles),
        'stats': stats,
        'is_following': is_following,
        'is_owner': request.user == author,
    }
    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    user_form = UserUpdateForm(data=request.POST or None, instance=request.user)
    profile_form = ProfileForm(data=request.POST or None, files=request.FILES or None,
                               instance=request.user.profile)

    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, 'Профиль обновлён.')
        return redirect('profile-page')

    return render(request, 'users/edit_profile.html', {'user_form': user_form, 'profile_form': profile_form})


@require_POST
@login_required
def toggle_follow(request, username):
    author = get_object_or_404(User, username=username)
    if author == request.user:
        return JsonResponse({'error': 'Нельзя подписаться на себя'}, status=400)

    follow, created = Follow.objects.get_or_create(follower=request.user, author=author)
    if not created:
        follow.delete()  # уже был подписан — отписываемся

    if is_ajax(request):
        return JsonResponse({'following': created, 'followers': author.followers.count()})
    return redirect('author-page', username=username)
