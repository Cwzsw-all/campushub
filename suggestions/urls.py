from django.urls import path

from . import views

app_name = 'suggestions'

urlpatterns = [
    path('', views.suggestion_list, name='suggestion_list'),
    path('my/', views.my_suggestions, name='my_suggestions'),
    path('new/', views.suggestion_create, name='suggestion_create'),
    path('<int:suggestion_id>/', views.suggestion_detail, name='suggestion_detail'),
    path('<int:suggestion_id>/comment/', views.comment_create, name='comment_create'),
    path('<int:suggestion_id>/status/', views.suggestion_status_change, name='suggestion_status_change'),
]
