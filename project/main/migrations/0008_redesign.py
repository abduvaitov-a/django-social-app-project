"""
Переход на новую схему:
- лайки/дизлайки теперь хранятся прямо в Article (ManyToMany liked_by / disliked_by),
  старые модели Like и Dislike удаляются, а их данные переносятся;
- слайдер HomeSlider убран (на главной теперь главная новость);
- у категории появился цвет, у комментария - дата.
"""
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


def copy_votes(apps, schema_editor):
    """Переносим голоса из старых таблиц Like/Dislike в новые поля Article."""
    Like = apps.get_model('main', 'Like')
    Dislike = apps.get_model('main', 'Dislike')
    for like in Like.objects.all():
        like.article.liked_by.add(*like.user.all())
    for dislike in Dislike.objects.all():
        dislike.article.disliked_by.add(*dislike.user.all())


def remove_duplicate_views(apps, schema_editor):
    """Перед уникальным ограничением удаляем возможные дубли просмотров."""
    ArticleViews = apps.get_model('main', 'ArticleViews')
    seen = set()
    for view in ArticleViews.objects.order_by('pk'):
        key = (view.article_id, view.user_id)
        if key in seen:
            view.delete()
        else:
            seen.add(key)


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0007_articleviews_dislike_like'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # --- новые поля ---
        migrations.AddField(
            model_name='article',
            name='liked_by',
            field=models.ManyToManyField(blank=True, related_name='liked_articles',
                                         to=settings.AUTH_USER_MODEL, verbose_name='Лайки'),
        ),
        migrations.AddField(
            model_name='article',
            name='disliked_by',
            field=models.ManyToManyField(blank=True, related_name='disliked_articles',
                                         to=settings.AUTH_USER_MODEL, verbose_name='Дизлайки'),
        ),
        migrations.RunPython(copy_votes, migrations.RunPython.noop),

        # --- удаляем старое ---
        migrations.DeleteModel(name='Like'),
        migrations.DeleteModel(name='Dislike'),
        migrations.DeleteModel(name='HomeSlider'),

        # --- категория ---
        migrations.AddField(
            model_name='category',
            name='color',
            field=models.CharField(default='#4f46e5', max_length=7, verbose_name='Цвет (HEX)'),
        ),
        migrations.AlterModelOptions(
            name='category',
            options={'ordering': ['name'], 'verbose_name': 'Категория', 'verbose_name_plural': 'Категории'},
        ),

        # --- статья ---
        migrations.AlterModelOptions(
            name='article',
            options={'ordering': ['-created_at'], 'verbose_name': 'Пост', 'verbose_name_plural': 'Посты'},
        ),
        migrations.AlterField(
            model_name='article',
            name='category',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='articles',
                                    to='main.category', verbose_name='Категория'),
        ),
        migrations.AlterField(
            model_name='article',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='articles',
                                    to=settings.AUTH_USER_MODEL, verbose_name='Автор'),
        ),
        migrations.AlterField(
            model_name='article',
            name='preview',
            field=models.ImageField(blank=True, null=True, upload_to='articles/previews/', verbose_name='Обложка'),
        ),
        migrations.AlterField(
            model_name='articleimage',
            name='article',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='images',
                                    to='main.article', verbose_name='Пост'),
        ),

        # --- комментарий ---
        migrations.AddField(
            model_name='articlecomment',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, default=django.utils.timezone.now, verbose_name='Дата'),
            preserve_default=False,
        ),
        migrations.AlterModelOptions(
            name='articlecomment',
            options={'ordering': ['created_at'], 'verbose_name': 'Комментарий',
                     'verbose_name_plural': 'Комментарии'},
        ),

        # --- просмотры ---
        migrations.RunPython(remove_duplicate_views, migrations.RunPython.noop),
        migrations.AlterModelOptions(
            name='articleviews',
            options={'verbose_name': 'Просмотр', 'verbose_name_plural': 'Просмотры'},
        ),
        migrations.AddConstraint(
            model_name='articleviews',
            constraint=models.UniqueConstraint(fields=('article', 'user'), name='unique_article_view'),
        ),
    ]
