from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from .models import Film, FilmLike, Review, ReviewReply, Genre
from django.core.mail import send_mail
from django.conf import settings
import random
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
import json
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
import requests
from django.db.models import Count, Avg, Q
from django.contrib.auth.models import User


# Кастомный JsonResponse с поддержкой русских символов
class JsonResponseRussian(JsonResponse):
    """JsonResponse с поддержкой русских символов"""

    def __init__(self, data, **kwargs):
        kwargs.setdefault("json_dumps_params", {"ensure_ascii": False})
        super().__init__(data, **kwargs)


@login_required
def add_reply(request, review_id):
    if request.method == "POST":
        review = get_object_or_404(Review, id=review_id)
        text = request.POST.get("reply_text", "").strip()

        if text:
            reply = ReviewReply.objects.create(
                review=review, user=request.user, text=text
            )

            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponseRussian(
                    {
                        "success": True,
                        "reply": {
                            "id": reply.id,
                            "author": reply.user.username,
                            "text": reply.text,
                            "created_at": reply.created_at.strftime("%d %b %Y"),
                        },
                    }
                )

        return redirect("film_detail", film_id=review.film.id)

    return redirect("home")


def external_api_example(request):
    return JsonResponseRussian(
        {
            "status": "ok",
            "message": "External API example works",
            "films": [
                {"title": "Inception", "year": 2010},
                {"title": "Interstellar", "year": 2014},
            ],
        }
    )


def home(request):
    films = Film.objects.order_by("-created_at")
    reviews = Review.objects.select_related("film", "author").order_by("-created_at")[
        :3
    ]

    return render(
        request,
        "index.html",
        {
            "films": films,
            "reviews": reviews,
        },
    )


def film_detail(request, film_id):
    """Страница детальной информации о фильме"""
    try:
        film = get_object_or_404(Film, id=film_id)

        # Получаем все отзывы для этого фильма
        reviews = Review.objects.filter(film=film).select_related("author")

        # Получаем жанры фильма
        genres = film.genres.all()

        # Получаем статистику лайков/дизлайков
        likes = FilmLike.objects.filter(film=film, value=1).count()
        dislikes = FilmLike.objects.filter(film=film, value=-1).count()

        # Получаем похожие фильмы (по жанрам)
        similar_films = (
            Film.objects.filter(genres__in=genres).exclude(id=film.id).distinct()[:5]
        )

        context = {
            "film": film,
            "reviews": reviews,
            "genres": genres,
            "likes": likes,
            "dislikes": dislikes,
            "similar_films": similar_films,
        }

        return render(request, "film_detail.html", context)

    except Exception as e:
        return render(
            request, "film_detail.html", {"error": f"Ошибка загрузки фильма: {str(e)}"}
        )


def all_reviews(request):
    reviews = Review.objects.select_related("film", "author")
    return render(request, "all_reviews.html", {"reviews": reviews})


@login_required
def like_film(request):
    film_id = request.POST.get("film_id")
    value = int(request.POST.get("value"))

    film = get_object_or_404(Film, id=film_id)

    FilmLike.objects.update_or_create(
        user=request.user,
        film=film,
        defaults={"value": value},
    )

    return JsonResponseRussian(
        {"likes": film.likes_count(), "dislikes": film.dislikes_count()}
    )


def random_films_api(request):
    """API для получения случайных фильмов"""
    try:
        # Получаем все фильмы
        films = Film.objects.all()

        if not films.exists():
            return JsonResponse(
                {"status": "success", "films": [], "message": "Нет фильмов в базе"},
                json_dumps_params={"ensure_ascii": False},
            )

        # Преобразуем QuerySet в список и выбираем до 4 случайных
        film_list = list(films)
        random_films = random.sample(film_list, min(4, len(film_list)))

        data = []
        for film in random_films:
            # Получаем жанры
            genres = list(film.genres.values_list("name", flat=True))

            # Формируем описание
            description = film.description
            if description and len(description) > 100:
                description = description[:100] + "..."

            # Считаем отзывы
            reviews_count = Review.objects.filter(film=film).count()

            data.append(
                {
                    "id": film.id,
                    "title": film.title,
                    "year": film.year,
                    "description": description or "Описание отсутствует",
                    "genres": genres if genres else ["Не указаны"],
                    "reviews_count": reviews_count,
                }
            )

        return JsonResponse(
            {"status": "success", "films": data},
            json_dumps_params={"ensure_ascii": False},
        )

    except Exception as e:
        print(f"Error in random_films_api: {str(e)}")  # Для отладки
        return JsonResponse(
            {"status": "error", "message": "Ошибка при получении фильмов", "films": []},
            json_dumps_params={"ensure_ascii": False},
        )


def test_email(request):
    send_mail(
        subject="Тестовое письмо",
        message="Привет! Это тестовое письмо из Django.",
        from_email="Olegabg005@yandex.ru",
        recipient_list=["Olegabg005@yandex.ru"],
        fail_silently=False,
    )
    return HttpResponse("Письмо отправлено!")


@csrf_exempt
@require_POST
@login_required
def edit_review(request, review_id):
    try:
        review = Review.objects.get(id=review_id, author=request.user)
        data = json.loads(request.body)
        review.text = data.get("text", review.text)
        review.save()
        return JsonResponseRussian({"success": True, "text": review.text})
    except Review.DoesNotExist:
        return JsonResponseRussian({"success": False, "error": "Отзыв не найден"})


