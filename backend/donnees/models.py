from django.db import models

class Lieu(models.Model):
    """
    Représente un emplacement physique dans la hiérarchie des lieux (site, bâtiment, salle…).

    Les lieux sont organisés en arbre via la clé étrangère ``lieuParent``. Un lieu sans parent
    est une racine (ex : site principal). Les coordonnées x/y permettent de positionner un lieu
    sur le plan de son parent.
    """
    nomLieu = models.CharField(max_length=50, help_text="Name of the location.")
    typeLieu = models.CharField(
        max_length=50,
        help_text="Optional additional information about the specified location type."
    )
    lienPlan = models.CharField(max_length=200, blank=True, null=True, help_text="Link to a floor plan of the location.")
    lieuParent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        help_text="Reference to the parent structure (another location) where this item is located."
    )
    x = models.FloatField(null=True, blank=True, help_text="X coordinate of the location relative to its parent location.")
    y = models.FloatField(null=True, blank=True, help_text="Y coordinate of the location relative to its parent location.")

    def __str__(self):
        return f"{self.id} - {self.nomLieu}"

    class Meta:
        db_table = 'gimao_lieu'
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'
        indexes = [
            models.Index(fields=['nomLieu'], name='lieu_nom_idx'),
        ]
        


class TypeDocument(models.Model):
    """
    Catégorie de document (ex : notice technique, bon de commande, certificat).
    Utilisée pour classer les documents attachés aux équipements, DI et BT.
    """
    nomTypeDocument = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.id} - {self.nomTypeDocument}"

    class Meta:
        db_table = 'gimao_type_document'
        verbose_name = 'Document type'
        verbose_name_plural = 'Document types'
        indexes = [
            models.Index(fields=['nomTypeDocument'], name='typedoc_nom_idx'),
        ]

class Document(models.Model):
    """
    Fichier attaché à une entité du système (équipement, DI, BT, plan de maintenance).

    Le fichier est stocké dans le dossier ``media/documents/``. Un même document peut être
    associé à plusieurs entités via les tables d'association dédiées (``DocumentEquipement``,
    ``BonTravailDocument``, etc.).
    """
    nomDocument = models.CharField(max_length=100, help_text="Name of the document.")
    cheminAcces = models.FileField(upload_to='documents/', help_text="Path to the document file.")
    typeDocument = models.ForeignKey(
        TypeDocument,
        on_delete=models.CASCADE,
        help_text="Type of the document."
    )

    def __str__(self):
        return f"{self.id} - {self.nomDocument}"

    class Meta:
        db_table = 'gimao_document'
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'
        
        
class Fabricant(models.Model):
    """
    Représente un fabricant d'équipements.
    """
    nom = models.CharField(max_length=100, help_text="Manufacturer name")
    email = models.EmailField(max_length=191, blank=True, null=True, help_text="Manufacturer email address")
    numTelephone = models.CharField(max_length=20, blank=True, null=True, help_text="Manufacturer phone number")
    serviceApresVente = models.BooleanField(default=False, help_text="Indicates whether the manufacturer offers after-sales service")
    adresse = models.ForeignKey('Adresse', on_delete=models.CASCADE, null=True, blank=True, help_text="Manufacturer address")

    def __str__(self):
        return f"{self.id} - {self.nom}"
    
    class Meta:
        db_table = 'gimao_fabricant'
        verbose_name = 'Manufacturer'
        verbose_name_plural = 'Manufacturers'
        indexes = [
            models.Index(fields=['nom'], name='fabricant_nom_idx'),
        ]
        


class Fournisseur(models.Model):
    """
    Représente un fournisseur d'équipements.
    """
    nom = models.CharField(max_length=100, help_text="Supplier name")
    email = models.EmailField(max_length=191, blank=True, null=True, help_text="Supplier email address")
    numTelephone = models.CharField(max_length=20, blank=True, null=True, help_text="Supplier phone number")
    serviceApresVente = models.BooleanField(default=False, help_text="Indicates whether the supplier offers after-sales service")
    adresse = models.ForeignKey('Adresse', on_delete=models.CASCADE, null=True, blank=True, help_text="Supplier address")

    def __str__(self):
        return f"{self.id} - {self.nom}"
    
    class Meta:
        db_table = 'gimao_fournisseur'
        verbose_name = 'Supplier'
        verbose_name_plural = 'Suppliers'   
        indexes = [
            models.Index(fields=['nom'], name='fournisseur_nom_idx'),
        ]


class Adresse(models.Model):
    """
    Représente une adresse physique.
    """
    numero = models.CharField(max_length=10, help_text="Street number")
    rue = models.CharField(max_length=255, help_text="Street name")
    ville = models.CharField(max_length=100, help_text="City name")
    code_postal = models.CharField(max_length=20, help_text="Postal code")
    pays = models.CharField(max_length=100, help_text="Country name")
    complement = models.CharField(max_length=255, blank=True, null=True, help_text="Optional additional address information")
    
    def __str__(self):
        parts = [str(self.id)]
        
        # Adresse (numéro + rue)
        rue_complete = f"{self.numero} {self.rue}".strip()
        if rue_complete:
            parts.append(rue_complete)
            
        # Localisation
        loc_parts = [p for p in [self.ville, self.code_postal, self.pays] if p]
        if loc_parts:
            parts.append(", ".join(loc_parts))
            
        return " - ".join(parts)
    
    class Meta:
        db_table = 'gimao_adresse'
        verbose_name = 'Address'
        verbose_name_plural = 'Addresses'
