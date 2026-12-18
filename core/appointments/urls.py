from django.urls import path
from . import views

urlpatterns = [
    path("book/", views.book_appointment, name="book_appointment"),
    path("get-doctors/", views.get_doctors, name="get_doctors"),
]
