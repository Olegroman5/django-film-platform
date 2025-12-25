function dislikeFilm(btn) {
    btn.closest('.film-card').remove();
}

function likeFilm(filmId) {
    fetch(`/like/?film_id=${filmId}`);
}

// Основной JavaScript файл

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function () {
    // Анимация появления элементов при скролле
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px',
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);

    // Наблюдаем за всеми элементами с анимацией
    document
        .querySelectorAll('.fade-in, .review-card, .film-card')
        .forEach((el) => {
            el.style.opacity = '0';
            el.style.transform = 'translateY(20px)';
            el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            observer.observe(el);
        });

    // Обработка лайков фильмов
    document.querySelectorAll('.btn-like').forEach((btn) => {
        btn.addEventListener('click', function (e) {
            e.preventDefault();
            const filmId = this.dataset.filmId;

            fetch('/like/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: `film_id=${filmId}&value=1`,
            })
                .then((response) => response.json())
                .then((data) => {
                    this.innerHTML = `<i class="fas fa-heart"></i> ${data.likes}`;
                    this.style.background = 'var(--gradient-accent)';
                });
        });
    });

    // Плавная прокрутка
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId !== '#') {
                const targetElement = document.querySelector(targetId);
                if (targetElement) {
                    targetElement.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start',
                    });
                }
            }
        });
    });
});

// Вспомогательная функция для получения CSRF токена
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === name + '=') {
                cookieValue = decodeURIComponent(
                    cookie.substring(name.length + 1)
                );
                break;
            }
        }
    }
    return cookieValue;
}

// Обработка фильтрации отзывов
function filterReviews(filter) {
    const reviews = document.querySelectorAll('.review-card');
    const noReviews = document.querySelector('.no-reviews');

    if (noReviews) {
        noReviews.style.display = 'none';
    }

    reviews.forEach((review) => {
        switch (filter) {
            case 'my':
                const username = review.dataset.username;
                const currentUser =
                    document.querySelector('.user-greeting')?.textContent;
                if (currentUser && username && currentUser.includes(username)) {
                    review.style.display = 'block';
                } else {
                    review.style.display = 'none';
                }
                break;
            case 'recent':
                // Здесь можно добавить логику для свежих отзывов
                review.style.display = 'block';
                break;
            case 'popular':
                // Здесь можно добавить логику для популярных отзывов
                review.style.display = 'block';
                break;
            case 'all':
            default:
                review.style.display = 'block';
                break;
        }
    });

    // Показываем сообщение, если нет отзывов после фильтрации
    const visibleReviews = Array.from(reviews).filter(
        (r) => r.style.display !== 'none'
    );
    if (visibleReviews.length === 0 && noReviews) {
        noReviews.style.display = 'block';
    }
}
