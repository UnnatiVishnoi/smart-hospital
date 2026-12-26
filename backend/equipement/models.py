from django.db import models
from stock.models import Consommable
from donnees.models import Lieu, Document, Fabricant, Fournisseur
from utilisateur.models import Utilisateur
from gimao.mixins import ArchivableMixin



class ModeleEquipement(models.Model):
    """
    Représente un modèle d'équipement fabriqué par un fabricant.
    """
    nom = models.CharField(max_length=100, help_text="Name of the equipment model")
    fabricant = models.ForeignKey(Fabricant, on_delete=models.PROTECT, related_name="modeles", help_text="Manufacturer of the model")

    def __str__(self):
        return f"{self.id} - {self.nom} - {self.fabricant.nom}"
    
    class Meta:
        db_table = 'gimao_modele_equipement'
        verbose_name = 'Equipment model'
        verbose_name_plural = 'Equipment models'
        indexes = [
            models.Index(fields=['nom'], name='modele_nom_idx'),
        ]


class FamilleEquipement(models.Model):
    """
    Représente une famille ou catégorie d'équipements.
    """
    nom = models.CharField(max_length=100, help_text="Name of the equipment family")
    familleParente = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name="sous_familles", help_text="Parent family, if applicable")

    def __str__(self):
        return f"{self.id} - {self.nom}"
    
    class Meta:
        db_table = 'gimao_famille_equipement'
        verbose_name = 'Equipment family'
        verbose_name_plural = 'Equipment families'
        indexes = [
            models.Index(fields=['nom'], name='famille_nom_idx'),
        ]


class Equipement(ArchivableMixin, models.Model):
    """
    Représente un équipement physique.
    """
    TYPE_CHOICES = [
        ('PEDAGOGIQUE', 'Educational'),
        ('INFRASTRUCTURE', 'Infrastructure'),
        ('MECANIQUE', 'Mechanical'),
        ('ELECTRIQUE', 'Electrical'),
        ('HYDRAULIQUE', 'Hydraulic'),
        ('PLURITECHNIQUE', 'Multitechnical'),
    ]

    numSerie = models.CharField(max_length=100, null=True, blank=True, help_text="Serial number of the equipment")
    reference = models.CharField(max_length=100, null=True, blank=True, help_text="Internal or supplier reference")
    dateCreation = models.DateTimeField(auto_now_add=True, help_text="Creation date of the equipment")
    designation = models.CharField(max_length=100, help_text="Name or designation of the equipment")
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, null=True, blank=True, help_text="Equipment type")
    dateMiseEnService = models.DateTimeField(null=True, blank=True, help_text="Commissioning date of the equipment")
    prixAchat = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Purchase price of the equipment")
    lienImage = models.FileField(upload_to='equipement_images/', null=True, blank=True, help_text="Image of the equipment")
    createurEquipement = models.ForeignKey(
        Utilisateur,
        on_delete=models.PROTECT,
        default=None,
        related_name="equipements_crees",
        help_text="User who created the equipment"
    )
    lieu = models.ForeignKey(Lieu, on_delete=models.PROTECT, related_name="equipements", help_text="Location where the equipment is situated")
    documents = models.ManyToManyField( Document, 
                                        through='DocumentEquipement', 
                                        blank=True, 
                                        help_text="Documents associated with the equipment"
                                    )   
    fabricant = models.ForeignKey(Fabricant, on_delete=models.PROTECT, null=True, blank=True, related_name="equipements", help_text="Manufacturer of the equipment")
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.PROTECT, null=True, blank=True, related_name="equipements", help_text="Supplier of the equipment")
    modele = models.ForeignKey(ModeleEquipement, on_delete=models.PROTECT, null=True, blank=True, related_name="equipements", help_text="Model of the equipment")
    famille = models.ForeignKey(FamilleEquipement, null=True, blank=True, on_delete=models.SET_NULL, related_name="equipements", help_text="Family of the equipment")
    x = models.FloatField(null=True, blank=True, help_text="X coordinate of the equipment within the location")
    y = models.FloatField(null=True, blank=True, help_text="Y coordinate of the equipment within the location")

    def __str__(self):
        return f"{self.id} - {self.designation} - {self.numSerie}"


    def get_dernier_statut(self):
        dernier_statut = self.statuts.order_by('-dateChangement').first()
        return dernier_statut.statut if dernier_statut else "Unknown status"
    
    class Meta:
        db_table = 'gimao_equipement'
        verbose_name = 'Equipment'
        verbose_name_plural = 'Equipment'
        indexes = [
            models.Index(fields=['archive', 'designation', 'id'], name='eq_arch_des_id_idx'),
            models.Index(fields=['archive', 'lieu', 'id'], name='eq_arch_lieu_id_idx'),
            models.Index(fields=['archive', 'modele', 'id'], name='eq_arch_mod_id_idx'),
        ]


