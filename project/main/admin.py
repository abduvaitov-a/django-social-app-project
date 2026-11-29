from django.contrib import admin
from django.db.models import Count
from unfold.admin import ModelAdmin, TabularInline

from . import models


@admin.register(models.Category)
class CategoryAdmin(ModelAdmin):
    list_display = ['id', 'name', 'color', 'articles_count']
    list_editable = ['color']

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_articles_count=Count('articles'))

    @admin.display(description='Постов', ordering='_articles_count')
    def articles_count(self, obj):
        return obj._articles_count


class ArticleImageInline(TabularInline):
    model = models.ArticleImage
    extra = 1


@admin.register(models.Article)
class ArticleAdmin(ModelAdmin):
    list_display = ['id', 'name', 'views_quantity', 'category', 'user', 'created_at']
    list_display_links = ['id', 'name']
    list_filter = ['category', 'user', 'created_at']
    list_editable = ['category', 'user']
    search_fields = ['name', 'short_description']
    filter_horizontal = ['liked_by', 'disliked_by']
    inlines = [ArticleImageInline]


@admin.register(models.ArticleComment)
class ArticleCommentAdmin(ModelAdmin):
    list_display = ['id', 'user', 'article', 'created_at']
    list_filter = ['user', 'article']
    search_fields = ['content']
