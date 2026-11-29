<div align="center">

# DjangoSocialApp

**Новостная социальная платформа на Django:** публикации с фотогалереями, комментарии, лайки и дизлайки, подсчёт уникальных просмотров и личный кабинет автора со статистикой.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Unfold](https://img.shields.io/badge/Admin-django--unfold-6D28D9)

<img src="docs/screenshots/news.png" alt="Лента новостей" width="900">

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

<table>
  <tr>
    <td width="50%"><b>Главная страница</b><br><img src="docs/screenshots/home.png" alt="Главная страница"></td>
    <td width="50%"><b>Страница поста: галерея, статистика, комментарии</b><br><img src="docs/screenshots/article.png" alt="Страница поста"></td>
  </tr>
  <tr>
    <td><b>Лента: фильтр по категориям и сортировка</b><br><img src="docs/screenshots/news.png" alt="Лента новостей"></td>
    <td><b>Профиль автора со статистикой</b><br><img src="docs/screenshots/profile.png" alt="Профиль"></td>
  </tr>
  <tr>
    <td><b>Создание поста</b><br><img src="docs/screenshots/create-post.png" alt="Создание поста"></td>
    <td><b>Админ-панель (django-unfold)</b><br><img src="docs/screenshots/admin.png" alt="Админ-панель"></td>
  </tr>
  <tr>
    <td><b>Вход</b><br><img src="docs/screenshots/login.png" alt="Вход"></td>
    <td><b>Регистрация</b><br><img src="docs/screenshots/registration.png" alt="Регистрация"></td>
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

# 5. Запустить сервер
python manage.py runserver
```

- Сайт: http://127.0.0.1:8000/
- Админ-панель: http://127.0.0.1:8000/admin/

> Чтобы лента не была пустой, добавьте через админку пару категорий и фото для слайдера главной страницы.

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
| `/search/?q=` | Поиск |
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
    │   └── templates/main/
    ├── users/                 # регистрация, вход, профиль
    │   └── templates/users/
    ├── templates/             # base.html и общие компоненты (navbar, card, pagination)
    └── media/                 # загруженные изображения
```

## Автор

[@abduvaitov-a](https://github.com/abduvaitov-a)
