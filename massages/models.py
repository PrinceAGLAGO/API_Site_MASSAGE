from django.db import models
from django.utils.text import slugify


class Massage(models.Model):
    """
    Modèle représentant un massage proposé par l'institut.
    """
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, verbose_name="Nom du massage")
    slug = models.SlugField(
        max_length=120, 
        unique=True, 
        verbose_name="Slug",
        help_text="Généré automatiquement depuis le nom"
    )
    description = models.TextField(verbose_name="Description détaillée")
    short_description = models.CharField(
        max_length=200, 
        verbose_name="Description courte",
        help_text="Résumé pour les cards"
    )
    duration_min = models.PositiveIntegerField(
        verbose_name="Durée (minutes)",
        help_text="Durée en minutes"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Prix (€)"
    )
    image = models.ImageField(
        upload_to='massages/', 
        blank=True, 
        null=True,
        verbose_name="Image"
    )
    benefits = models.TextField(
        blank=True, 
        verbose_name="Bénéfices",
        help_text="Liste des bénéfices du massage"
    )
    is_active = models.BooleanField(
        default=True, 
        verbose_name="Actif",
        help_text="Massage visible sur le site"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Date de création"
    )

    class Meta:
        ordering = ['name']
        verbose_name = "Massage"
        verbose_name_plural = "Massages"

    def __str__(self):
        return f"{self.name} ({self.duration_min} min)"

    def save(self, *args, **kwargs):
        """Génère automatiquement le slug depuis le nom s'il n'existe pas."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
