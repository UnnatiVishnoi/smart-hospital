<template>
  <div class="sh-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Access control</div>
        <h1 class="sh-title">Role Management</h1>
        <p class="sh-subtitle">Define roles and assign permissions across the platform.</p>
      </div>
      <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateDialog">
        New Role
      </v-btn>
    </div>

    <!-- Loading -->
    <v-alert v-if="loading" type="info" variant="tonal" class="mb-4">
      <v-progress-circular indeterminate size="20" class="mr-2" />
      Loading...
    </v-alert>

    <!-- Error -->
    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4" closable
      @click:close="errorMessage = ''">
      {{ errorMessage }}
    </v-alert>

    <!-- Success -->
    <v-alert v-if="successMessage" type="success" variant="tonal" class="mb-4" closable
      @click:close="successMessage = ''">
      {{ successMessage }}
    </v-alert>

    <!-- Role cards -->
    <v-row v-if="roles.length > 0">
      <v-col v-for="role in roles" :key="role.id" cols="12" md="6" lg="4">
        <v-card class="pa-5 d-flex flex-column role-card" style="min-height: 210px;">
          <div class="d-flex align-center justify-space-between ga-2">
            <span class="sh-section-title" style="font-size: 1rem;">{{ role.nomRole }}</span>
            <span v-if="role.estDefaut" class="sh-badge sh-badge--info">Default</span>
          </div>

          <div class="mt-2">
            <span class="sh-badge sh-badge--neutral sh-numeric">
              {{ role.permissions?.length || 0 }} permission(s)
            </span>
          </div>

          <div class="d-flex flex-wrap ga-2 mt-3 role-modules">
            <span v-for="module in getModules(role.permissions)" :key="module" class="sh-badge sh-badge--info">
              {{ module }}
            </span>
          </div>
          <span v-if="getModules(role.permissions).length > 1" class="sh-role-more" @click="openEditDialog(role)">
            See more
          </span>

          <v-spacer />
          <div class="d-flex flex-wrap align-center justify-end ga-1 mt-4 pt-3 border-t-sh">
            <v-btn size="small" variant="text" color="primary" prepend-icon="mdi-pencil"
              @click="openEditDialog(role)">
              Edit
            </v-btn>
            <v-btn size="small" variant="text" color="secondary" prepend-icon="mdi-content-copy"
              @click="dupliquerRole(role)">
              Duplicate
            </v-btn>
            <v-btn v-if="!role.estDefaut" size="small" variant="text" color="error"
              prepend-icon="mdi-delete" @click="confirmDelete(role)">
              Delete
            </v-btn>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Empty state -->
    <div v-else-if="!loading" class="sh-empty">
      <div class="sh-empty-icon"><v-icon icon="mdi-shield-off-outline" size="24" /></div>
      <div class="sh-section-title">No roles found</div>
      <p class="sh-subtitle">Create a role to start assigning permissions.</p>
    </div>

    <!-- Create / edit dialog -->
    <v-dialog v-model="dialog" max-width="800" persistent scrollable>
      <v-card class="d-flex flex-column" style="max-height: 90vh;">
        <v-card-title class="pa-5 pb-3">
          <div>
            <div class="sh-eyebrow mb-0">Access control</div>
            <span class="sh-section-title" style="font-size: 1.1rem;">
              {{ isEdit ? 'Edit Role' : 'Create Role' }}
            </span>
          </div>
        </v-card-title>

        <v-divider />

        <v-card-text class="pa-5">
          <!-- Name -->
          <v-sheet class="pa-4 mb-4">
            <div class="sh-section-title mb-3">Information</div>
            <v-row dense>
              <v-col cols="12" md="8">
                <v-text-field v-model="form.nomRole" label="Role Name" placeholder="Technician, Supervisor..."
                  variant="outlined" density="comfortable" color="primary" :error-messages="formErrors.nomRole" />
              </v-col>
            </v-row>
          </v-sheet>

          <!-- Permissions -->
          <v-sheet class="pa-4">
            <div class="d-flex align-center justify-space-between mb-3">
              <div class="sh-section-title">Permissions</div>
              <span class="sh-badge sh-badge--info sh-numeric">
                {{ form.permissions_ids.length }} selected
              </span>
            </div>

            <PermissionSelector
              ref="permissionSelectorRef"
              v-model="form.permissions_ids"
              :all-permissions="allPermissions"
            />
          </v-sheet>

          <v-alert v-if="dialogError" type="error" variant="tonal" class="mt-3">
            {{ dialogError }}
          </v-alert>
        </v-card-text>

        <v-divider />

        <v-card-actions class="pa-4 flex-wrap justify-end ga-2">
          <v-btn variant="outlined" @click="closeDialog">Cancel</v-btn>
          <v-btn v-if="isEdit" variant="outlined" :loading="saving"
            prepend-icon="mdi-content-save-plus" @click="saveAsNewRole">
            Save as New Role
          </v-btn>
          <v-btn color="primary" :loading="saving" @click="saveRole">
            {{ isEdit ? 'Save' : 'Create' }}
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Delete dialog -->
    <v-dialog v-model="deleteDialog" max-width="400">
      <v-card>
        <v-card-title class="pa-5 pb-2"><span class="sh-section-title">Delete Role</span></v-card-title>
        <v-card-text class="pa-5 pt-2">
          Are you sure you want to delete the role <strong>{{ roleToDelete?.nomRole }}</strong>?
          This action cannot be undone.
        </v-card-text>
        <v-card-actions class="pa-4 pt-0 justify-end ga-2">
          <v-btn variant="outlined" @click="deleteDialog = false">Cancel</v-btn>
          <v-btn color="error" :loading="deleting" @click="deleteRole">Delete</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<style scoped>
