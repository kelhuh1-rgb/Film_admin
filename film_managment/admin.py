from django.contrib import admin
from .models import Genre, Film

@admin.register(Genre)
class GenryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description")
    search_fields = ("name",)


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "release_year", "genre")
    list_filter = ("genre", "release_year")
    search_fields = ("title",)