from django.urls import path

from . import views

urlpatterns = [
    path('login/', views.login_page, name='login-page'),
    path('registration/', views.registration_page, name='registration-page'),
    path('logout/', views.user_logout, name='user-logout'),
    path('me/', views.profile_page, name='profile-page'),
    path('me/edit/', views.edit_profile, name='edit-profile'),
    path('<str:username>/', views.author_page, name='author-page'),
    path('<str:username>/follow/', views.toggle_follow, name='toggle-follow'),
]
