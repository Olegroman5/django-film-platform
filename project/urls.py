from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from game.views import (
    test_email,
    like_film,
    register,
    add_reply,
    edit_review,
    delete_review,
    mark_helpful,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("game.urls")),  # Все пути из game приложения
    # Аутентификация
    path(
        "login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"
    ),
    path("logout/", auth_views.LogoutView.as_view(next_page="/"), name="logout"),
    # Регистрация уже в game.urls
    # path("register/", register, name="register"),  # УДАЛИТЕ эту строку, она уже в game.urls
    # Добавьте URL для ответов (уже в game.urls)
    # path("review/<int:review_id>/reply/", add_reply, name="add_reply"),  # УДАЛИТЕ
    # Другие URL (уже в game.urls)
    # path("send_test_email/", test_email),  # УДАЛИТЕ
    # path("like/", like_film, name="like_film"),  # УДАЛИТЕ
]
