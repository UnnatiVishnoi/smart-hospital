from django.db import models
from django.core.validators import MinValueValidator

from stock.models import Consommable
from equipement.models import Equipement, Compteur
from utilisateur.models import Utilisateur
from stock.models import Consommable
from donnees.models import Fabricant, Fournisseur, Document
from gimao.mixins import ArchivableMixin

class DemandeIntervention(ArchivableMixin, models.Model):
    """
    Demande d'intervention signalant une anomalie sur un équipement.

    Cycle de vie du statut :
        EN_ATTENTE → ACCEPTEE → TRANSFORMEE (création d'un BT)
        EN_ATTENTE → REFUSEE

    ``statut_suppose`` reflète l'état de l'équipement tel que perçu par l'opérateur
    au moment de la déclaration (peut différer du statut officiel de l'équipement).
    ``date_changementStatut`` est mis à jour à chaque transition de statut.
    """
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'Pending'),
        ('ACCEPTEE', 'Accepted'),
        ('REFUSEE', 'Rejected'),
        ('TRANSFORMEE', 'Transformed'),
    ]
    
    STATUTS_EQUIPEMENT_CHOICES = [
        ('EN_FONCTIONNEMENT', 'Operational'),
        ('DEGRADE', 'Degraded'),
        ('A_LARRET', 'Stopped'),
        ('HORS_SERVICE', 'Out of service'),
    ]
    
    commentaire = models.TextField(blank=True, null=True)
    nom = models.CharField(max_length=255)
    statut = models.CharField(max_length=50, choices=STATUT_CHOICES)
    statut_suppose = models.CharField(max_length=50, choices=STATUTS_EQUIPEMENT_CHOICES, default="EN_FONCTIONNEMENT")
    date_creation = models.DateTimeField()
    date_changementStatut = models.DateTimeField()
    
    # Relations
    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name='demandes_intervention'
    )
    equipement = models.ForeignKey(
        Equipement,
        on_delete=models.CASCADE,
        related_name='demandes_intervention'
    )
    documents = models.ManyToManyField(
        Document,
        through='DemandeInterventionDocument',
        related_name='demandes_intervention',
        blank=True
    )
    
    class Meta:
        db_table = 'gimao_demande_intervention'
        verbose_name = 'Intervention request'
        verbose_name_plural = 'Intervention requests'
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['archive', 'date_creation', 'id'], name='di_arch_date_id_idx'),
            models.Index(fields=['archive', 'equipement', 'date_creation', 'id'], name='di_arch_eq_date_idx'),
            models.Index(fields=['archive', 'utilisateur', 'date_creation', 'id'], name='di_arch_user_date_idx'),
        ]
    
    def __str__(self):
        try:
            return f"{self.id} - {self.nom} - {self.equipement}"
        except Equipement.DoesNotExist:
            return f"{self.id} - {self.nom} - Equipment deleted (id={self.equipement_id})"


