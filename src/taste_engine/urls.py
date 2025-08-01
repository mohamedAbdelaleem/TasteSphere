from django.urls import path

from taste_engine.views import RecommendationEngineView

urlpatterns = [
    path('', RecommendationEngineView().as_view(), name="recommendation")
]