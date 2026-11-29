"""
Тесты приложения main. Запуск:  python manage.py test
Каждый тест работает с отдельной пустой тестовой базой — реальные данные не трогаются.
"""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Article, ArticleComment, Category

AJAX = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}


class BaseTestCase(TestCase):
    """Общие данные для всех тестов: два пользователя, категория и пост."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user('author', password='pass12345!')
        cls.reader = User.objects.create_user('reader', password='pass12345!')
        cls.category = Category.objects.create(name='Спорт', color='#16a34a')
        cls.article = Article.objects.create(
            name='Тестовый пост', short_description='Кратко про футбол',
            full_description='Полный текст', category=cls.category, user=cls.author,
        )


class PagesTests(BaseTestCase):
    def test_public_pages_open(self):
        for url in [reverse('home-page'), reverse('news-page'), reverse('about-page'),
                    reverse('search'), self.article.get_absolute_url()]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_missing_article_returns_404(self):
        response = self.client.get(reverse('news-detail', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_category_filter(self):
        other = Category.objects.create(name='Музыка')
        Article.objects.create(name='Про музыку', short_description='...', category=other, user=self.author)

        response = self.client.get(reverse('news-page'), {'category': self.category.pk})
        names = [a.name for a in response.context['articles']]
        self.assertEqual(names, ['Тестовый пост'])

    def test_unknown_sort_does_not_crash(self):
        # раньше ?order=что-угодно передавался прямо в order_by и ронял сайт с ошибкой 500
        response = self.client.get(reverse('news-page'), {'sort': 'DROP TABLE'})
        self.assertEqual(response.status_code, 200)

    def test_search_finds_by_text(self):
        response = self.client.get(reverse('search'), {'q': 'футбол'})
        self.assertContains(response, 'Тестовый пост')
        self.assertEqual(response.context['results_count'], 1)

    def test_view_counted_once_per_user(self):
        self.client.force_login(self.reader)
        self.client.get(self.article.get_absolute_url())
        self.client.get(self.article.get_absolute_url())
        self.article.refresh_from_db()
        self.assertEqual(self.article.views_quantity, 1)


class PermissionsTests(BaseTestCase):
    def test_guest_cannot_create_post(self):
        response = self.client.get(reverse('create-post'))
        self.assertRedirects(response, f"{reverse('login-page')}?next={reverse('create-post')}")

    def test_user_can_create_post(self):
        self.client.force_login(self.reader)
        response = self.client.post(reverse('create-post'), {
            'name': 'Новый пост', 'short_description': 'Кратко',
            'full_description': 'Текст', 'category': self.category.pk,
        })
        article = Article.objects.get(name='Новый пост')
        self.assertEqual(article.user, self.reader)  # автором становится текущий пользователь
        self.assertRedirects(response, article.get_absolute_url())

    def test_only_author_can_edit(self):
        url = reverse('update-article', args=[self.article.pk])
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(url).status_code, 403)

        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_author_can_update_post(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('update-article', args=[self.article.pk]), {
            'name': 'Новое название', 'short_description': 'Кратко',
            'full_description': 'Текст', 'category': self.category.pk,
        })
        self.assertRedirects(response, self.article.get_absolute_url())
        self.article.refresh_from_db()
        self.assertEqual(self.article.name, 'Новое название')

    def test_only_author_can_delete(self):
        url = reverse('delete-article', args=[self.article.pk])
        self.client.force_login(self.reader)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertTrue(Article.objects.filter(pk=self.article.pk).exists())

        self.client.force_login(self.author)
        self.client.post(url)
        self.assertFalse(Article.objects.filter(pk=self.article.pk).exists())


class VoteTests(BaseTestCase):
    def vote(self, action):
        return self.client.post(reverse('add-vote', args=[self.article.pk, action]), **AJAX)

    def test_like_toggles(self):
        self.client.force_login(self.reader)
        self.assertEqual(self.vote('like').json()['likes'], 1)
        self.assertEqual(self.vote('like').json()['likes'], 0)  # повторное нажатие снимает лайк

    def test_like_and_dislike_are_exclusive(self):
        self.client.force_login(self.reader)
        self.vote('like')
        data = self.vote('dislike').json()
        self.assertEqual((data['likes'], data['dislikes']), (0, 1))

    def test_author_cannot_vote_for_own_post(self):
        self.client.force_login(self.author)
        self.assertEqual(self.vote('like').status_code, 403)

    def test_vote_requires_post(self):
        self.client.force_login(self.reader)
        url = reverse('add-vote', args=[self.article.pk, 'like'])
        self.assertEqual(self.client.get(url).status_code, 405)


class CommentTests(BaseTestCase):
    def test_add_comment_ajax(self):
        self.client.force_login(self.reader)
        response = self.client.post(reverse('add-comment', args=[self.article.pk]),
                                    {'content': 'Отличный пост'}, **AJAX)
        self.assertEqual(response.json()['count'], 1)
        self.assertIn('Отличный пост', response.json()['html'])

    def test_empty_comment_rejected(self):
        self.client.force_login(self.reader)
        response = self.client.post(reverse('add-comment', args=[self.article.pk]), {'content': ''}, **AJAX)
        self.assertEqual(response.status_code, 400)

    def test_guest_cannot_comment(self):
        self.client.post(reverse('add-comment', args=[self.article.pk]), {'content': 'Спам'})
        self.assertEqual(ArticleComment.objects.count(), 0)

    def test_stranger_cannot_delete_comment(self):
        comment = ArticleComment.objects.create(article=self.article, user=self.author, content='Мой')
        stranger = User.objects.create_user('stranger', password='pass12345!')
        self.client.force_login(stranger)
        self.client.post(reverse('delete-comment', args=[comment.pk]), **AJAX)
        self.assertTrue(ArticleComment.objects.filter(pk=comment.pk).exists())
