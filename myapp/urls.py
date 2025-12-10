from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search, name='search'),
    path('reviews/<str:event_id>/', views.reviews, name='reviews'),
    path('login/', views._login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views._logout, name='logout'),

    path('reviews/submit/<str:event_id>/', views.submit_review, name='submit_review'),
    path('reviews/<str:event_id>/edit/<int:review_id>/', views.edit_review, name='edit_review'),
    path('reviews/delete/<int:review_id>/', views.delete_review, name='delete_review'),
]
