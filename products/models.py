from django.db import models
from django.utils.text import slugify


class Product(models.Model):
    """
    Modèle représentant un produit vendu par l'institut.
    """
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200, verbose_name="Nom du produit")
    slug = models.SlugField(
        max_length=220, 
        unique=True, 
        verbose_name="Slug",
        help_text="Généré automatiquement depuis le nom"
    )
    description = models.TextField(verbose_name="Description détaillée")
    short_description = models.CharField(
        max_length=250, 
        verbose_name="Description courte"
    )
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Prix (€)"
    )
    stock = models.PositiveIntegerField(
        default=0, 
        verbose_name="Stock",
        help_text="Quantité disponible"
    )
    image = models.ImageField(
        upload_to='products/', 
        blank=True, 
        null=True,
        verbose_name="Image"
    )
    category = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="Catégorie"
    )
    is_available = models.BooleanField(
        default=True, 
        verbose_name="Disponible",
        help_text="Produit visible et en stock"
    )
    is_featured = models.BooleanField(
        default=False, 
        verbose_name="Mis en avant",
        help_text="Affiché sur la page d'accueil"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Date de création"
    )

    class Meta:
        ordering = ['-created_at', 'name']
        verbose_name = "Produit"
        verbose_name_plural = "Produits"

    def __str__(self):
        return self.name

    @property
    def in_stock(self):
        """Retourne True si le produit est en stock."""
        return self.stock > 0

    def save(self, *args, **kwargs):
        """Génère automatiquement le slug depuis le nom s'il n'existe pas."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
