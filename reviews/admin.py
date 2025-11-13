from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('album_title', 'artist', 'stars', 'author', 'year', 'created_at', 'photo')
    list_filter = ('stars', 'genre', 'year', 'author')
    search_fields = ('album_title', 'artist', 'author', 'text')
