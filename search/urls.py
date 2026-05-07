from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('api/bfs/', views.api_bfs, name='api_bfs'),
    path('api/dfs/', views.api_dfs, name='api_dfs'),
    path('api/ucs/', views.api_ucs, name='api_ucs'),
]