@csrf_exempt
@require_POST
@login_required
def delete_review(request, review_id):
    try:
        review = Review.objects.get(id=review_id, author=request.user)
        review.delete()
        return JsonResponseRussian({"success": True})
    except Review.DoesNotExist:
        return JsonResponseRussian({"success": False, "error": "Отзыв не найден"})


@csrf_exempt
@require_POST
def mark_helpful(request, review_id):
    try:
        review = Review.objects.get(id=review_id)
        # Здесь можно добавить логику для подсчета "Полезно"
        return JsonResponseRussian({"success": True})
    except Review.DoesNotExist:
        return JsonResponseRussian({"success": False, "error": "Отзыв не найден"})


# ========== НОВЫЕ API ФУНКЦИИ С РУССКИМ JSON ==========


def platform_stats_api(request):
    """API статистики платформы"""
    try:
        stats = {
            "total_films": Film.objects.count(),
            "total_reviews": Review.objects.count(),
            "total_users": User.objects.count(),
            "average_rating": Review.objects.aggregate(Avg("rating"))["rating__avg"]
            or 0,
            "total_likes": FilmLike.objects.filter(value=1).count(),
            "total_dislikes": FilmLike.objects.filter(value=-1).count(),
        }

        # Безопасно получаем самый популярный жанр
        if Genre.objects.exists():
            most_popular = (
                Genre.objects.annotate(film_count=Count("films"))
                .order_by("-film_count")
                .first()
            )
            stats["most_popular_genre"] = (
                most_popular.name if most_popular else "Нет данных"
            )
        else:
            stats["most_popular_genre"] = "Нет данных"

        # Безопасно получаем топ фильм
        top_film = (
            Film.objects.annotate(avg_rating=Avg("reviews__rating"))
            .filter(avg_rating__isnull=False)
            .order_by("-avg_rating")
            .first()
        )

        if top_film:
            stats["top_rated_film"] = {
                "title": top_film.title,
                "rating": float(top_film.avg_rating),
                "id": top_film.id,
            }
        else:
            stats["top_rated_film"] = {"title": "Нет данных", "rating": 0, "id": 0}

        return JsonResponseRussian(
            {"status": "success", "stats": stats, "message": "Статистика платформы"}
        )

    except Exception as e:
        return JsonResponseRussian(
            {
                "status": "error",
                "message": f"Ошибка при получении статистики: {str(e)}",
                "stats": {
                    "total_films": 0,
                    "total_reviews": 0,
                    "total_users": 0,
                    "average_rating": 0,
                    "most_popular_genre": "Ошибка",
                    "total_likes": 0,
                    "total_dislikes": 0,
                    "top_rated_film": {"title": "Ошибка", "rating": 0, "id": 0},
                },
            },
            status=500,
        )


def film_recommendation_api(request):
    """API случайной рекомендации фильма"""
    try:
        films = list(Film.objects.all())

        if not films:
            return JsonResponseRussian(
                {"status": "error", "message": "Нет фильмов в базе"}, status=404
            )

        # Случайный фильм
        random_film = random.choice(films)

        # Получаем жанры фильма
        genres = list(random_film.genres.all())
        random_genre = random.choice(genres).name if genres else "Разное"

        # Находим похожие фильмы по жанру
        similar_films = (
            Film.objects.filter(genres__in=genres)
            .exclude(id=random_film.id)
            .distinct()[:3]
        )

        recommendation = {
            "recommended_film": {
                "id": random_film.id,
                "title": random_film.title,
                "year": random_film.year,
                "description": (
                    random_film.description[:200] + "..."
                    if len(random_film.description) > 200
                    else random_film.description
                ),
                "genres": [genre.name for genre in genres],
            },
            "reason": f'Рекомендуем потому что вам нравится жанр "{random_genre}"',
            "similar_films": [
                {"id": film.id, "title": film.title, "year": film.year}
                for film in similar_films
            ],
            "watch_link": f"/film/{random_film.id}/",
        }

        return JsonResponseRussian(
            {
                "status": "success",
                "recommendation": recommendation,
                "message": "Случайная рекомендация",
            }
        )

    except Exception as e:
        return JsonResponseRussian(
            {
                "status": "error",
                "message": f"Ошибка при получении рекомендации: {str(e)}",
            },
            status=500,
        )


def top_films_api(request):
    """API топ фильмов по рейтингу"""
    try:
        top_films = (
            Film.objects.annotate(
                avg_rating=Avg("reviews__rating"), reviews_count=Count("reviews")
            )
            .filter(avg_rating__isnull=False)
            .order_by("-avg_rating")[:10]
        )

        data = [
            {
                "id": film.id,
                "title": film.title,
                "year": film.year,
                "rating": float(film.avg_rating),
                "reviews_count": film.reviews_count,
            }
            for film in top_films
        ]

        return JsonResponseRussian({"status": "success", "top_films": data})

    except Exception as e:
        return JsonResponseRussian(
            {
                "status": "error",
                "message": f"Ошибка при получении топ фильмов: {str(e)}",
                "top_films": [],
            },
            status=500,
        )


# ========== СТАРАЯ ФУНКЦИЯ REGISTER ==========


def register(request):
    from django.contrib.auth.forms import UserCreationForm
    from django.contrib.auth import login
    from django.shortcuts import render, redirect

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
    else:
        form = UserCreationForm()

    return render(request, "register.html", {"form": form})
