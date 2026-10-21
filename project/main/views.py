from django.shortcuts import render, redirect
from .models import HomeSlider, Category, Article, ArticleImage, Like, Dislike, ArticleViews
from .forms import ArticleCommentForm, ArticleForm
from django.core.paginator import Paginator
from django.views.generic import UpdateView, DeleteView


class ArticleUpdateView(UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = 'main/create-post.html'


class ArticleDeleteView(DeleteView):
    model = Article
    template_name = 'main/article_confirm_delete.html'
    success_url = '/'


# select * from homeslider;
# ORM

# python manage.py runserver
# python project\manage.py runserver
# cd project

# python manage.py migrate


def home_page(request):
    photos = HomeSlider.objects.all()  # Model.objects.all() - select * from main_homeslider;
    all_articles = Article.objects.all()

    recently_added_articles = all_articles.order_by('-created_at')  # order by created_at desc
    most_viewed_articles = all_articles.order_by('-views_quantity')

    for article in recently_added_articles:
        try:
            article.likes
        except Exception as e:
            Like.objects.create(article=article)

        try:
            article.dislikes
        except Exception as e:
            Dislike.objects.create(article=article)

    context = {
        'photos': photos,
        'recently_added_articles': recently_added_articles[:4],
        'most_viewed_articles': most_viewed_articles[:4]
    }

    return render(request, 'main/index.html', context)


def news_page(request):
    categories = Category.objects.all()

    query = request.GET.get('category_id')

    if not query:
        articles = Article.objects.all()
    else:
        articles = Article.objects.filter(category_id=query)
        # category_id integer
        # foreign key(category_id) references categories(id)
    order_query = request.GET.get('order')

    if order_query:
        articles = articles.order_by(order_query)

    paginator = Paginator(articles, 15)
    page = request.GET.get('page')
    articles = paginator.get_page(page)




    context = {
        'categories': categories,
        'articles': articles
    }
    return render(request, 'main/news.html', context)


def about_page(request):
    return render(request, 'main/about.html')


def article_detail_page(request, article_id):
    # .objects.get()
    article = Article.objects.get(id=article_id)  # 8
    article_images = ArticleImage.objects.filter(article=article)
    # article_images = ArticleImage.objects.filter(article_id=article_id)
    # article_images = article.articleimage_set.all()

    if request.method == 'POST':
        form = ArticleCommentForm(data=request.POST)
        if form.is_valid():
            form = form.save(commit=False)
            form.article = article
            form.user = request.user
            form.save()
            return redirect('news-detail', article.id)
    else:
        form = ArticleCommentForm()

    if request.user.is_authenticated:
        article_view = ArticleViews.objects.filter(article=article, user=request.user)
        if not article_view.exists():
            ArticleViews.objects.create(article=article, user=request.user)
            article.views_quantity += 1
            article.save()

    context = {
        'form': form,
        'article_detail': article,
        'article_images': article_images
    }

    return render(request, 'main/detail.html', context)


def create_post(request):
    if request.method == 'POST':
        form = ArticleForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            form = form.save(commit=False)
            form.user = request.user
            form.save()
            return redirect('news-detail', form.pk)
    else:
        form = ArticleForm()
    context = {
        'form': form
    }
    return render(request, 'main/create-post.html', context)

from django.shortcuts import get_object_or_404


def add_like_or_dislike(request, article_id, action):
    article = get_object_or_404(Article, pk=article_id)
    user = request.user

    if action == 'add_like':
        if user in article.likes.user.all():  # Список пользователей добавивгих лайк на статью
            article.likes.user.remove(user.id)  # удаляем пользователя из таблицы likes по его айди
        else:
            article.likes.user.add(user.id)
            article.dislikes.user.remove(user.id)
    elif action == 'add_dislike':
        if user in article.dislikes.user.all():
            article.dislikes.user.remove(user.id)
        else:
            article.dislikes.user.add(user.id)
            article.likes.user.remove(user.id)

    return redirect('news-detail', article.id)




# сделать страницу news
# http://127.0.0.1:8000/news/?category_id=123
# http://127.0.0.1:8000/news/<int:article_id>/
# http://127.0.0.1:8000/news/1/


# [[1, [1,2,3]], [2, [4,5,6]], [3, [7,8,9]]]

from django.db.models import Q

def search(request):
    query = request.GET.get('q')

    if query:
        articles = Article.objects.filter(
            Q(name__icontains=query) | Q(short_description__icontains=query) | Q(full_description__icontains=query)
        )
    else:
        articles = Article.objects.all()


    context = {
        'articles': articles
    }
    return render(request, 'main/search.html', context)