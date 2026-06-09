from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),

    path('api/genres/', views.genre_list, name='genre_list'),
    path('api/genres/<int:pk>/', views.genre_detail, name='genre_detail'),

    path('api/movies/', views.movie_list, name='movie_list'),
    path('api/movies/<int:pk>/', views.movie_detail, name='movie_detail'),
]