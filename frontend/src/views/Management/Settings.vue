<template>
  <v-container fluid class="sh-page pa-0" style="max-width: 860px;">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Workspace</div>
        <h1 class="sh-title">Settings</h1>
        <p class="sh-subtitle">Account profile, appearance and security preferences.</p>
      </div>
    </div>

    <v-card class="pa-5 mb-4">
      <div class="sh-section-title mb-1">Profile</div>
      <p class="text-caption text-medium-emphasis mb-4">Your signed-in identity and role.</p>
      <v-row dense>
        <v-col cols="12" sm="6"><div class="text-caption text-medium-emphasis">Username</div><div class="font-weight-medium">{{ user.nomUtilisateur }}</div></v-col>
        <v-col cols="12" sm="6"><div class="text-caption text-medium-emphasis">Full name</div><div class="font-weight-medium">{{ user.prenom }} {{ user.nomFamille }}</div></v-col>
        <v-col cols="12" sm="6"><div class="text-caption text-medium-emphasis">Email</div><div class="font-weight-medium">{{ user.email }}</div></v-col>
        <v-col cols="12" sm="6"><div class="text-caption text-medium-emphasis">Role</div><div class="font-weight-medium">{{ user.role?.nomRole }}</div></v-col>
      </v-row>
    </v-card>

    <v-card class="pa-5 mb-4">
      <div class="sh-section-title mb-1">Appearance</div>
      <p class="text-caption text-medium-emphasis mb-3">Choose a light or dark workspace theme.</p>
      <v-btn variant="tonal" :prepend-icon="isDarkTheme ? 'mdi-weather-sunny' : 'mdi-weather-night'"
        @click="toggleTheme">
        Switch to {{ isDarkTheme ? 'light' : 'dark' }} mode
      </v-btn>
    </v-card>

    <v-card class="pa-5">
      <div class="sh-section-title mb-1">Change password</div>
      <p class="text-caption text-medium-emphasis mb-4">Use at least 8 characters with letters and numbers.</p>
      <v-row dense>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.ancien_motDePasse" label="Current password" type="password"
            variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.nouveau_motDePasse" label="New password" type="password"
            variant="outlined" density="comfortable" />
        </v-col>
        <v-col cols="12" md="4">
          <v-text-field v-model="form.nouveau_motDePasse_confirmation" label="Confirm new password" type="password"
            variant="outlined" density="comfortable" />
        </v-col>
      </v-row>
      <v-alert v-if="error" type="error" density="compact" class="mt-2">{{ error }}</v-alert>
      <v-alert v-if="success" type="success" density="compact" class="mt-2">{{ success }}</v-alert>
      <div class="d-flex justify-end mt-3">
        <v-btn color="primary" :loading="saving" :disabled="!form.nouveau_motDePasse" @click="savePassword">
          Update Password
        </v-btn>
      </div>
    </v-card>
  </v-container>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useStore } from 'vuex'
import vuetify from '@/plugins/vuetify'
import { toggleTheme } from '@/utils/theme'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const store = useStore()
const api = useApi(API_BASE_URL)
const user = computed(() => store.getters.currentUser || {})
const isDarkTheme = computed(() => vuetify.theme.global.current.value.dark)
const saving = ref(false)
const error = ref('')
const success = ref('')
const form = reactive({ ancien_motDePasse: '', nouveau_motDePasse: '', nouveau_motDePasse_confirmation: '' })

async function savePassword() {
  error.value = ''
  success.value = ''
  if (form.nouveau_motDePasse !== form.nouveau_motDePasse_confirmation) {
    error.value = 'Passwords do not match'
    return
  }
  saving.value = true
  try {
    const res = await api.post(`utilisateurs/${user.value.id}/changer_mot_de_passe/`, { ...form })
    success.value = res.message || 'Password updated successfully'
    form.ancien_motDePasse = ''
    form.nouveau_motDePasse = ''
    form.nouveau_motDePasse_confirmation = ''
  } catch (err) {
    const d = err?.response?.data
    error.value = d?.detail || d?.nouveau_motDePasse?.[0] || 'Unable to update password'
  } finally { saving.value = false }
}
</script>
