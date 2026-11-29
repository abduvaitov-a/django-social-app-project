from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Profile(models.Model):
    """Дополнительные данные пользователя. Создаётся автоматически сигналом (см. signals.py)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='Пользователь')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='Аватар')
    bio = models.TextField(max_length=300, blank=True, verbose_name='О себе')

    def __str__(self):
        return f'Профиль {self.user.username}'

    def get_absolute_url(self):
        return reverse('author-page', args=[self.user.username])

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'


class Follow(models.Model):
    """Подписка: follower подписан на author."""
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following',
                                 verbose_name='Подписчик')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers', verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.follower} → {self.author}'

    class Meta:
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        constraints = [
            # нельзя подписаться на одного автора дважды
            models.UniqueConstraint(fields=['follower', 'author'], name='unique_follow'),
        ]
