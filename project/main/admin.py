from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline, StackedInline

from . import models


class CategoryAdmin(ModelAdmin):
    pass


@admin.register(models.HomeSlider)
class HomeSliderAdmin(ModelAdmin):
    pass

# soft delete

class ArticleImageInline(TabularInline):
    model = models.ArticleImage
    extra = 1


@admin.register(models.ArticleComment)
class ArticleCommentAdmin(ModelAdmin):
    list_display = ['id', 'user', 'article']
    list_filter = ['user', 'article']


@admin.register(models.Article)
class ArticleAdmin(ModelAdmin):
    list_display = ['id', 'name', 'views_quantity', 'category', 'user']
    list_display_links = ['id', 'name']
    list_filter = ['category', 'user', 'created_at']
    list_editable = ['category', 'user']
    inlines = [ArticleImageInline]





admin.site.register(models.Category, CategoryAdmin)  # регистрируем таблицу в админ панели
