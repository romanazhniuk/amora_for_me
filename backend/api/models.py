from __future__ import annotations

from django.conf import settings
from django.db import models


class SurveyResult(models.Model):
    GROUP_CHOICES = [("teen", "teen"), ("adult", "adult")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="survey_results")
    group = models.CharField(max_length=20, choices=GROUP_CHOICES, db_index=True)
    total_score = models.IntegerField()
    state = models.CharField(max_length=50)
    advice_json = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["user", "created_at"])]

