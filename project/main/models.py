from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    # Цвет бейджа категории на сайте, например #e11d48
    color = models.CharField(max_length=7, default='#4f46e5', verbose_name='Цвет (HEX)')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('news-page') + f'?category={self.pk}'

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']


class Article(models.Model):
    name = models.CharField(max_length=60, unique=True, verbose_name='Название')
    short_description = models.TextField(verbose_name='Краткое описание')
    full_description = models.TextField(verbose_name='Полное описание', null=True, blank=True)
    preview = models.ImageField(verbose_name='Обложка', upload_to='articles/previews/', null=True, blank=True)
    views_quantity = models.IntegerField(verbose_name='Кол-во просмотров', default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория',
                                 related_name='articles')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор', related_name='articles')
    # Кто поставил лайк / дизлайк. ManyToMany: один пользователь — много статей, одна статья — много пользователей
    liked_by = models.ManyToManyField(User, related_name='liked_articles', blank=True, verbose_name='Лайки')
    disliked_by = models.ManyToManyField(User, related_name='disliked_articles', blank=True,
                                         verbose_name='Дизлайки')
    created_at = models.DateTimeField(verbose_name='Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='Дата обновления', auto_now=True)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('news-detail', args=[self.pk])

    @property
    def reading_time(self):
        """Примерное время чтения в минутах (≈200 слов в минуту)."""
        words = len(f'{self.short_description} {self.full_description or ""}'.split())
        return max(1, round(words / 200))

    def toggle_vote(self, user, action):
        """Ставит или снимает лайк/дизлайк. Лайк и дизлайк взаимоисключающие."""
        if action == 'like':
            target, opposite = self.liked_by, self.disliked_by
        else:
            target, opposite = self.disliked_by, self.liked_by

        if target.filter(pk=user.pk).exists():
            target.remove(user)          # повторное нажатие снимает голос
        else:
            target.add(user)
            opposite.remove(user)

    class Meta:
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'
        ordering = ['-created_at']


def article_image_path(instance, filename):
    """Фото каждого поста хранятся в отдельной папке: articles/<id>/photos/<файл>."""
    return f'articles/{instance.article.pk}/photos/{filename}'


class ArticleImage(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, verbose_name='Пост', related_name='images')
    image = models.ImageField(upload_to=article_image_path, verbose_name='Фото')

    class Meta:
        verbose_name = 'Фото статьи'
        verbose_name_plural = 'Фото статей'


class ArticleComment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, verbose_name='Статья', related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь', related_name='comments')
    content = models.TextField(verbose_name='Комментарий')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата')

    def __str__(self):
        return f'Комментарий для: {self.article} от {self.user}'

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']


class ArticleViews(models.Model):
    """Уникальный просмотр: один пользователь засчитывается для статьи только один раз."""
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        verbose_name = 'Просмотр'
        verbose_name_plural = 'Просмотры'
        constraints = [
            models.UniqueConstraint(fields=['article', 'user'], name='unique_article_view'),
        ]
