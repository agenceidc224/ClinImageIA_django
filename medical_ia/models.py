import secrets
import uuid

from django.db import models


class Utilisateur(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)

    photo_url = models.ImageField(
        upload_to='photos_profils/',
        null=True,
        blank=True
    )

    poste = models.CharField(max_length=100)

    telephone = models.CharField(
        max_length=20,
        unique=True
    )

    email = models.EmailField(
        unique=True
    )

    annee_service = models.CharField(max_length=50)

    password = models.CharField(max_length=255)

    date_creation = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.nom} {self.prenom}"


class HistoriqueAnalyse(models.Model):

    SEVERITE_CHOICES = [
        ('faible', 'Faible'),
        ('moderee', 'Modérée'),
        ('elevee', 'Élevée'),
        ('critique', 'Critique'),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='historiques'
    )

    image_url = models.ImageField(
        upload_to='analyses/',
        null=True,
        blank=True
    )

    nom_maladie = models.CharField(max_length=255)

    confiance = models.FloatField(
        help_text="Score de confiance entre 0 et 1"
    )

    severite = models.CharField(
        max_length=20,
        choices=SEVERITE_CHOICES,
        default='faible'
    )

    notes = models.TextField(
        null=True,
        blank=True
    )

    synchronise = models.BooleanField(
        default=False,
        help_text="Indique si l'analyse est synchronisée avec le client"
    )

    date_analyse = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.nom_maladie} - {self.utilisateur} ({self.date_analyse.strftime('%d/%m/%Y')})"

    class Meta:
        ordering = ['-date_analyse']
        verbose_name = "Historique d'analyse"
        verbose_name_plural = "Historiques d'analyses"

        
class AuthToken(models.Model):
    utilisateur = models.OneToOneField(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='auth_token'
    )
    key = models.CharField(max_length=64, unique=True, db_index=True)
    created = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = secrets.token_hex(32)
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"Token for {self.utilisateur}"
