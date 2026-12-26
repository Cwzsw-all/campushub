from django.urls import path

from . import views

app_name = 'campusview'

urlpatterns = [
    path('', views.photo_list, name='photo_list'),
    path('new/', views.photo_create, name='photo_create'),
    path('<int:photo_id>/', views.photo_detail, name='photo_detail'),
    path('<int:photo_id>/comment/', views.comment_create, name='comment_create'),
    path('<int:photo_id>/react/<str:kind>/', views.photo_react, name='photo_react'),
]