class StatutEquipement(models.Model):
    """
    Historique des statuts d'un équipement.
    """
    STATUTS_CHOICES = [
        ('EN_FONCTIONNEMENT', 'Operational'),
        ('DEGRADE', 'Degraded'),
        ('A_LARRET', 'Stopped'),
        ('HORS_SERVICE', 'Out of service'),
    ]

    statut = models.CharField(max_length=50, choices=STATUTS_CHOICES, help_text="Status of the equipment")
    dateChangement = models.DateTimeField(auto_now_add=True, help_text="Date of the status change")
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, related_name="statuts", help_text="Equipment concerned")

    def __str__(self):
        return f"{self.id} - {self.statut} - {self.dateChangement}"
    
    class Meta:
        db_table = 'gimao_statut_equipement'
        verbose_name = 'Equipment status'
        verbose_name_plural = 'Equipment statuses'
        ordering = ['-dateChangement']
        indexes = [
            models.Index(fields=['equipement', '-dateChangement'], name='eq_statut_last_idx'),
        ]


class Compteur(models.Model):
    """
    Représente un compteur ou indicateur lié à un équipement pour la maintenance.
    """
    nomCompteur = models.CharField(max_length=100, null=False, default="Compteur sans nom", help_text="Counter name")
    valeurCourante = models.FloatField(help_text="Current value of the counter")
    unite = models.CharField(max_length=50, help_text="Unit of measurement of the counter", default="jours")
    estPrincipal = models.BooleanField(default=False, help_text="Indicates whether this is the main counter for the equipment")
    type = models.CharField(max_length=25, null=False, default="Général", help_text="Counter type")
    

    # Relations 
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, related_name="compteurs", help_text="Equipment associated with the counter")
    

    def __str__(self):
        return f"{self.id} - {self.nomCompteur} - {self.equipement.designation}"
    
    class Meta:
        db_table = 'gimao_compteur'
        verbose_name = 'Counter'
        verbose_name_plural = 'Counters'


class Declencher(models.Model):
    """
    Association métier entre Compteur et PlanMaintenance
    représentant un seuil de déclenchement.
    """

    derniereIntervention = models.IntegerField(
        default=0,
        help_text="Counter value at the last intervention"
    )
    prochaineMaintenance = models.FloatField(
        help_text="Expected value for the next maintenance"
    )
    ecartInterventions = models.FloatField(
        help_text="Average interval between interventions"
    )
    estGlissant = models.BooleanField(
        default=False,
        help_text="Indicates whether the threshold is rolling"
    )
    anticipationJours = models.IntegerField(
        null=True,
        blank=True,
        default=None,
        help_text="Number of days of advance notice before the due date (calendar only)"
    )

    compteur = models.ForeignKey(
        Compteur,
        on_delete=models.CASCADE,
        related_name="declenchements"
    )

    planMaintenance = models.ForeignKey(
        'maintenance.PlanMaintenance',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="declenchements"
    )

    def ordinalToISOString(self, ordinal):
        from datetime import date
        try:
            return date.fromordinal(int(ordinal)).isoformat()
        except Exception:
            return "—"

    def __str__(self):
        if self.compteur.type == "Calendaire":
            # Convertir les valeurs ordinales en format date pour l'affichage
            valeurAfficheeProchaine = self.ordinalToISOString(self.prochaineMaintenance)

            return(
                f"{self.id} - {self.compteur.nomCompteur} - Threshold: {valeurAfficheeProchaine} "
                f"(Last: {self.ordinalToISOString(self.derniereIntervention)}, Interval: {self.ecartInterventions} {self.compteur.unite},"
                f" Rolling: {'Yes' if self.estGlissant else 'No'})"
            )

        else:
            valeurAfficheeProchaine = self.prochaineMaintenance
            return (
                f"{self.id} - {self.compteur.nomCompteur} - Threshold: {valeurAfficheeProchaine} {self.compteur.unite }"
                f" (Last: {self.derniereIntervention} {self.compteur.unite}, Interval: {self.ecartInterventions} {self.compteur.unite},"
                f" Rolling: {'Yes' if self.estGlissant else 'No'})"
            )

    class Meta:
        db_table = 'gimao_declencher'
        verbose_name = 'Threshold'
        verbose_name_plural = 'Thresholds'
        constraints = [
            models.UniqueConstraint(
                fields=['compteur', 'planMaintenance'],
                name='unique_declenchement_compteur_valeur'
            )
        ]


class Constituer(models.Model):
    """
    Relation many-to-many entre Equipement et Consommable (de l'app stock).
    """
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, help_text="Associated equipment")
    consommable = models.ForeignKey(Consommable, on_delete=models.CASCADE, help_text="Associated consumable")

    def __str__(self):
        return f"{self.id} - Equipment {self.equipement_id} - Consumable {self.consommable_id}"
    
    class Meta:
        db_table = 'gimao_constituer'
        verbose_name = 'Equipment composition'
        verbose_name_plural = 'Equipment compositions'
        
        
class DocumentEquipement(models.Model):
    """
    Relation many-to-many entre Equipement et Document (de l'app donnees).
    """
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, help_text="Associated equipment")
    document = models.ForeignKey(Document, on_delete=models.CASCADE, help_text="Associated document")

    def __str__(self):
        return f"{self.id} - Equipment {self.equipement_id} - Document {self.document_id}"
    
    class Meta:
        db_table = 'gimao_document_equipement'
        verbose_name = 'Document-Equipment link'
        verbose_name_plural = 'Document-Equipment links'
