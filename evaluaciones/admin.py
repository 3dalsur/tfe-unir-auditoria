from django.contrib import admin
from .models import Evaluation
@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display=("unit","entity","application_date","auditor","created_at")
    search_fields=("unit","entity","auditor")
