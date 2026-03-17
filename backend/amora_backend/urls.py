from __future__ import annotations

from django.contrib import admin
from django.urls import path

from api import views


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health", views.health, name="health"),
    path("auth/register", views.register, name="register"),
    path("auth/login", views.login, name="login"),
    path("users/me", views.me, name="me"),
    path("survey/questions", views.survey_questions, name="survey_questions"),
    path("survey/submit", views.survey_submit, name="survey_submit"),
    path("debug/survey", views.debug_survey, name="debug_survey"),
]

