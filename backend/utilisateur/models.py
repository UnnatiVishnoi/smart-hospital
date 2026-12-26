from django.db import models
import uuid
from django.contrib.auth.hashers import make_password, check_password

class Role(models.Model):
    """
    Représente un rôle attribué à un utilisateur
    """
    nomRole = models.CharField(
        max_length=50,
        help_text="Role name (e.g., Administrator, Technician, etc.)"
    )
    estDefaut = models.BooleanField(
        default=False,
        help_text="Default role that cannot be deleted"
    )
    # rang = models.PositiveSmallIntegerField(
    #     help_text="Rang du rôle pour hiérarchiser les permissions (plus petit = plus élevé)"
    # )
    permissions = models.ManyToManyField(
        'Permission',
        through='RolePermission',
        related_name='roles',
        help_text="Permissions associated with this role"
    )

    def __str__(self):
        return f"{self.id} - {self.nomRole}"
    
    class Meta:
        db_table = 'gimao_role'
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'
        indexes = [
            models.Index(fields=['nomRole'], name='role_nom_idx'),
        ]
        # ordering = ['rang']


class Utilisateur(models.Model):
    """
    Représente un utilisateur du système.
    """
    nomUtilisateur = models.CharField(
        max_length=50,
        unique=True,
        help_text="Unique identifier used for login"
    )
    motDePasse = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        help_text="Hashed password of the user (null if not yet set)"
    )
    prenom = models.CharField(
        max_length=50,
        help_text="First name of the user"
    )
    nomFamille = models.CharField(
        max_length=50,
        help_text="Last name of the user"
    )
    email = models.EmailField(
        max_length=150,
        unique=True,
        help_text="Email address of the user"
    )
    photoProfil = models.FileField(
        upload_to='utilisateur_photos/',
        null=True,
        blank=True,
        help_text="Profile photo of the user"
    )
    derniereConnexion = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date and time of the last login"
    )
    dateCreation = models.DateTimeField(
        auto_now_add=True,
        help_text="Date the account was created"
    )
    actif = models.BooleanField(
        default=True,
        help_text="Indicates whether the account is active"
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="utilisateurs",
        help_text="Role assigned to the user"
    )

    def save(self, *args, **kwargs):
        old_file = None
        if self.pk:
            try:
                old = Utilisateur.objects.only('photoProfil').get(pk=self.pk)
                old_file = old.photoProfil if old and old.photoProfil else None
            except Utilisateur.DoesNotExist:
                old_file = None

        super().save(*args, **kwargs)

        # Si la photo a été remplacée ou supprimée, on supprime l'ancien fichier.
        try:
            current_name = self.photoProfil.name if self.photoProfil else ''
            old_name = old_file.name if old_file else ''
            if old_name and old_name != current_name:
                old_file.delete(save=False)
        except Exception:
            # Ne pas casser une sauvegarde d'utilisateur si le fichier n'est plus présent.
            pass

    def delete(self, *args, **kwargs):
        file_to_delete = self.photoProfil if self.photoProfil else None
        super().delete(*args, **kwargs)
        try:
            if file_to_delete and file_to_delete.name:
                file_to_delete.delete(save=False)
        except Exception:
            pass

    def get_full_name(self):
        return f"{self.prenom} {self.nomFamille}"

    def set_password(self, raw_password):
        if raw_password:
            self.motDePasse = make_password(raw_password)
        else:
            self.motDePasse = None
    
    def check_password(self, raw_password):
        if not self.motDePasse:
            return False
        return check_password(raw_password, self.motDePasse)
    
    def has_usable_password(self):
        return self.motDePasse is not None and self.motDePasse != ''
    
    def premiere_connexion(self):
        return self.derniereConnexion is None

    def __str__(self):
        return f"{self.id} - {self.nomUtilisateur} - {self.prenom} {self.nomFamille}"
    
    class Meta:
        db_table = 'gimao_utilisateur'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['nomFamille', 'prenom']
        indexes = [
            models.Index(fields=['nomFamille', 'prenom', 'id'], name='user_name_list_idx'),
            models.Index(fields=['role', 'nomFamille', 'prenom', 'id'], name='user_role_list_idx'),
        ]


