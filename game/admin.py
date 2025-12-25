from django.contrib import admin
from .models import Film, FilmLike, Review, ReviewReply, Genre, Collection


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ("title", "year", "created_by", "created_at")
    list_filter = ("year", "created_at", "genres")
    search_fields = ("title", "description")
    filter_horizontal = ("genres",)


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title", "description")
    filter_horizontal = ("films",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("film", "author", "rating", "created_at", "useful_count")
    list_filter = ("rating", "created_at")
    search_fields = ("text", "film__title", "author__username")


@admin.register(FilmLike)
class FilmLikeAdmin(admin.ModelAdmin):
    list_display = ("film", "user", "value")
    list_filter = ("value",)
    search_fields = ("film__title", "user__username")


@admin.register(ReviewReply)
class ReviewReplyAdmin(admin.ModelAdmin):
    list_display = ("review", "user", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "review__text", "user__username")
