from django.urls import path

from . import views

urlpatterns = [
    path('', views.home_page, name='home-page'),
    path('news/', views.news_page, name='news-page'),
    path('news/create/', views.create_post, name='create-post'),
    path('news/<int:article_id>/', views.article_detail_page, name='news-detail'),
    path('news/<int:pk>/update/', views.ArticleUpdateView.as_view(), name='update-article'),
    path('news/<int:pk>/delete/', views.ArticleDeleteView.as_view(), name='delete-article'),
    path('news/<int:article_id>/vote/<str:action>/', views.vote, name='add-vote'),
    path('news/<int:article_id>/comment/', views.add_comment, name='add-comment'),
    path('comments/<int:comment_id>/delete/', views.delete_comment, name='delete-comment'),
    path('feed/', views.feed_page, name='feed-page'),
    path('search/', views.search, name='search'),
    path('about/', views.about_page, name='about-page'),
]