class BonTravail(ArchivableMixin, models.Model):
    """
    Bon de travail généré suite à l'acceptation d'une demande d'intervention.

    Cycle de vie du statut :
        EN_ATTENTE → EN_COURS → TERMINE → CLOTURE
        EN_ATTENTE ou EN_COURS → EN_RETARD (géré automatiquement par le cron ``update_bt_status``)

    ``utilisateur_assigne`` est un M2M : plusieurs techniciens peuvent être affectés au même BT.
    ``responsable`` est le gestionnaire GMAO qui a validé la clôture.
    ``pieces_recuperees`` / ``date_recuperation`` tracent la restitution des consommables
    lorsque l'intervention n'a finalement pas eu lieu.
    ``commentaire_refus_cloture`` est renseigné si le responsable refuse la clôture demandée.
    """
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'Pending'),
        ('EN_COURS', 'In progress'),
        ('TERMINE', 'Completed'),
        ('EN_RETARD', 'Overdue'),
        ('CLOTURE', 'Closed'),
    ]
    
    TYPE_CHOICES = [
        ('CORRECTIF', 'Corrective'),
        ('PREVENTIF', 'Preventive')
    ]
    
    nom = models.CharField(max_length=255)
    diagnostic = models.TextField(blank=True, null=True)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    date_assignation = models.DateTimeField(blank=True, null=True)
    date_cloture = models.DateTimeField(blank=True, null=True)
    date_debut = models.DateTimeField(blank=True, null=True)
    date_fin = models.DateTimeField(blank=True, null=True)
    date_prevue = models.DateTimeField(blank=True, null=True)
    duree_previsionnelle = models.DurationField(blank=True, null=True)
    statut = models.CharField(
        max_length=50,
        choices=STATUT_CHOICES,
        default='EN_ATTENTE'
    )
    commentaire = models.TextField(blank=True, null=True)
    commentaire_refus_cloture = models.TextField(blank=True, null=True)

    pieces_recuperees = models.BooleanField(
        default=False,
        help_text="Indicates whether all parts have been recovered for this work order"
    )
    date_recuperation = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date on which the parts were recovered"
    )
    
    # Relations
    demande_intervention = models.ForeignKey(
        DemandeIntervention,
        on_delete=models.CASCADE,
        related_name='bons_travail'
    )
    utilisateur_assigne = models.ManyToManyField(
        Utilisateur,
        blank=True,
        related_name='bons_travail_assignes'
    )
    responsable = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bons_travail_responsable'
    )
    consommables = models.ManyToManyField(
        Consommable,
        through='BonTravailConsommable',
        related_name='bons_travail',
        blank=True
    )
    documents = models.ManyToManyField(
        Document,
        through='BonTravailDocument',
        related_name='bons_travail',
        blank=True
    )

    class Meta:
        db_table = 'bon_travail'
        verbose_name = 'Work order'
        verbose_name_plural = 'Work orders'
        ordering = ['-date_assignation']
    
    def __str__(self):
        return f"{self.id} - {self.nom} - {self.statut}"
    
    class Meta:
        db_table = 'gimao_bon_travail'
        verbose_name = 'Work order'
        verbose_name_plural = 'Work orders'
        indexes = [
            models.Index(fields=['archive', 'date_assignation', 'id'], name='bt_arch_assign_idx'),
            models.Index(fields=['archive', 'statut', 'date_assignation', 'id'], name='bt_arch_statut_idx'),
        ]


class TypePlanMaintenance(models.Model):
    """Type de plan de maintenance (préventif, prédictif, etc.)"""
    libelle = models.CharField(max_length=100, unique=True)
    
    class Meta:
        db_table = 'type_plan_maintenance'
        verbose_name = 'Maintenance plan type'
        verbose_name_plural = 'Maintenance plan types'
    
    def __str__(self):
        return f"{self.id} - {self.libelle}"
    
    class Meta:
        db_table = 'gimao_type_plan_maintenance'
        verbose_name = 'Maintenance plan type'
        verbose_name_plural = 'Maintenance plan types'


class PlanMaintenance(models.Model):
    """Plan de maintenance pour un équipement"""
    nom = models.CharField(max_length=255)
    commentaire = models.TextField(blank=True, null=True)

    necessiteHabilitationElectrique = models.BooleanField(default=False, help_text="Requires electrical certification")
    necessitePermisFeu = models.BooleanField(default=False, help_text="Requires a fire permit")
    
    # Relations
    type_plan_maintenance = models.ForeignKey(
        TypePlanMaintenance,
        on_delete=models.CASCADE,
        related_name='plans_maintenance'
    )
    equipement = models.ForeignKey(
        Equipement,
        on_delete=models.CASCADE,
        related_name='plans_maintenance'
    )
    
    # Relations Many-to-Many
    documents = models.ManyToManyField(
        Document,
        through='PlanMaintenanceDocument',
        related_name='plans_maintenance',
        blank=True
    )
    consommables = models.ManyToManyField(
        Consommable,
        through='PlanMaintenanceConsommable',
        related_name='plans_maintenance',
        blank=True
    )
    
    class Meta:
        db_table = 'gimao_plan_maintenance'
        verbose_name = 'Maintenance plan'
        verbose_name_plural = 'Maintenance plans'
    
    def __str__(self):
        return f"{self.id} - {self.nom} - {self.equipement}"



# ==================== TABLE D'ASSOCIATION ====================