class Log(models.Model):
    """
    Représente un journal d'activité ou de modification dans le système.
    """
    type = models.CharField(
        max_length=50,
        help_text="Log type (e.g., création, modification, suppression)"
    )
    nomTable = models.CharField(
        max_length=50,
        help_text="Name of the table affected by the action"
    )
    idCible = models.JSONField(
        help_text="Identifier(s) of the modified object"
    )
    champsModifies = models.JSONField(
        help_text="Modified fields and their new values"
    )
    date = models.DateTimeField(
        auto_now_add=True,
        help_text="Date and time of the action"
    )
    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="logs",
        help_text="User who performed the action"
    )
    group = models.UUIDField(
        null=True,
        blank=True,
        editable=False,
        help_text="Unique identifier of the log group (linked to a request)"
    )

    def __str__(self):
        return f"{self.id} - {self.nomTable} - action: {self.type} - {self.date}"
    
    class Meta:
        db_table = 'gimao_log'
        verbose_name = 'Log'
        verbose_name_plural = 'Logs'
        ordering = ['-date']
        indexes = [
            # Tri par date descendant (consultation par défaut)
            models.Index(fields=['-date'], name='log_date_desc_idx'),
            # Filtrage par utilisateur + date (logs d'un utilisateur)
            models.Index(fields=['utilisateur', '-date'], name='log_user_date_idx'),
            # Filtrage par table cible (ex : toutes les modifications sur BT)
            models.Index(fields=['nomTable', '-date'], name='log_table_date_idx'),
        ]



class Module(models.Model):
    """
    Représente un module fonctionnel regroupant des permissions (ex: di, bt, eq).
    """
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text="Short code of the module (e.g., di, bt, eq)"
    )
    nom = models.CharField(
        max_length=100,
        help_text="Readable name of the module (e.g., Intervention Requests)"
    )

    def __str__(self):
        return self.nom

    class Meta:
        db_table = 'gimao_module'
        verbose_name = 'Module'
        verbose_name_plural = 'Modules'
        ordering = ['nom']


class Permission(models.Model):
    """
    Représente une permission spécifique attribuée à un rôle.
    """
    TYPE_AFFICHAGE = 'affichage'
    TYPE_ACTION = 'action'
    TYPE_CHOICES = [
        (TYPE_AFFICHAGE, 'Display'),
        (TYPE_ACTION, 'Action'),
    ]

    nomPermission = models.CharField(
        max_length=100,
        help_text="Permission name (e.g., ajouter_utilisateur, supprimer_equipement)",
        unique=True
    )

    description = models.TextField(
        null=True,
        blank=True,
        help_text="Detailed description of the permission"
    )

    type = models.CharField(
        max_length=10,
        choices=TYPE_CHOICES,
        default=TYPE_ACTION,
        help_text="Permission type: display (read) or action (write)"
    )

    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enfants',
        help_text="Prerequisite permission: checking this permission also checks its parent"
    )

    module = models.ForeignKey(
        'Module',
        on_delete=models.PROTECT,
        related_name='permissions',
        null=True,
        blank=True,
        help_text="Module to which this permission belongs"
    )

    def __str__(self):
        FULL_LABELS = {
            'di:viewList': 'View intervention requests',
            'di:viewDetail': 'View intervention request details',
            'di:create': 'Create an intervention request',
            'di:editCreated': 'Edit own intervention requests',
            'di:editAll': 'Edit all intervention requests',
            'di:delete': 'Delete an intervention request',
            'di:accept': 'Accept an intervention request',
            'di:refuse': 'Reject an intervention request',
            'di:transform': 'Convert an intervention request into a work order',
            'bt:viewList': 'View work orders',
            'bt:viewDetail': 'View work order details',
            'bt:create': 'Create a work order',
            'bt:editAll': 'Edit all work orders',
            'bt:editAssigned': 'Edit assigned work orders',
            'bt:delete': 'Delete a work order',
            'bt:start': 'Start a work order',
            'bt:end': 'Close a work order',
            'bt:refuse': 'Reject a work order',
            'bt:refuseClosure': 'Reject work order closure',
            'bt:acceptClosure': 'Accept work order closure',
            'bt:acceptConsumableRequest': 'Approve a consumable request',
            'eq:viewList': 'View equipment',
            'eq:viewDetail': 'View equipment details',
            'eq:create': 'Create equipment',
            'eq:edit': 'Edit equipment',
            'eq:delete': 'Delete equipment',
            'cp:viewList': 'View counters',
            'cp:viewDetail': 'View counter details',
            'cp:create': 'Create a counter',
            'cp:edit': 'Edit a counter',
            'cp:delete': 'Delete a counter',
            'mp:viewList': 'View preventive maintenance',
            'mp:viewDetail': 'View preventive maintenance details',
            'mp:create': 'Create preventive maintenance',
            'mp:edit': 'Edit preventive maintenance',
            'mp:delete': 'Delete preventive maintenance',
            'stock:view': 'View stock',
            'cons:viewDetail': 'View consumable details',
            'cons:create': 'Create a consumable',
            'cons:edit': 'Edit a consumable',
            'cons:delete': 'Delete a consumable',
            'mag:viewList': 'View warehouses',
            'mag:viewDetail': 'View warehouse details',
            'mag:create': 'Create a warehouse',
            'mag:edit': 'Edit a warehouse',
            'mag:delete': 'Delete a warehouse',
            'user:viewList': 'View users',
            'user:viewDetail': 'View user details',
            'user:create': 'Create a user',
            'user:edit': 'Edit a user',
            'user:disable': 'Disable a user',
            'user:enable': 'Enable a user',
            'user:delete': 'Delete a user',
            'role:viewList': 'View roles',
            'role:viewDetail': 'View role details',
            'role:create': 'Create a role',
            'role:edit': 'Edit a role',
            'role:delete': 'Delete a role',
            'loc:viewList': 'View locations',
            'loc:viewDetail': 'View location details',
            'loc:create': 'Create a location',
            'loc:edit': 'Edit a location',
            'loc:delete': 'Delete a location',
            'sup:viewList': 'View suppliers',
            'sup:viewDetail': 'View supplier details',
            'sup:create': 'Create a supplier',
            'sup:edit': 'Edit a supplier',
            'sup:delete': 'Delete a supplier',
            'man:viewList': 'View manufacturers',
            'man:viewDetail': 'View manufacturer details',
            'man:create': 'Create a manufacturer',
            'man:edit': 'Edit a manufacturer',
            'man:delete': 'Delete a manufacturer',
            'eqmod:viewList': 'View equipment models',
            'eqmod:viewDetail': 'View equipment model details',
            'eqmod:create': 'Create an equipment model',
            'eqmod:edit': 'Edit an equipment model',
            'eqmod:delete': 'Delete an equipment model',
            'menu:view': 'Access the navigation menu',
            'menu:dataManagement': 'Access the Data Management menu',
            'dash:display.bt': 'Display work orders on the dashboard',
            'dash:display.btAssigned': 'Display assigned work orders on the dashboard',
            'dash:display.di': 'Display intervention requests on the dashboard',
            'dash:display.diCreated': 'Display own intervention requests on the dashboard',
            'dash:display.eq': 'Display equipment on the dashboard',
            'dash:display.mag': 'Display warehouses on the dashboard',
            'dash:display.vertical': 'Display the dashboard in vertical mode',
            'dash:stats.bt': 'View own work order statistics',
            'dash:stats.di': 'View own intervention request statistics',
            'dash:stats.full': 'View all statistics',
        }
        return f"{self.id} - {self.nomPermission} - {FULL_LABELS.get(self.nomPermission, self.nomPermission)}"
    
    class Meta:
        db_table = 'gimao_permission'
        verbose_name = 'Permission'
        verbose_name_plural = 'Permissions'


