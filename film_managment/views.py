from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Genre, Film


# ====================== АВТОРИЗАЦИЯ ======================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Неверный логин или пароль'})

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# ====================== DASHBOARD ======================

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


# ====================== API: ЖАНРЫ ======================

@csrf_exempt
@login_required
def genre_list(request):
    if request.method == 'GET':
        genres = list(Genre.objects.all().values('id', 'name', 'description'))
        return JsonResponse({'genres': genres})

    elif request.method == 'POST':
        try:
            data = json.loads(request.body)

            if not data.get('name'):
                return JsonResponse({'error': 'Название обязательно'}, status=400)

            genre = Genre.objects.create(
                name=data['name'],
                description=data.get('description', '')
            )
            return JsonResponse({
                'id': genre.id,
                'name': genre.name,
                'description': genre.description
            }, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@login_required
def genre_detail(request, pk):
    try:
        genre = Genre.objects.get(pk=pk)
    except Genre.DoesNotExist:
        return JsonResponse({'error': 'Жанр не найден'}, status=404)

    if request.method == 'GET':
        return JsonResponse({
            'id': genre.id,
            'name': genre.name,
            'description': genre.description
        })

    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
            genre.name = data.get('name', genre.name)
            genre.description = data.get('description', genre.description)
            genre.save()
            return JsonResponse({'message': 'Жанр обновлён'})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный JSON'}, status=400)

    elif request.method == 'DELETE':
        if genre.movies.exists():  # Убедитесь, что у Film related_name='movies'
            return JsonResponse({'error': 'Нельзя удалить жанр, к которому привязаны фильмы'}, status=400)
        genre.delete()
        return JsonResponse({'message': 'Жанр удалён'})


# ====================== API: ФИЛЬМЫ ======================

@csrf_exempt
@login_required
def movie_list(request):
    if request.method == 'GET':
        films = Film.objects.select_related('genre').all()

        search = request.GET.get('search', '')
        genre_id = request.GET.get('genre')
        year_from = request.GET.get('year_from')
        year_to = request.GET.get('year_to')

        if search:
            films = films.filter(title__icontains=search)
        if genre_id:
            films = films.filter(genre_id=genre_id)
        if year_from:
            films = films.filter(release_year__gte=year_from)
        if year_to:
            films = films.filter(release_year__lte=year_to)

        data = [{
            'id': f.id,
            'title': f.title,
            'description': f.description,
            'release_year': f.release_year,
            'genre': {'id': f.genre.id, 'name': f.genre.name} if f.genre else None,
            'poster': f.poster if hasattr(f, 'poster') else '',
            'trailer': f.trailer if hasattr(f, 'trailer') else '',
        } for f in films]

        return JsonResponse({'movies': data})

    elif request.method == 'POST':  # Перенесли создание сюда!
        try:
            data = json.loads(request.body)

            # Валидация обязательных полей
            if not data.get('title') or not data.get('genre_id') or not data.get('release_year'):
                return JsonResponse({'error': 'Поля title, genre_id и release_year обязательны'}, status=400)

            film = Film.objects.create(
                title=data['title'],
                description=data.get('description', ''),
                release_year=data['release_year'],
                genre_id=data['genre_id'],
                poster=data.get('poster', ''),
                trailer=data.get('trailer', ''),
            )
            return JsonResponse({'id': film.id, 'title': film.title}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@login_required
def movie_detail(request, pk):
    try:
        film = Film.objects.get(pk=pk)
    except Film.DoesNotExist:
        return JsonResponse({'error': 'Фильм не найден'}, status=404)

    if request.method == 'GET':
        return JsonResponse({
            'id': film.id,
            'title': film.title,
            'description': film.description,
            'release_year': film.release_year,
            'genre_id': film.genre_id,
            'poster': film.poster,
            'trailer': film.trailer,
        })

    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
            film.title = data.get('title', film.title)
            film.description = data.get('description', film.description)
            film.release_year = data.get('release_year', film.release_year)
            film.genre_id = data.get('genre_id', film.genre_id)
            film.poster = data.get('poster', film.poster)
            film.trailer = data.get('trailer', film.trailer)
            film.save()
            return JsonResponse({'message': 'Фильм обновлён'})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Неверный JSON'}, status=400)

    elif request.method == 'DELETE':
        film.delete()
        return JsonResponse({'message': 'Фильм удалён'})