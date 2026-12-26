<template>
  <v-container class="doc-page">

    <!-- UTILISATEURS -->
    <h4 class="mb-2">User Management</h4>
    <div class="text-body-2 mt-2 mb-4">
      As a GMAO Manager, you can create, view, and edit user accounts in the application.
      Open the list from the <strong>Users</strong> menu.
      <br /><br />

      <strong>User list:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li>The table displays all accounts: username, first name, last name, role, and status.</li>
        <li>Use the search bar to filter by name or role.</li>
      </ul>

      <ZoomImage v-if="listUtilisateursImg" :src="listUtilisateursImg" alt="User List" />

      <strong>Creating a user:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li>Click <strong>Add</strong> in the top right corner of the list.</li>

        <ZoomImage v-if="boutonAjouterImg" :src="boutonAjouterImg" alt="Add User Button" />

        <li>Enter the username, first name, last name, email address, and temporary password.</li>
        <li>Select the appropriate role: Opérateur prod, Technicien prod, Technicien maintenance, Magasinier, or Responsable GMAO.</li>
        <li>Submit: the user can now sign in with their credentials.</li>
      </ul>

      <ZoomImage v-if="creerUtilisateurImg" :src="creerUtilisateurImg" alt="Creating a User" />

      <strong>Editing a user:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li>Click the edit icon on a user's row.</li>

        <ZoomImage v-if="boutonModifierImg" :src="boutonModifierImg" alt="Edit User Button" />

        <li>You can change their role, personal information, or reset their password.</li>
        <li>On first sign-in, the user chooses their own password. Afterwards, only the GMAO Manager can reset it from this interface.</li>
      </ul>

      <ZoomImage v-if="modifierUtilisateurImg" :src="modifierUtilisateurImg" alt="Editing a User" />
    </div>

    <!-- RÔLES -->
    <h4 class="mb-2 mt-4">Role Management</h4>
    <div class="text-body-2 mt-2 mb-4">
      Roles define each user's access permissions in SmartHospital.
      Open role management from the <strong>Roles</strong> menu.
      <br /><br />

      <ZoomImage v-if="rubriqueRoleImg" :src="rubriqueRoleImg" alt="Roles Section in the Menu" />

      <strong>The five available roles:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Opérateur prod</strong>: can create and track their own Intervention Requests.</li>
        <li><strong>Technicien prod</strong>: receives and carries out Work Orders, and views equipment and inventory.</li>
        <li><strong>Technicien maintenance</strong>: has the same permissions as Technicien prod, plus access to the maintenance calendar and to creating preventive maintenance plans.</li>
        <li><strong>Magasinier</strong>: manages inventory and warehouses, and approves consumable requests.</li>
        <li><strong>Responsable GMAO</strong>: full access to all application features.</li>
      </ul>

      <ZoomImage v-if="listeRolesImg" :src="listeRolesImg" alt="Role List" />

      <strong>Permissions by role:</strong>
      <br />
      Each role groups a set of specific permissions (view, create, edit, delete) for each module.
      Clicking on a role displays the details of its permissions.
      <br /><br />
      The five roles (Responsable GMAO, Technicien prod, Technicien maintenance, Magasinier, Opérateur prod) are default roles: they cannot be deleted, but you can edit their permissions or duplicate them to create new custom roles with more or fewer permissions.
    </div>

  </v-container>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";

const getImg = (name) => {
  try { return require(`@/assets/images/notices/admin/${name}`) } catch { return null }
}

const listUtilisateursImg    = getImg('liste-utilisateurs.png')
const boutonAjouterImg       = getImg('bouton-ajouter-utilisateur.png')
const creerUtilisateurImg    = getImg('creer-utilisateur.png')
const boutonModifierImg      = getImg('bouton-modfier-utilisateur.png')
const modifierUtilisateurImg = getImg('modifier-utilisateur.png')
const rubriqueRoleImg        = getImg('rubrique-role.png')
const listeRolesImg          = getImg('liste-roles.png')
</script>

<style scoped>
.doc-page { padding: 0; }
ul li { margin-bottom: 8px; }
</style>