class RolePermission(models.Model):
    """
    Modèle intermédiaire pour lier les rôles aux permissions < autoriser >.
    """
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
        help_text="Role to which the permission is assigned"
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_roles",
        help_text="Permission assigned to the role"
    )

    def __str__(self):
        return f"{self.id} - {self.role.nomRole} - {self.permission.nomPermission}"
    
    class Meta:
        db_table = 'gimao_role_permission'
        verbose_name = 'Role-Permission'
        verbose_name_plural = 'Role-Permissions'
        unique_together = ('role', 'permission')

    
#  utilisateur permission

class UtilisateurPermission(models.Model):
    """
    Représente une permission spécifique attribuée à un rôle ou un utilisateur.

    Convention de nommage : <module>:<action>
    
    Modules disponibles :
        di      Demande d'Intervention
        bt      Bon de Travail
        eq      Équipement
        cp      Compteur
        mp      Maintenance Préventive
        stock   Stock
        cons    Consommable
        mag     Magasin
        user    Utilisateur
        role    Rôle
        loc     Lieu
        sup     Fournisseur (Supplier)
        man     Fabricant (Manufacturer)
        eqmod   Modèle d'équipement
        export  Export global
        menu    Accès au menu
        dash    Dashboard

    Actions disponibles :
        viewList        Voir la liste
        viewDetail      Voir le détail
        create          Créer
        edit            Modifier
        editAll         Modifier tous les enregistrements
        editCreated     Modifier ses propres enregistrements
        editAssigned    Modifier les enregistrements assignés
        delete          Supprimer
        export          Exporter
        accept          Accepter
        refuse          Refuser
        transform       Transformer en BT
        start           Démarrer
        end             Clôturer
        disable         Désactiver
        enable          Activer

    Exemples : di:create, bt:editAssigned, user:disable
    """
    
    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.CASCADE,
        related_name="permissions_personnalisees",
        help_text="User concerned"
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="utilisateur_permissions",
        help_text="Permission granted to the user"
    )

    def __str__(self):
        return f"{self.id} - {self.utilisateur.nomUtilisateur} - {self.permission.nomPermission}"

    class Meta:
        db_table = 'gimao_utilisateur_permission'
        verbose_name = 'User permission'
        verbose_name_plural = 'User permissions'
        unique_together = ('utilisateur', 'permission')