.role-card { transition: border-color 150ms ease, box-shadow 150ms ease; }
.role-card:hover { border-color: var(--sh-border-strong) !important; box-shadow: var(--sh-shadow-md) !important; }
.role-modules { max-height: 62px; overflow: hidden; }
.sh-role-more { font-size: 0.75rem; font-weight: 600; color: var(--sh-primary); cursor: pointer; margin-top: 8px; }
.sh-role-more:hover { text-decoration: underline; }
.border-t-sh { border-top: 1px solid var(--sh-border); }
</style>

<script setup>
import { ref, onMounted } from 'vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'
import PermissionSelector from '@/components/PermissionSelector.vue'

const api = useApi(API_BASE_URL)

// ==================== ÉTAT ====================
const roles = ref([])
const allPermissions = ref([])
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

// Dialog création/édition
const dialog = ref(false)
const isEdit = ref(false)
const saving = ref(false)
const dialogError = ref('')
const editingRoleId = ref(null)
const permissionSelectorRef = ref(null)

const form = ref({
  nomRole: '',
  permissions_ids: []
})

const formErrors = ref({
  nomRole: '',
})

// Dialog suppression
const deleteDialog = ref(false)
const deleting = ref(false)
const roleToDelete = ref(null)

// ==================== CHARGEMENT ====================
const fetchData = async () => {
  loading.value = true
  try {
    const [rolesRes, permsRes] = await Promise.all([
      api.get('roles/'),
      api.get('permissions/')
    ])
    roles.value = Array.isArray(rolesRes) ? rolesRes : []
    allPermissions.value = Array.isArray(permsRes) ? permsRes : []
  } catch (e) {
    errorMessage.value = 'Error loading data.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)

// ==================== MODULES (affichage cartes) ====================

// Retourne les modules uniques d'une liste de permissions
const getModules = (permissions) => {
  if (!permissions) return []
  return [...new Set(permissions.map(p => p.module?.code ?? p.nomPermission.split(':')[0]))]
}

// ==================== DIALOG ====================
const resetForm = () => {
  form.value = { nomRole: '', permissions_ids: [] }
  formErrors.value = { nomRole: '' }
  dialogError.value = ''
}

const openCreateDialog = () => {
  resetForm()
  isEdit.value = false
  editingRoleId.value = null
  dialog.value = true
}

const openEditDialog = (role) => {
  resetForm()
  isEdit.value = true
  editingRoleId.value = role.id
  form.value = {
    nomRole: role.nomRole,
    permissions_ids: (role.permissions || []).map(p => p.id)
  }

  dialog.value = true
  // applyHierarchy via le composant enfant (nextTick pour attendre le rendu)
  setTimeout(() => permissionSelectorRef.value?.applyHierarchy(), 0)
}

const closeDialog = () => {
  dialog.value = false
  resetForm()
}

// ==================== SAUVEGARDE ====================
const validateForm = () => {
  let valid = true
  formErrors.value = { nomRole: '' }

  if (!form.value.nomRole.trim()) {
    formErrors.value.nomRole = 'Role name is required.'
    valid = false
  }
  return valid
}

const saveRole = async () => {
  if (!validateForm()) return

  saving.value = true
  dialogError.value = ''

  try {
    const payload = {
      nomRole: form.value.nomRole.trim(),
      rang: form.value.rang,
      permissions_ids: form.value.permissions_ids
    }

    if (isEdit.value) {
      await api.put(`roles/${editingRoleId.value}/`, payload)
      successMessage.value = 'Role updated successfully.'
      setTimeout(() => { successMessage.value = '' }, 4000)

    } else {
      await api.post('roles/', payload)
      successMessage.value = 'Role created successfully.'
      setTimeout(() => { successMessage.value = '' }, 4000)

    }

    closeDialog()
    await fetchData()
  } catch (e) {
    dialogError.value = isEdit.value
      ? 'Error updating role.'
      : 'Error creating role.'
  } finally {
    saving.value = false
  }
}

// ==================== SUPPRESSION ====================
const saveAsNewRole = async () => {
  if (!validateForm()) return
  saving.value = true
  dialogError.value = ''
  try {
    const nouveauNom = prompt('Name of the new role:', `Copy of ${form.value.nomRole}`)
    if (!nouveauNom || !nouveauNom.trim()) {
      saving.value = false
      return
    }
    const payload = {
      nomRole: nouveauNom.trim(),
      permissions_ids: form.value.permissions_ids
    }
    await api.post('roles/', payload)
    successMessage.value = `Role "${nouveauNom}" created successfully.`
    setTimeout(() => { successMessage.value = '' }, 4000)
    closeDialog()
    await fetchData()
  } catch (e) {
    dialogError.value = 'Error creating new role.'
  } finally {
    saving.value = false
  }
}

const confirmDelete = (role) => {
  roleToDelete.value = role
  deleteDialog.value = true
}


const deleteRole = async () => {
  if (!roleToDelete.value) return

  deleting.value = true
  try {
    await api.remove(`roles/${roleToDelete.value.id}/`)
    successMessage.value = `Role "${roleToDelete.value.nomRole}" deleted.`
    setTimeout(() => { successMessage.value = '' }, 4000)
    deleteDialog.value = false
    await fetchData()
  } catch (e) {
    errorMessage.value = 'Error deleting role. It may still be assigned to users.'
    deleteDialog.value = false
  } finally {
    deleting.value = false
  }
}

const dupliquerRole = async (role) => {
  try {
    const nouveau = await api.post(`roles/${role.id}/dupliquer/`, {
      nomRole: `Copy of ${role.nomRole}`
    })
    successMessage.value = `Role "${nouveau.nomRole}" created successfully.`
    setTimeout(() => { successMessage.value = '' }, 4000)
    await fetchData()
  } catch (e) {
    errorMessage.value = 'Error duplicating role.'
  }
}

</script>
