from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PredictImageView, UtilisateurViewSet

# Créer un router pour les ViewSets
router = DefaultRouter()
router.register(r'utilisateurs', UtilisateurViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('predict/', PredictImageView.as_view(), name='predict'),
]
