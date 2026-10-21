from django.contrib.auth import login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import LoginForm, RegistrationForm


def user_logout(request):
    logout(request)
    return redirect('home-page')


def login_page(request):
    if request.user.is_authenticated:
        return redirect('home-page')

    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user is not None:
                login(request, user)
                return redirect('home-page')
    else:
        form = LoginForm()

    context = {
        'form': form
    }
    return render(request, 'users/login.html', context)


def registration_page(request):
    if request.method == 'POST':
        form = RegistrationForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('login-page')
    else:
        form = RegistrationForm()

    context = {
        'form': form
    }
    return render(request, 'users/registration.html', context)


from main.models import Article

@login_required(login_url='login-page')
def profile_page(request):
    articles = Article.objects.filter(user=request.user)
    total_views = sum([i.views_quantity for i in articles])

    total_comments = sum([i.comments.count() for i in articles])
    total_likes = sum([i.likes.user.all().count() for i in articles])
    total_dislikes = sum([i.dislikes.user.all().count() for i in articles])

    context = {
        'articles': articles,
        'total_views': total_views,
        'total_comments': total_comments,
        'total_likes': total_likes,
        'total_dislikes': total_dislikes
    }
    return render(request, 'users/profile.html', context)

