from django.urls import path
from . import views

urlpatterns = [
    # Основные страницы
    path("", views.home, name="home"),
    path("film/<int:film_id>/", views.film_detail, name="film_detail"),
    path("reviews/", views.all_reviews, name="all_reviews"),
    # API эндпоинты
    path("api/like/", views.like_film, name="like_film"),
    path("api/random-films/", views.random_films_api, name="random_films_api"),
    path("api/stats/", views.platform_stats_api, name="platform_stats_api"),
    path(
        "api/recommendation/",
        views.film_recommendation_api,
        name="film_recommendation_api",
    ),
    path("api/top-films/", views.top_films_api, name="top_films_api"),
    # Операции с отзывами
    path("review/<int:review_id>/edit/", views.edit_review, name="edit_review"),
    path("review/<int:review_id>/delete/", views.delete_review, name="delete_review"),
    path("review/<int:review_id>/helpful/", views.mark_helpful, name="mark_helpful"),
    path("review/<int:review_id>/reply/", views.add_reply, name="add_reply"),
    # Прочие
    path("test-email/", views.test_email, name="test_email"),
    path("register/", views.register, name="register"),
    path("external-api/", views.external_api_example, name="external_api"),
]
