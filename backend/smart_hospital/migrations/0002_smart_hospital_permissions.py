"""Add SmartHospital permissions and grant them to existing roles (idempotent)."""
from django.db import migrations

from tasks.perms_data import perms, perms_map


def add_smart_hospital_permissions(apps, schema_editor):
    Module = apps.get_model('utilisateur', 'Module')
    Permission = apps.get_model('utilisateur', 'Permission')
    Role = apps.get_model('utilisateur', 'Role')
    RolePermission = apps.get_model('utilisateur', 'RolePermission')

    module, _ = Module.objects.get_or_create(code='sh', defaults={'nom': 'SmartHospital Intelligence'})

    sh_codes = [code for code in perms if code.startswith('sh:')]
    parent_by_code = {}
    for code in sh_codes:
        description, perm_type, parent_code = perms[code]
        perm, _ = Permission.objects.get_or_create(
            nomPermission=code,
            defaults={'description': description, 'type': perm_type, 'module': module},
        )
        parent_by_code[code] = parent_code

    for code, parent_code in parent_by_code.items():
        if parent_code:
            perm = Permission.objects.get(nomPermission=code)
            parent = Permission.objects.filter(nomPermission=parent_code).first()
            if parent and perm.parent_id != parent.id:
                perm.parent = parent
                perm.save(update_fields=['parent'])

    for role_name, codes in perms_map.items():
        role = Role.objects.filter(nomRole=role_name).first()
        if role is None:
            continue
        for code in codes:
            if not code.startswith('sh:'):
                continue
            perm = Permission.objects.filter(nomPermission=code).first()
            if perm:
                RolePermission.objects.get_or_create(role=role, permission=perm)


def remove_smart_hospital_permissions(apps, schema_editor):
    Permission = apps.get_model('utilisateur', 'Permission')
    Module = apps.get_model('utilisateur', 'Module')
    Permission.objects.filter(nomPermission__startswith='sh:').delete()
    Module.objects.filter(code='sh').delete()


class Migration(migrations.Migration):
    dependencies = [
        ('smart_hospital', '0001_initial'),
        ('utilisateur', '0010_alter_role_options_alter_rolepermission_options_and_more'),
        ('tasks', '0001_initial_data'),
    ]

    operations = [
        migrations.RunPython(add_smart_hospital_permissions, remove_smart_hospital_permissions),
    ]
