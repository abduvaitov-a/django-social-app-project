from django.db.models import Count

from .models import Category


def categories(request):
    """Добавляет список категорий (с количеством постов) в контекст каждого шаблона — для меню."""
    return {
        'nav_categories': Category.objects.annotate(articles_count=Count('articles')).order_by('name'),
    }
