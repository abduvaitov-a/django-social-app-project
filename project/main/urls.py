from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home-page'),  # http://127.0.0.1:8000/
    path('news/', views.news_page, name='news-page'),  # http://127.0.0.1:8000/news/
    path('news/create/', views.create_post, name='create-post'),
    path('news/<int:article_id>/', views.article_detail_page, name='news-detail'),  # http://127.0.0.1:8000/news/asdf
    path('news/<int:pk>/update/', views.ArticleUpdateView.as_view(), name='update-article'),
    path('news/<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='delete-article'),
    path('about/', views.about_page, name='about-page'),  # http://127.0.0.1:8000/about/
    path('news/<int:article_id>/vote/<str:action>/', views.add_like_or_dislike, name='add-vote'),
    path('search/', views.search, name='search'),
]
