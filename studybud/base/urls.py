from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name = "home"),
    path('room/<str:pk>/', views.room, name = "room"),

    # path('homehttp', views.homehttp, name = "homehttp"),
    # path('roomhttp/', views.roomhttp, name = "roomhttp"),

    path('create-room/', views.createRoom, name="create-room"),
    path('update-room/<str:pk>/', views.updateRoom, name="update-room"),
    path('delete-room/<str:pk>/', views.deleteRoom, name="delete-room"),

    path('login/', views.LoginPage, name="login"),
    path('logout/', views.LogoutUser, name="logout"),
    path('register/', views.RegisterPage, name="register"),
    path('delete-message/<str:pk>/', views.deleteMessage, name="delete-message"),
    path('user/<str:pk>/', views.userProfile, name="user-profile"),
]