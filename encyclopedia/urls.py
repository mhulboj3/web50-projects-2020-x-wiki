from django.urls import path

from . import views

app_name = "encyclopedia"

urlpatterns = [
    path("", views.index, name="index"),
    path("wiki/<str:title>", views.entry, name="entry"),
    path('random/', views.random_page, name='random_page'),
    path("add_page", views.add_page, name="add_page"),
    path("search/", views.search, name="search"),
    path("wiki/<str:title>/edit", views.edit_page, name="edit_page")
]
