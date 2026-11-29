from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, UpdateView

from users.models import Follow
from .forms import ArticleCommentForm, ArticleForm
from .models import Article, ArticleComment, ArticleImage, ArticleViews, Category

ARTICLES_PER_PAGE = 9

# Варианты сортировки: значение из URL (?sort=...) -> (поле для order_by, подпись на сайте).
# Принимаем только значения из этого словаря - иначе любой мог бы передать ?sort=что-угодно и уронить сайт.
SORT_OPTIONS = {
    'new': ('-created_at', 'Сначала новые'),
    'old': ('created_at', 'Сначала старые'),
    'popular': ('-views_quantity', 'Популярные'),
    'liked': ('-likes_count', 'Больше лайков'),
    'name': ('name', 'По названию'),
}


def is_ajax(request):
    """Запрос пришёл из нашего JavaScript (fetch), а не обычным переходом по ссылке."""
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def articles_with_counts(queryset=None):
    """
    Базовый запрос для списков статей.
    select_related - подтягивает категорию и автора одним JOIN, без лишних запросов на каждую карточку.
    annotate - считает лайки и комментарии прямо в SQL.
    order_by - явная сортировка (в запросах с GROUP BY Django не применяет Meta.ordering).
    """
    if queryset is None:
        queryset = Article.objects.all()
    return queryset.select_related('category', 'user__profile').annotate(
        likes_count=Count('liked_by', distinct=True),
        comments_count=Count('comments', distinct=True),
    ).order_by('-created_at')


def paginate(request, queryset, per_page=ARTICLES_PER_PAGE):
    return Paginator(queryset, per_page).get_page(request.GET.get('page'))


# ---------- Страницы ----------

def home_page(request):
    articles = articles_with_counts()

    latest = list(articles[:11])  # одним запросом: 1 главная + 4 сбоку + 6 в сетке
    context = {
        'featured': latest[0] if latest else None,
        'top_stories': latest[1:5],
        'fresh_articles': latest[5:11],
        'popular_articles': articles.order_by('-views_quantity')[:5],
    }
    return render(request, 'main/index.html', context)


def news_page(request):
    articles = articles_with_counts()

    # Фильтр по категории: ?category=3 (старый вариант ?category_id=3 тоже работает)
    category_id = request.GET.get('category') or request.GET.get('category_id')
    current_category = None
    if category_id and category_id.isdigit():
        current_category = get_object_or_404(Category, pk=category_id)
        articles = articles.filter(category=current_category)

    sort = request.GET.get('sort', 'new')
    if sort not in SORT_OPTIONS:
        sort = 'new'
    articles = articles.order_by(SORT_OPTIONS[sort][0], '-pk')

    context = {
        'articles': paginate(request, articles),
        'current_category': current_category,
        'sort': sort,
        'sort_options': {key: label for key, (_, label) in SORT_OPTIONS.items()},
    }
    return render(request, 'main/news.html', context)


def article_detail_page(request, article_id):
    article = get_object_or_404(articles_with_counts(), pk=article_id)

    # Уникальные просмотры: каждый авторизованный пользователь засчитывается один раз
    if request.user.is_authenticated:
        _, created = ArticleViews.objects.get_or_create(article=article, user=request.user)
        if created:
            article.views_quantity += 1
            article.save(update_fields=['views_quantity'])

    user = request.user
    context = {
        'article': article,
        'images': article.images.all(),
        'comments': article.comments.select_related('user__profile'),
        'form': ArticleCommentForm(),
        'related_articles': articles_with_counts(
            Article.objects.filter(category=article.category).exclude(pk=article.pk)
        )[:3],
        'dislikes_count': article.disliked_by.count(),
        'has_liked': user.is_authenticated and article.liked_by.filter(pk=user.pk).exists(),
        'has_disliked': user.is_authenticated and article.disliked_by.filter(pk=user.pk).exists(),
        'is_following': user.is_authenticated and Follow.objects.filter(follower=user, author=article.user).exists(),
    }
    return render(request, 'main/detail.html', context)


def search(request):
    query = request.GET.get('q', '').strip()
    articles = Article.objects.none()  # пустой запрос, если искать нечего
    if query:
        articles = articles_with_counts().filter(
            Q(name__icontains=query) | Q(short_description__icontains=query) | Q(full_description__icontains=query)
        )

    context = {
        'query': query,
        'articles': paginate(request, articles),
        'results_count': articles.count(),
    }
    return render(request, 'main/search.html', context)


