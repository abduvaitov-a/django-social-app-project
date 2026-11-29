from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from main.models import Article, Category
from .models import Follow, Profile

AJAX = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}


class AuthTests(TestCase):
    def test_profile_created_automatically(self):
        user = User.objects.create_user('newbie', password='pass12345!')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_registration_logs_user_in(self):
        response = self.client.post(reverse('registration-page'), {
            'username': 'newbie', 'first_name': 'Новичок', 'email': 'new@example.com',
            'password1': 'Strong-pass-123', 'password2': 'Strong-pass-123',
        })
        self.assertRedirects(response, reverse('edit-profile'))
        self.assertEqual(int(self.client.session['_auth_user_id']), User.objects.get(username='newbie').pk)

    def test_login_redirects_to_next(self):
        User.objects.create_user('user', password='pass12345!')
        response = self.client.post(f"{reverse('login-page')}?next=/news/",
                                    {'username': 'user', 'password': 'pass12345!'})
        self.assertRedirects(response, '/news/')

    def test_login_ignores_external_next(self):
        User.objects.create_user('user', password='pass12345!')
        response = self.client.post(f"{reverse('login-page')}?next=https://evil.com/",
                                    {'username': 'user', 'password': 'pass12345!'})
        self.assertRedirects(response, reverse('home-page'))

    def test_logout_only_by_post(self):
        user = User.objects.create_user('user', password='pass12345!')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('user-logout')).status_code, 405)
        self.client.post(reverse('user-logout'))
        self.assertNotIn('_auth_user_id', self.client.session)


class ProfileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user('author', password='pass12345!')
        cls.reader = User.objects.create_user('reader', password='pass12345!')
        category = Category.objects.create(name='Спорт')
        cls.article = Article.objects.create(name='Пост', short_description='...', category=category,
                                             user=cls.author, views_quantity=10)
        cls.article.liked_by.add(cls.reader)

    def test_author_page_shows_stats(self):
        response = self.client.get(reverse('author-page', args=['author']))
        stats = response.context['stats']
        self.assertEqual((stats['articles'], stats['views'], stats['likes']), (1, 10, 1))

    def test_unknown_author_404(self):
        self.assertEqual(self.client.get(reverse('author-page', args=['nobody'])).status_code, 404)

    def test_me_redirects_to_own_page(self):
        self.client.force_login(self.reader)
        self.assertRedirects(self.client.get(reverse('profile-page')), reverse('author-page', args=['reader']))

    def test_edit_profile(self):
        self.client.force_login(self.reader)
        self.client.post(reverse('edit-profile'), {'first_name': 'Читатель', 'last_name': '', 'email': '',
                                                   'bio': 'Люблю новости'})
        self.reader.refresh_from_db()
        self.assertEqual(self.reader.first_name, 'Читатель')
        self.assertEqual(self.reader.profile.bio, 'Люблю новости')


class FollowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user('author', password='pass12345!')
        cls.reader = User.objects.create_user('reader', password='pass12345!')

    def follow(self, username='author'):
        return self.client.post(reverse('toggle-follow', args=[username]), **AJAX)

    def test_follow_and_unfollow(self):
        self.client.force_login(self.reader)
        self.assertEqual(self.follow().json(), {'following': True, 'followers': 1})
        self.assertEqual(self.follow().json(), {'following': False, 'followers': 0})

    def test_cannot_follow_yourself(self):
        self.client.force_login(self.author)
        self.assertEqual(self.follow('author').status_code, 400)
        self.assertFalse(Follow.objects.exists())

    def test_feed_shows_followed_authors_only(self):
        category = Category.objects.create(name='Спорт')
        Article.objects.create(name='От автора', short_description='...', category=category, user=self.author)
        stranger = User.objects.create_user('stranger', password='pass12345!')
        Article.objects.create(name='От незнакомца', short_description='...', category=category, user=stranger)

        self.client.force_login(self.reader)
        self.follow()
        names = [a.name for a in self.client.get(reverse('feed-page')).context['articles']]
        self.assertEqual(names, ['От автора'])
