from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view),
    path('login/', views.login_view, name="login"),
    path('signup/', views.signup_view, name="signup"),
    path('dashboard/', views.dashboard, name="dashboard"),
    path('profile/', views.profile_view, name="profile"),
    path('logout/', views.logout_view, name="logout"),
    path("inflation/", views.inflation_view, name="inflation"),
    path("analytics/", views.analytics, name="analytics"),
    path("edit-expense/<int:expense_id>/", views.edit_expense, name="edit_expense"),
    path("delete-expense/<int:expense_id>/", views.delete_expense, name="delete_expense")
            ] 