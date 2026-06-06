import secrets

from django.contrib.auth.hashers import check_password
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AuthToken, Utilisateur
from .serializers import UtilisateurSerializer

class UtilisateurViewSet(viewsets.ModelViewSet):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer

    def list(self, request, *args, **kwargs):
        """GET /api/utilisateurs/"""
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        """GET /api/utilisateurs/{id}/"""
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST /api/utilisateurs/"""
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        """PUT /api/utilisateurs/{id}/"""
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """PATCH /api/utilisateurs/{id}/"""
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """DELETE /api/utilisateurs/{id}/"""
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['post'])
    def login(self, request):
        """POST /api/utilisateurs/login/"""
        identifier = request.data.get('identifiant')
        password = request.data.get('password')

        if not identifier or not password:
            return Response(
                {'detail': 'identifier et password sont requis.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if '@' in identifier:
            utilisateur = Utilisateur.objects.filter(email__iexact=identifier).first()
        else:
            utilisateur = Utilisateur.objects.filter(telephone__iexact=identifier).first()

        if not utilisateur or not check_password(password, utilisateur.password):
            return Response(
                {'detail': 'Identifiants invalides.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token, created = AuthToken.objects.get_or_create(utilisateur=utilisateur)
        if not created:
            token.key = secrets.token_hex(32)
            token.save()

        serializer = self.get_serializer(utilisateur)
        return Response({
            'token': token.key,
            'utilisateur': serializer.data
        })

    @action(detail=False, methods=['get'])
    def search(self, request):
        """GET /api/utilisateurs/search/?q=nom"""
        query = request.query_params.get('q')
        if not query:
            return Response(
                {'detail': 'Le paramètre q est requis.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        utilisateurs = self.queryset.filter(
            Q(nom__icontains=query) |
            Q(prenom__icontains=query) |
            Q(email__icontains=query)
        )
        serializer = self.get_serializer(utilisateurs, many=True)
        return Response(serializer.data)


class PredictImageView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, *args, **kwargs):
        image = request.FILES.get('image')
        if not image:
            return Response(
                {'detail': 'Le champ image est requis.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        prediction = self._predict_image(image)
        return Response(prediction, status=status.HTTP_200_OK)

    def _predict_image(self, image_file):
        # TODO: remplacer cette implémentation par l'appel à votre modèle IA.
        # Exemple : charger le modèle, pré-traiter l'image, puis exécuter la prédiction.
        image_file.seek(0)
        _ = image_file.read()

        return {
            'prediction': 'non_defini',
            'confidence': 0.0,
            'detail': 'Remplacez cette réponse par le résultat du modèle IA.'
        }