@login_required
def feed_page(request):
    """Лента подписок: посты авторов, на которых подписан пользователь."""
    authors = Follow.objects.filter(follower=request.user).values('author')
    articles = articles_with_counts().filter(user__in=authors)
    context = {
        'articles': paginate(request, articles),
        'following_count': authors.count(),
    }
    return render(request, 'main/feed.html', context)


def about_page(request):
    context = {
        'stats': {
            'articles': Article.objects.count(),
            'categories': Category.objects.count(),
            'comments': ArticleComment.objects.count(),
        },
    }
    return render(request, 'main/about.html', context)


# ---------- Создание, редактирование, удаление поста ----------

def save_gallery(article, files):
    for file in files:
        ArticleImage.objects.create(article=article, image=file)


@login_required
def create_post(request):
    if request.method == 'POST':
        form = ArticleForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.user = request.user  # автор - текущий пользователь, а не значение из формы
            article.save()
            save_gallery(article, form.cleaned_data['gallery'])
            messages.success(request, 'Пост опубликован!')
            return redirect(article)
    else:
        form = ArticleForm()
    return render(request, 'main/article_form.html', {'form': form})


class AuthorRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Пускает только автора поста. Остальным - 403 Forbidden."""

    def test_func(self):
        return self.get_object().user == self.request.user


class ArticleUpdateView(AuthorRequiredMixin, UpdateView):
    model = Article
    form_class = ArticleForm
    template_name = 'main/article_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)  # сохраняет пост и делает redirect на get_absolute_url()
        save_gallery(self.object, form.cleaned_data['gallery'])
        messages.success(self.request, 'Изменения сохранены.')
        return response


class ArticleDeleteView(AuthorRequiredMixin, DeleteView):
    model = Article
    template_name = 'main/article_confirm_delete.html'
    success_url = reverse_lazy('profile-page')

    def form_valid(self, form):
        messages.success(self.request, f'Пост «{self.object.name}» удалён.')
        return super().form_valid(form)


# ---------- Действия (лайки, комментарии) - работают и через AJAX, и без JS ----------

@require_POST
@login_required
def vote(request, article_id, action):
    article = get_object_or_404(Article, pk=article_id)

    if action not in ('like', 'dislike'):
        return JsonResponse({'error': 'Неизвестное действие'}, status=400)
    if article.user == request.user:
        return JsonResponse({'error': 'Нельзя голосовать за свой пост'}, status=403)

    article.toggle_vote(request.user, action)

    if is_ajax(request):
        return JsonResponse({
            'likes': article.liked_by.count(),
            'dislikes': article.disliked_by.count(),
            'liked': article.liked_by.filter(pk=request.user.pk).exists(),
            'disliked': article.disliked_by.filter(pk=request.user.pk).exists(),
        })
    return redirect(article)


@require_POST
@login_required
def add_comment(request, article_id):
    article = get_object_or_404(Article, pk=article_id)
    form = ArticleCommentForm(data=request.POST)

    if not form.is_valid():
        if is_ajax(request):
            return JsonResponse({'error': 'Комментарий не может быть пустым'}, status=400)
        messages.error(request, 'Комментарий не может быть пустым.')
        return redirect(article)

    comment = form.save(commit=False)
    comment.article = article
    comment.user = request.user
    comment.save()

    if is_ajax(request):
        # Возвращаем готовый HTML комментария - JS просто вставит его на страницу
        html = render_to_string('main/components/_comment.html', {'comment': comment, 'article': article, 'is_new': True},
                                request=request)
        return JsonResponse({'html': html, 'count': article.comments.count()})
    return redirect(f'{article.get_absolute_url()}#comments')


@require_POST
@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(ArticleComment.objects.select_related('article'), pk=comment_id)
    article = comment.article

    # Удалить может автор комментария или автор поста
    if request.user not in (comment.user, article.user):
        return JsonResponse({'error': 'Нет прав'}, status=403)

    comment.delete()
    if is_ajax(request):
        return JsonResponse({'count': article.comments.count()})
    return redirect(f'{article.get_absolute_url()}#comments')
