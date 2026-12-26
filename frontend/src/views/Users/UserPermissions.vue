<template>
  <div class="sh-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Access control</div>
        <h1 class="sh-title">User Permissions</h1>
        <p v-if="utilisateur" class="sh-subtitle">
          {{ utilisateur.prenom }} {{ utilisateur.nomFamille }}
          <span class="sh-badge sh-badge--info ml-1">{{ utilisateur.role?.nomRole }}</span>
          <span v-if="utilisateur.a_permissions_personnalisees" class="sh-badge sh-badge--warning ml-1">
            Custom Permissions
          </span>
        </p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left"
        @click="$router.push({ name: 'UserDetail', params: { id: userId } })">
        Back
      </v-btn>
    </div>

    <!-- Loading -->
    <v-alert v-if="loading" type="info" variant="tonal" class="mb-4">
      <v-progress-circular indeterminate size="20" class="mr-2" />
      Loading...
    </v-alert>

    <!-- Global error -->
    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-4" closable
      @click:close="errorMessage = ''">
      {{ errorMessage }}
    </v-alert>

    <!-- Success -->
    <v-alert v-if="successMessage" type="success" variant="tonal" class="mb-4" closable
      @click:close="successMessage = ''">
      {{ successMessage }}
    </v-alert>

    <template v-if="!loading && utilisateur">
      <!-- Permission source summary -->
      <v-card class="pa-5 mb-4">
        <div class="d-flex align-center justify-space-between flex-wrap ga-3">
          <div>
            <div class="sh-section-title mb-2">Current permission source</div>
            <div class="d-flex align-center flex-wrap ga-2">
              <span class="sh-badge" :class="utilisateur.a_permissions_personnalisees ? 'sh-badge--warning' : 'sh-badge--info'">
                {{ utilisateur.a_permissions_personnalisees ? 'Custom' : `Role: ${utilisateur.role?.nomRole}` }}
              </span>
              <span class="sh-subtitle sh-numeric" style="margin: 0;">
                {{ selectedIds.length }} permission(s) selected out of {{ allPermissions.length }}
              </span>
            </div>
          </div>
          <div class="d-flex ga-2 flex-wrap">
            <v-btn variant="outlined" size="small" prepend-icon="mdi-content-copy"
              @click="copyFromRole">
              Copy from Role
            </v-btn>
            <v-btn color="primary" size="small" prepend-icon="mdi-content-save" :loading="saving"
              @click="savePermissions">
              Save
            </v-btn>
          </div>
        </div>
      </v-card>

      <!-- Permissions grouped by module -->
      <PermissionSelector
        ref="permissionSelectorRef"
        v-model="selectedIds"
        :all-permissions="allPermissions"
      />
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'
import PermissionSelector from '@/components/PermissionSelector.vue'

const props = defineProps({
  id: {
    type: [String, Number],
    required: true
  }
})

const api = useApi(API_BASE_URL)

// ==================== ÉTAT ====================
const userId = computed(() => props.id)
const utilisateur = ref(null)
const allPermissions = ref([])
const selectedIds = ref([])
const loading = ref(false)
const saving = ref(false)
const resetting = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const permissionSelectorRef = ref(null)

// ==================== CHARGEMENT ====================
const fetchData = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const [userRes, permsRes, userPermsRes] = await Promise.all([
      api.get(`utilisateurs/${userId.value}/`),
      api.get('permissions/'),
      api.get(`utilisateurs/${userId.value}/permissions/`)
    ])

    utilisateur.value = userRes
    console.log('userRes:', JSON.stringify(userRes))
    allPermissions.value = Array.isArray(permsRes) ? permsRes : []
    selectedIds.value = (userPermsRes.permissions || []).map(p => p.id)

    setTimeout(() => permissionSelectorRef.value?.applyHierarchy(), 0)
  } catch (e) {
    errorMessage.value = 'Error loading data.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)

// ==================== ACTIONS ====================

// Copier les permissions du rôle dans la sélection courante
const copyFromRole = () => {
  if (utilisateur.value?.role?.permissions) {
    selectedIds.value = utilisateur.value.role.permissions.map(p => p.id)
    successMessage.value = 'Permissions copied from role. Don\'t forget to save.'
  }
}

// Enregistrer les permissions personnalisées
const savePermissions = async () => {
  saving.value = true
  errorMessage.value = ''
  successMessage.value = ''

  const menuViewPerm = allPermissions.value.find(p => p.nomPermission === 'menu:view')
  if (menuViewPerm && !selectedIds.value.includes(menuViewPerm.id)) {
    const continuer = confirm('Warning: the "Access navigation menu" permission is not checked. This user will not have access to the sidebar. Continue anyway?')
    if (!continuer) {
      saving.value = false
      return
    }
  }

  try {
    await api.post(`utilisateurs/${userId.value}/definir_permissions/`, {
      permissions_ids: selectedIds.value
    })
    successMessage.value = 'Permissions saved successfully.'
    await fetchData()
  } catch (e) {
    errorMessage.value = 'Error saving permissions.'
  } finally {
    saving.value = false
  }
}

// Réinitialiser aux permissions du rôle
const resetToRole = async () => {
  resetting.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    await api.post(`utilisateurs/${userId.value}/reinitialiser_permissions/`)
    successMessage.value = 'Permissions reset. The user now uses their role permissions.'
    await fetchData()
  } catch (e) {
    errorMessage.value = 'Error resetting permissions.'
  } finally {
    resetting.value = false
  }
}
</script>
