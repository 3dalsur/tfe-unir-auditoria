from django.urls import path
from . import views

app_name = "evaluaciones"

urlpatterns = [

    path(
        "",
        views.home,
        name="home"
    ),

    path(
        "evaluacion/nueva/",
        views.new_evaluation,
        name="new"
    ),

    path(
        "evaluacion/<int:pk>/",
        views.result,
        name="result"
    ),

    path(
        "evaluacion/<int:pk>/observaciones/",
        views.update_notes,
        name="update_notes"
    ),

    path(
        "evaluacion/<int:pk>/informe-ia/",
        views.generate_ai_report,
        name="ai"
    ),

    path(
        "api/evaluaciones/",
        views.api_evaluations,
        name="api"
    ),

]