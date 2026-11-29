from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Follow, Profile


@admin.register(Profile)
class ProfileAdmin(ModelAdmin):
    list_display = ['id', 'user', 'bio']
    search_fields = ['user__username', 'bio']


@admin.register(Follow)
class FollowAdmin(ModelAdmin):
    list_display = ['id', 'follower', 'author', 'created_at']
    list_filter = ['author']
