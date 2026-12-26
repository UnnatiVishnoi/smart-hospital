from django.contrib import admin
from django.contrib import messages
from django.utils.crypto import get_random_string
from .models import Role, Utilisateur, Log, Permission, RolePermission, Module


class RolePermissionInline(admin.TabularInline):
    model = RolePermission
    extra = 1
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'permission':
            kwargs['queryset'] = Permission.objects.exclude(
                nomPermission__endswith=':export'
            ).exclude(nomPermission='export:view')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

class RoleAdmin(admin.ModelAdmin):
    list_display = ('nomRole',)
    search_fields = ('nomRole',)
    ordering = ('nomRole',)
    inlines = [RolePermissionInline]


class UtilisateurAdmin(admin.ModelAdmin):
    list_display = ('nomUtilisateur', 'prenom', 'nomFamille', 'email', 'role', 'actif', 'a_mot_de_passe', 'derniereConnexion')
    list_filter = ('actif', 'role', 'dateCreation')
    search_fields = ('nomUtilisateur', 'prenom', 'nomFamille', 'email')
    readonly_fields = ('dateCreation', 'derniereConnexion', 'a_mot_de_passe')
    ordering = ('nomFamille', 'prenom')
    list_select_related = ('role',)
    list_per_page = 25
    
    fieldsets = (
        ('Login Information', {
            'fields': ('nomUtilisateur', 'email', 'role')
        }),
        ('Personal Information', {
            'fields': ('prenom', 'nomFamille')
        }),
        ('Account Status', {
            'fields': ('actif', 'a_mot_de_passe', 'derniereConnexion', 'dateCreation')
        }),
    )
    
    add_fieldsets = (
        ('Login Information', {
            'fields': ('nomUtilisateur', 'email', 'role')
        }),
        ('Personal Information', {
            'fields': ('prenom', 'nomFamille')
        }),
        ('Account Status', {
            'fields': ('actif',)
        }),
    )
    
    def a_mot_de_passe(self, obj):
        """Indique si l'utilisateur a défini un mot de passe"""
        return obj.has_usable_password()
    a_mot_de_passe.boolean = True
    a_mot_de_passe.short_description = 'Password set'
    
    def save_model(self, request, obj, form, change):
        """
        Surcharge pour créer des utilisateurs SANS mot de passe.
        L'utilisateur devra le définir à sa première connexion.
        """
        if not change:  # Si c'est une création
            # Ne définit PAS de mot de passe, laisse à None
            obj.motDePasse = None
            
            # Sauvegarde l'utilisateur
            super().save_model(request, obj, form, change)
            
            # Message d'information
            messages.success(
                request,
                f"User '{obj.nomUtilisateur}' created successfully! "
                f"The user will need to set their password on first login."
            )
        else:
            # Si c'est une modification, sauvegarde normalement
            super().save_model(request, obj, form, change)
    
    def get_fieldsets(self, request, obj=None):
        """
        Retourne des fieldsets différents pour la création et la modification
        """
        if not obj:  # Si c'est une création
            return self.add_fieldsets
        return super().get_fieldsets(request, obj)


class LogAdmin(admin.ModelAdmin):
    list_display = ('type', 'nomTable', 'date', 'utilisateur')
    list_filter = ('type', 'nomTable')
    search_fields = ('type', 'nomTable', 'utilisateur__nomUtilisateur')
    readonly_fields = ('type', 'nomTable', 'idCible', 'champsModifies', 'date', 'utilisateur')
    ordering = ('-date',)
    date_hierarchy = 'date'
    list_per_page = 25
    list_select_related = ('utilisateur',)
    # Le COUNT(*) sur une grande table de logs est coûteux : on le désactive
    show_full_result_count = False
    
    def has_add_permission(self, request):
        """Les logs ne peuvent pas être créés manuellement"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """Les logs ne peuvent pas être modifiés"""
        return False
    
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('code', 'nom')
    search_fields = ('code', 'nom')
    ordering = ('nom',)


class PermissionAdmin(admin.ModelAdmin):
    list_display = ('get_label', 'nomPermission', 'module', 'description')
    search_fields = ('nomPermission',)
    list_filter = ('module',)
    ordering = ('module__nom', 'nomPermission')

    list_select_related = ('module',)

    def get_queryset(self, request):
        return super().get_queryset(request).exclude(nomPermission__endswith=':export').exclude(nomPermission='export:view')

    def get_label(self, obj):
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
        return FULL_LABELS.get(obj.nomPermission, obj.nomPermission)
    get_label.short_description = 'Readable label'

class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ('role', 'permission')
    list_filter = ('role',)
    search_fields = ('role__nomRole', 'permission__nomPermission')
    ordering = ('role', 'permission')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'permission':
            kwargs['queryset'] = Permission.objects.exclude(nomPermission__endswith=':export').exclude(nomPermission='export:view')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(Module, ModuleAdmin)
admin.site.register(Role, RoleAdmin)
admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(Log, LogAdmin)
admin.site.register(Permission, PermissionAdmin)
admin.site.register(RolePermission, RolePermissionAdmin)