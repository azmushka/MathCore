from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("level/<int:level>/", views.level_detail, name="level_detail"),
    path("train/<int:level>/", views.train, name="train"),
    path("result/", views.result, name="result"),
]