class PlanMaintenanceConsommable(models.Model):
    """Table d'association entre PlanMaintenance et Consommable"""
    plan_maintenance = models.ForeignKey(
        PlanMaintenance,
        on_delete=models.PROTECT
    )
    consommable = models.ForeignKey(
        Consommable,
        on_delete=models.CASCADE
    )
    quantite_necessaire = models.IntegerField(
        validators=[MinValueValidator(1)],
        default=1,
        help_text="Quantity required for this plan"
    )
    
    class Meta:
        db_table = 'gimao_plan_maintenance_consommable'
        unique_together = ['plan_maintenance', 'consommable']
        verbose_name = 'Required consumable'
        verbose_name_plural = 'Required consumables'
    
    def __str__(self):
        return f"{self.id} - {self.plan_maintenance.nom} - Consumable {self.consommable.designation} (x{self.quantite_necessaire})"
    
    
class PlanMaintenanceDocument(models.Model):
    """Table d'association entre PlanMaintenance et Document"""
    plan_maintenance = models.ForeignKey(
        PlanMaintenance,
        on_delete=models.CASCADE
    )
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE
    )
    
    class Meta:
        db_table = 'gimao_plan_maintenance_document'
        unique_together = ['plan_maintenance', 'document']
        verbose_name = 'Maintenance plan document'
        verbose_name_plural = 'Maintenance plan documents'
    
    def __str__(self):
        return f"{self.id} - {self.plan_maintenance.nom} - Document {self.document.nomDocument}"

class DemandeInterventionDocument(models.Model):
    """Table d'association entre DemandeIntervention et Document"""
    demande_intervention = models.ForeignKey(
        DemandeIntervention,
        on_delete=models.CASCADE
    )
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE
    )
    
    class Meta:
        db_table = 'gimao_demande_intervention_document'
        unique_together = ['demande_intervention', 'document']
        verbose_name = 'Intervention request document'
        verbose_name_plural = 'Intervention request documents'
    
    def __str__(self):
        return f"{self.id} - {self.demande_intervention.nom} - Document {self.document.nomDocument}"


class BonTravailDocument(models.Model):
    """Table d'association entre BonTravail et Document"""
    bon_travail = models.ForeignKey(
        BonTravail,
        on_delete=models.CASCADE
    )
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE
    )

    class Meta:
        db_table = 'gimao_bon_travail_document'
        unique_together = ['bon_travail', 'document']
        verbose_name = 'Work order document'
        verbose_name_plural = 'Work order documents'

    def __str__(self):
        return f"{self.id} - {self.bon_travail.nom} - Document {self.document.nomDocument}"


class BonTravailConsommable(models.Model):
    """Table d'association entre BonTravail et Consommable"""
    bon_travail = models.ForeignKey(
        BonTravail,
        on_delete=models.CASCADE
    )
    consommable = models.ForeignKey(
        Consommable,
        on_delete=models.CASCADE
    )
    quantite_utilisee = models.IntegerField(
        validators=[MinValueValidator(0)],
        default=0,
        help_text="Quantity used for this work order"
    )
    estConfirme = models.BooleanField(
        default=False,
        help_text="Indicates whether the consumable has been issued"
    )
    date_confirme = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date on which the consumable was distributed"
    )
    magasin_reserve = models.ForeignKey(
        'stock.Magasin',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Store where the consumable has been set aside"
    )
    
    class Meta:
        db_table = 'gimao_bon_travail_consommable'
        unique_together = ['bon_travail', 'consommable']
        verbose_name = 'Used consumable'
        verbose_name_plural = 'Used consumables'
        indexes = [
            models.Index(fields=['bon_travail', 'estConfirme'], name='bt_conso_conf_idx'),
        ]
    
    def __str__(self):
        return f"{self.id} - {self.bon_travail.nom} - {self.consommable.designation} (x{self.quantite_utilisee})"


class BonTravailConsommableReservation(models.Model):
    """Repartition d'un consommable de BT sur un ou plusieurs magasins."""

    bon_travail_consommable = models.ForeignKey(
        BonTravailConsommable,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    magasin = models.ForeignKey(
        'stock.Magasin',
        on_delete=models.CASCADE,
        related_name='reservations_bt'
    )
    quantite = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Quantity reserved in this store for this consumable"
    )

    class Meta:
        db_table = 'gimao_bon_travail_consommable_reservation'
        unique_together = ['bon_travail_consommable', 'magasin']
        verbose_name = 'Consumable reservation'
        verbose_name_plural = 'Consumable reservations'

    def __str__(self):
        return f"{self.id} - {self.bon_travail_consommable.bon_travail.nom} - Reservation {self.magasin.nom} (x{self.quantite})"
