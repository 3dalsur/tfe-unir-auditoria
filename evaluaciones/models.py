from django.db import models


class Evaluation(models.Model):

    entity = models.CharField(
        max_length=250,
        default="Alcaldía Municipal de Santa Ana Centro"
    )

    unit = models.CharField(max_length=250)

    informant = models.CharField(max_length=250)

    application_date = models.DateField()

    period = models.CharField(max_length=150)

    auditor = models.CharField(max_length=250)

    auditor_notes = models.TextField(
        blank=True,
        default=""
    )

    answers = models.JSONField(
        default=dict
    )

    indicators = models.JSONField(
        default=dict
    )

    results = models.JSONField(
        default=dict
    )

    ai_report = models.TextField(
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.unit} - {self.application_date}"