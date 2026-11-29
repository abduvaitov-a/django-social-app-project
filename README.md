<div align="center">

# DjangoSocialApp

**Новостная социальная платформа на Django:** публикации с фотогалереями, комментарии, лайки и дизлайки, подсчёт уникальных просмотров и личный кабинет автора со статистикой.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Unfold](https://img.shields.io/badge/Admin-django--unfold-6D28D9)

<img src="docs/screenshots/home.png" alt="Главная страница" width="900">

</div>

---

## Содержание

- [Возможности](#возможности)
- [Скриншоты](#скриншоты)
- [Технологии](#технологии)
- [Модель данных](#модель-данных)
- [Быстрый старт](#быстрый-старт)
- [Маршруты](#маршруты)
- [Структура проекта](#структура-проекта)

## Возможности

### Публикации
- **CRUD постов:** создание, редактирование и удаление (`UpdateView` / `DeleteView`).
- **Обложка и галерея:** у поста есть превью и сколько угодно дополнительных фото; на странице поста они собраны в слайдер Swiper с миниатюрами.
- **Категории:** у каждого поста одна категория, по ней можно фильтровать ленту.

### Лента и поиск
- **Главная страница:** блоки «Недавно добавленные» и «Самые просматриваемые», плюс слайдер, который наполняется из админки.
- **Лента новостей:** фильтр по категории, сортировка (по названию, просмотрам, дате) и пагинация по 15 постов.
- **Полнотекстовый поиск** по названию, краткому и полному описанию (`Q`-объекты, `icontains`).

### Взаимодействие
- **Комментарии** к постам.
- **Лайки и дизлайки:** повторное нажатие снимает голос, а лайк и дизлайк от одного пользователя взаимоисключающие.
- **Уникальные просмотры:** каждый авторизованный пользователь засчитывается один раз (модель `ArticleViews`).

### Пользователи
- Регистрация, вход и выход.
- **Профиль автора:** его посты и сводная статистика — просмотры, комментарии, лайки, дизлайки.
- Страница профиля закрыта для гостей (`@login_required`).

### Админ-панель
- Современный интерфейс на **django-unfold** для управления постами, категориями, комментариями, фото слайдера и пользователями.

## Скриншоты

### Главная и лента

<table>
  <tr>
    <td width="50%"><b>Главная: слайдер и свежие публикации</b><br><img src="docs/screenshots/home-latest.png" alt="Главная страница"></td>
    <td width="50%"><b>Лента: фильтры, сортировка, пагинация</b><br><img src="docs/screenshots/news.png" alt="Лента новостей"></td>
  </tr>
</table>

### Новости по категориям

<table>
  <tr>
    <td width="50%"><b>Спорт</b><br><img src="docs/screenshots/category-sport.png" alt="Категория Спорт"></td>
    <td width="50%"><b>Технологии</b><br><img src="docs/screenshots/category-tech.png" alt="Категория Технологии"></td>
  </tr>
  <tr>
    <td><b>Мир</b><br><img src="docs/screenshots/category-world.png" alt="Категория Мир"></td>
    <td><b>Музыка</b><br><img src="docs/screenshots/category-music.png" alt="Категория Музыка"></td>
  </tr>
  <tr>
    <td><b>Политика</b><br><img src="docs/screenshots/category-politics.png" alt="Категория Политика"></td>
    <td></td>
  </tr>
</table>

### Пост

<table>
  <tr>
    <td width="50%"><b>Галерея, статистика, лайки и дизлайки</b><br><img src="docs/screenshots/article.png" alt="Страница поста"></td>
    <td width="50%"><b>Полное описание и комментарии</b><br><img src="docs/screenshots/comments.png" alt="Комментарии"></td>
  </tr>
</table>

### Пользователь и админка

<table>
  <tr>
    <td width="50%"><b>Профиль автора со статистикой</b><br><img src="docs/screenshots/profile.png" alt="Профиль"></td>
    <td width="50%"><b>Создание поста</b><br><img src="docs/screenshots/create-post.png" alt="Создание поста"></td>
  </tr>
  <tr>
    <td><b>Вход</b><br><img src="docs/screenshots/login.png" alt="Вход"></td>
    <td><b>Регистрация</b><br><img src="docs/screenshots/registration.png" alt="Регистрация"></td>
  </tr>
  <tr>
    <td colspan="2"><b>Админ-панель на django-unfold: редактирование категории и автора прямо в списке</b><br><img src="docs/screenshots/admin.png" alt="Админ-панель"></td>
  </tr>
</table>

## Технологии

| Слой | Что используется |
|---|---|
| Backend | Python 3.14, Django 5.2 (FBV и CBV, ModelForm, ORM, Paginator) |
| База данных | SQLite |
| Медиа | Pillow (`ImageField`), отдельная папка для фото каждого поста |
| Frontend | Django Templates, Bootstrap 5.3, Swiper.js |
| Админка | django-unfold |
| Локализация | `ru`, часовой пояс `Asia/Tashkent` |

## Модель данных

```mermaid
erDiagram
    USER ||--o{ ARTICLE : "пишет"
    CATEGORY ||--o{ ARTICLE : "содержит"
    ARTICLE ||--o{ ARTICLE_IMAGE : "галерея"
    ARTICLE ||--o{ ARTICLE_COMMENT : "комментарии"
    USER ||--o{ ARTICLE_COMMENT : "оставляет"
    ARTICLE ||--|| LIKE : "лайки"
    ARTICLE ||--|| DISLIKE : "дизлайки"
    LIKE }o--o{ USER : "M2M"
    DISLIKE }o--o{ USER : "M2M"
    ARTICLE ||--o{ ARTICLE_VIEWS : "просмотры"
    USER ||--o{ ARTICLE_VIEWS : "смотрит"

    ARTICLE {
        string name
        text short_description
        text full_description
        image preview
        int views_quantity
        datetime created_at
        datetime updated_at
    }
```

## Быстрый старт

```bash
# 1. Клонировать репозиторий
git clone https://github.com/abduvaitov-a/django-social-app-project.git
cd django-social-app-project

# 2. Создать и активировать виртуальное окружение
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Применить миграции и создать администратора
cd project
python manage.py migrate
python manage.py createsuperuser

# 5. (необязательно) Наполнить сайт демо-контентом:
#    16 постов в 5 категориях, фото, комментарии, лайки, слайдер
python manage.py seed_demo

# 6. Запустить сервер
python manage.py runserver
```

- Сайт: http://127.0.0.1:8000/
- Админ-панель: http://127.0.0.1:8000/admin/

> Команда `seed_demo` идемпотентна: при повторном запуске она ничего не дублирует. Демо-пользователи создаются без пароля, войти под ними нельзя.

## Маршруты

| URL | Описание |
|---|---|
| `/` | Главная: слайдер, новые и популярные посты |
| `/news/` | Лента (`?category_id=`, `?order=`, `?page=`) |
| `/news/<id>/` | Страница поста и комментарии |
| `/news/create/` | Создание поста |
| `/news/<id>/update/` | Редактирование поста |
| `/news/<id>/delete/` | Удаление поста |
| `/news/<id>/vote/<add_like\|add_dislike>/` | Лайк или дизлайк |
| `/search/?q=` | Поиск по постам |
| `/users/registration/` | Регистрация |
| `/users/login/` · `/users/logout/` | Вход и выход |
| `/users/me/` | Профиль и статистика |
| `/admin/` | Админ-панель |

## Структура проекта

```
django-social-app-project/
├── requirements.txt
├── docs/screenshots/          # скриншоты для README
└── project/
    ├── manage.py
    ├── project/               # настройки, корневой urls.py
    ├── main/                  # посты, категории, комментарии, лайки, поиск
    │   ├── models.py
    │   ├── views.py
    │   ├── forms.py
    │   ├── management/commands/seed_demo.py   # демо-контент
    │   └── templates/main/
    ├── users/                 # регистрация, вход, профиль
    │   └── templates/users/
    ├── templates/             # base.html и общие компоненты (navbar, card, pagination)
    └── media/                 # загруженные изображения (media/demo — фото для демо)
```

## Благодарности

Фотографии в демо-контенте взяты с [Unsplash](https://unsplash.com) и используются по [лицензии Unsplash](https://unsplash.com/license).

## Автор

[@abduvaitov-a](https://github.com/abduvaitov-a)
