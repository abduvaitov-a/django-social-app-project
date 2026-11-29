<div align="center">

# DjangoSocialApp — новостная платформа на Django

**Социальная новостная платформа:** авторы публикуют статьи с фотогалереями, читатели ставят лайки, комментируют и подписываются на авторов. Лайки, подписки и комментарии работают без перезагрузки страницы. Есть тёмная тема и адаптивная вёрстка.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-fetch%20API-F7DF1E?logo=javascript&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://img.shields.io/badge/tests-31%20passed-16a34a)

<img src="docs/screenshots/home.jpg" alt="Главная страница" width="900">

</div>

---

## Содержание

- [Возможности](#возможности)
- [Скриншоты](#скриншоты)
- [Технологии](#технологии)
- [Быстрый старт](#быстрый-старт)
- [Как это устроено](#как-это-устроено)
- [Модель данных](#модель-данных)
- [Маршруты](#маршруты)
- [Тесты](#тесты)
- [Структура проекта](#структура-проекта)

## Возможности

**Публикации**
- Создание, редактирование и удаление постов с обложкой и фотогалереей; несколько фото можно загрузить за раз.
- Редактировать и удалять пост может только его автор, остальные получают 403.
- 8 категорий с цветными бейджами. Цвет категории задаётся в админке.
- Время чтения, уникальные просмотры (каждый пользователь засчитывается один раз), блок «Ещё в этой категории».

**Лента и поиск**
- Главная страница: главная новость, топ-4, свежие публикации, «Популярное» и облако категорий.
- Лента с фильтром по категории, пятью вариантами сортировки и пагинацией, которая не сбрасывает фильтры.
- Поиск по заголовку и тексту с подсчётом результатов.

**Социальные функции**
- Лайки и дизлайки взаимоисключающие, повторное нажатие снимает голос. Работают через AJAX.
- Комментарии добавляются и удаляются без перезагрузки. Удалить комментарий может его автор или автор поста.
- Подписки на авторов и персональная лента «Подписки».

**Пользователи**
- Регистрация с автоматическим входом, вход с возвратом на исходную страницу (`?next=`), выход через POST.
- Публичная страница автора `/users/<username>/`: аватар, био и статистика (посты, просмотры, лайки, комментарии, подписчики).
- Редактирование профиля: имя, почта, аватар и био. Если аватара нет, показывается первая буква имени.

**Интерфейс**
- Собственный дизайн поверх Bootstrap 5, светлая и тёмная тема (выбор сохраняется в `localStorage`).
- Адаптивная вёрстка, всплывающие уведомления, страницы 403 и 404.
- Админка на **django-unfold**: поиск, фильтры, редактирование прямо в списке.

## Скриншоты

<table>
  <tr>
    <td width="50%"><b>Главная: тёмная тема</b><br><img src="docs/screenshots/home-dark.jpg" alt="Тёмная тема"></td>
    <td width="50%"><b>Свежие публикации и «Популярное»</b><br><img src="docs/screenshots/home-fresh.jpg" alt="Свежие публикации"></td>
  </tr>
  <tr>
    <td><b>Лента: категории и сортировка</b><br><img src="docs/screenshots/news.jpg" alt="Лента новостей"></td>
    <td><b>Поиск</b><br><img src="docs/screenshots/search.jpg" alt="Поиск"></td>
  </tr>
</table>

### Мобильная версия

<img src="docs/screenshots/mobile.jpg" alt="Мобильная версия">

### Пост

<table>
  <tr>
    <td width="50%"><b>Шапка поста, лайки и «Поделиться»</b><br><img src="docs/screenshots/article.jpg" alt="Страница поста"></td>
    <td width="50%"><b>Фотогалерея и блок автора с подпиской</b><br><img src="docs/screenshots/gallery.jpg" alt="Галерея"></td>
  </tr>
  <tr>
    <td><b>Комментарии (AJAX) и похожие статьи</b><br><img src="docs/screenshots/comments.jpg" alt="Комментарии"></td>
    <td><b>Создание поста: превью обложки и галерея</b><br><img src="docs/screenshots/create-post.jpg" alt="Создание поста"></td>
  </tr>
</table>

### Новости по категориям

<table>
  <tr>
    <td width="50%"><b>Спорт</b><br><img src="docs/screenshots/category-sport.jpg" alt="Спорт"></td>
    <td width="50%"><b>Технологии</b><br><img src="docs/screenshots/category-tech.jpg" alt="Технологии"></td>
  </tr>
  <tr>
    <td><b>Наука</b><br><img src="docs/screenshots/category-science.jpg" alt="Наука"></td>
    <td><b>Здоровье</b><br><img src="docs/screenshots/category-health.jpg" alt="Здоровье"></td>
  </tr>
  <tr>
    <td><b>Мир</b><br><img src="docs/screenshots/category-world.jpg" alt="Мир"></td>
    <td><b>Музыка</b><br><img src="docs/screenshots/category-music.jpg" alt="Музыка"></td>
  </tr>
  <tr>
    <td><b>Политика</b><br><img src="docs/screenshots/category-politics.jpg" alt="Политика"></td>
    <td><b>Экономика</b><br><img src="docs/screenshots/category-economy.jpg" alt="Экономика"></td>
  </tr>
</table>

### Пользователи

<table>
  <tr>
    <td width="50%"><b>Профиль автора со статистикой</b><br><img src="docs/screenshots/profile.jpg" alt="Профиль"></td>
    <td width="50%"><b>Профиль в тёмной теме</b><br><img src="docs/screenshots/profile-dark.jpg" alt="Профиль, тёмная тема"></td>
  </tr>
  <tr>
    <td><b>Лента подписок</b><br><img src="docs/screenshots/feed.jpg" alt="Лента подписок"></td>
    <td><b>Настройки профиля</b><br><img src="docs/screenshots/edit-profile.jpg" alt="Настройки профиля"></td>
  </tr>
  <tr>
    <td><b>Вход</b><br><img src="docs/screenshots/login.jpg" alt="Вход"></td>
    <td><b>Регистрация</b><br><img src="docs/screenshots/registration.jpg" alt="Регистрация"></td>
  </tr>
  <tr>
    <td><b>О проекте</b><br><img src="docs/screenshots/about.jpg" alt="О проекте"></td>
    <td><b>Админ-панель (django-unfold)</b><br><img src="docs/screenshots/admin.jpg" alt="Админка"></td>
  </tr>
</table>

## Технологии

| Слой | Что используется |
|---|---|
| Backend | Python 3.14, Django 5.2: FBV и CBV, ModelForm, ORM (`select_related`, `annotate`, `aggregate`), сигналы, миграции данных |
| База данных | SQLite |
| Frontend | Django Templates, Bootstrap 5.3, Bootstrap Icons, Swiper.js, чистый JavaScript (`fetch`) |
| Админка | django-unfold |
| Конфигурация | environs, секреты хранятся в `.env` |
| Тесты | `django.test.TestCase`, 31 тест |

## Быстрый старт

```bash
# 1. Клонировать репозиторий
git clone https://github.com/abduvaitov-a/django-social-app-project.git
cd django-social-app-project

# 2. Виртуальное окружение и зависимости
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt

# 3. Настройки: скопировать пример и вписать свой SECRET_KEY
copy .env.example .env         # Windows
# cp .env.example .env         # Linux / macOS

# 4. База данных и администратор
cd project
python manage.py migrate
python manage.py createsuperuser

# 5. (необязательно) Демо-контент: 22 поста в 8 категориях, авторы, комментарии, лайки, подписки
python manage.py seed_demo

# 6. Запуск
python manage.py runserver
```

Сайт откроется на http://127.0.0.1:8000/, админка — на http://127.0.0.1:8000/admin/.

> `seed_demo` можно запускать повторно, данные не задублируются. Демо-авторы создаются без пароля, войти под ними нельзя.

## Как это устроено

Несколько решений, о которых стоит рассказать:

- **Нет проблемы N+1.** Списки статей строятся одной функцией `articles_with_counts()` ([main/views.py](project/main/views.py)). `select_related` подтягивает категорию и автора одним JOIN, а `annotate(Count(...))` считает лайки и комментарии в SQL, а не в цикле Python.
- **AJAX с запасным вариантом.** Лайк, подписка и комментарий — обычные `<form method="post">`. Скрипт [app.js](project/static/js/app.js) перехватывает отправку и шлёт её через `fetch` с заголовком `X-Requested-With`. Сервер в этом случае отвечает JSON, а без JS делает обычный redirect.
- **Права доступа.** `@login_required` и `@require_POST` стоят на действиях, а `AuthorRequiredMixin` (`LoginRequiredMixin` + `UserPassesTestMixin`) пускает к редактированию и удалению только автора. Проверка дублируется на сервере, скрытой кнопки в шаблоне недостаточно.
- **Защита от типичных ошибок.** Сортировка принимается только из белого списка, поэтому `?sort=что-угодно` не роняет сайт. `?next=` проверяется через `url_has_allowed_host_and_scheme` (защита от open redirect). Выход возможен только через POST.
- **Профиль создаётся автоматически.** Это делает сигнал `post_save` ([users/signals.py](project/users/signals.py)), а пользователи, зарегистрированные раньше, получили профиль через миграцию данных.
- **Схема лайков упрощена.** Вместо отдельных моделей `Like` и `Dislike` теперь поля `ManyToMany` прямо в `Article`. Существующие голоса перенесены миграцией ([0008_redesign.py](project/main/migrations/0008_redesign.py)).
- **Секреты вынесены в `.env`.** `SECRET_KEY`, `DEBUG` и `ALLOWED_HOSTS` читаются из `.env` через `environs`.

## Модель данных

```mermaid
erDiagram
    USER ||--|| PROFILE : "профиль"
    USER ||--o{ ARTICLE : "пишет"
    CATEGORY ||--o{ ARTICLE : "содержит"
    ARTICLE ||--o{ ARTICLE_IMAGE : "галерея"
    ARTICLE ||--o{ ARTICLE_COMMENT : "комментарии"
    USER ||--o{ ARTICLE_COMMENT : "оставляет"
    ARTICLE }o--o{ USER : "liked_by / disliked_by"
    ARTICLE ||--o{ ARTICLE_VIEWS : "уникальные просмотры"
    USER ||--o{ FOLLOW : "подписчик"
    USER ||--o{ FOLLOW : "автор"

    ARTICLE {
        string name
        text short_description
        text full_description
        image preview
        int views_quantity
        datetime created_at
    }
    CATEGORY {
        string name
        string color
    }
    PROFILE {
        image avatar
        text bio
    }
```

## Маршруты

| URL | Описание |
|---|---|
| `/` | Главная |
| `/news/` | Лента (`?category=`, `?sort=new\|old\|popular\|liked\|name`, `?page=`) |
| `/news/<id>/` | Страница поста |
| `/news/create/` · `/news/<id>/update/` · `/news/<id>/delete/` | Создание, редактирование, удаление |
| `/news/<id>/vote/<like\|dislike>/` | Лайк или дизлайк (POST, AJAX) |
| `/news/<id>/comment/` · `/comments/<id>/delete/` | Добавить или удалить комментарий (POST, AJAX) |
| `/feed/` | Лента подписок |
| `/search/?q=` | Поиск |
| `/about/` | О проекте |
| `/users/registration/` · `/users/login/` · `/users/logout/` | Регистрация, вход, выход |
| `/users/me/` · `/users/me/edit/` | Мой профиль, настройки |
| `/users/<username>/` · `/users/<username>/follow/` | Страница автора, подписка (POST, AJAX) |
| `/admin/` | Админ-панель |

## Тесты

```bash
cd project
python manage.py test
```

31 тест проверяет открытие страниц, 404, фильтры и сортировку, поиск, уникальные просмотры, права на создание, редактирование и удаление, лайки (переключение, взаимоисключение, запрет голосовать за свой пост), комментарии, регистрацию и вход (включая `?next=` и внешние ссылки), профиль, подписки и ленту подписок.

## Структура проекта

```
django-social-app-project/
├── .env.example              # пример настроек
├── requirements.txt
├── docs/screenshots/              # скриншоты для README
└── project/
    ├── manage.py
    ├── project/              # settings.py, корневой urls.py
    ├── main/                 # посты, категории, комментарии, лайки, поиск, лента
    │   ├── models.py
    │   ├── views.py
    │   ├── forms.py
    │   ├── context_processors.py        # категории в меню на каждой странице
    │   ├── management/commands/seed_demo.py
    │   ├── templates/main/
    │   └── tests.py
    ├── users/                # регистрация, вход, профиль, подписки
    │   ├── models.py         # Profile, Follow
    │   ├── signals.py        # автосоздание профиля
    │   ├── templates/users/
    │   └── tests.py
    ├── templates/            # base.html, 403/404, общие компоненты
    ├── static/               # css/style.css, js/app.js
    └── media/demo/           # фото для демо-контента
```

## Благодарности

Фотографии в демо-контенте взяты с [Unsplash](https://unsplash.com) и используются по [лицензии Unsplash](https://unsplash.com/license).

## Автор

[@abduvaitov-a](https://github.com/abduvaitov-a)
