from django.db import models
from django.contrib.auth.models import User

# auth.User

# main_table_name
# main_table_name_2
"""
create table main_category(
    id integer primary key autoincrement,
)
"""


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Категория'  # название таблицы в ед.числе
        verbose_name_plural = 'Категории'  # название таблицы во множ числе


class HomeSlider(models.Model):
    image = models.ImageField(upload_to='home-page/slider/', verbose_name='Фото')

    class Meta:
        verbose_name = 'Фото слайдера'
        verbose_name_plural = 'Фотки слайдера'


class Article(models.Model):
    name = models.CharField(max_length=60, unique=True, verbose_name='Название')
    short_description = models.TextField(verbose_name='Краткое описание')
    full_description = models.TextField(verbose_name='Полное описание', null=True, blank=True)
    preview = models.ImageField(verbose_name='Фото', upload_to='articles/previews/', null=True, blank=True)
    views_quantity = models.IntegerField(verbose_name='Кол-во просмотров', default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='Дата обновления', auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'


# news/previews/
# articles/id/photos/
# articles/2026/06/26/

def article_image_path(instance, filename):
    return f'articles/{instance.article.pk}/photos/{filename}'


class ArticleImage(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE,
                                verbose_name='Пост')
    image = models.ImageField(
        upload_to=article_image_path,
        verbose_name='Фото'
    )  # instance, filename

    class Meta:
        verbose_name = 'Фото статьи'
        verbose_name_plural = 'Фото статей'


class ArticleComment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, verbose_name='Статья', related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь', related_name='comments')
    content = models.TextField(verbose_name='Комментарий')

    def __str__(self):
        return f'Комментарий для: {self.article} от {self.user}'

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class Like(models.Model):
    article = models.OneToOneField(Article, on_delete=models.CASCADE, related_name='likes')
    user = models.ManyToManyField(User, related_name='likes')


class Dislike(models.Model):
    article = models.OneToOneField(Article, on_delete=models.CASCADE, related_name='dislikes')
    user = models.ManyToManyField(User, related_name='dislikes')


class ArticleViews(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)


# article.likes.user.all
