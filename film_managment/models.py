from django.db import models

class Genre(models.Model):
    name = models.CharField(max_length=255, unique=True, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'genres'
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__ (self):
        return self.name


class Film(models.Model):
    title = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(verbose_name ="Описание")
    release_year = models.PositiveIntegerField(verbose_name="Год выпуска")
    genre = models.ForeignKey(Genre, on_delete=models.PROTECT, related_name="movies", verbose_name = "Жанр")
    poster = models.URLField()
    trailer = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "movies"
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"
        ordering = ["-release_year", "title"]

    def __str__ (self):
        return self.title
