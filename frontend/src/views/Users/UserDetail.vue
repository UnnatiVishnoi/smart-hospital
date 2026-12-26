<template>
  <div class="sh-page sh-detail-page">
    <div class="sh-eyebrow mb-4">Access control</div>

    <BaseDetailView
      :data="userData"
      :loading="isLoading"
      :error-message="errorMessage"
      :success-message="successMessage"
      :title="'User Detail'"
      subtitle="Account information, role, and permissions."
      title-class="sh-title"
      subtitle-class="sh-subtitle"
      :auto-display="false"
      :show-edit-button="false"
      :show-delete-button="false"
      @clear-error="errorMessage = ''"
      @clear-success="successMessage = ''"
    >
      <template #default="{ data }">
        <div v-if="data">
          <div class="d-flex align-center ga-4 mb-6">
            <v-avatar size="72" class="sh-user-avatar">
              <v-img v-if="data.photoProfil" :src="profilePhotoUrl" cover />
              <v-icon v-else icon="mdi-account" size="34" />
            </v-avatar>
            <div>
              <div class="sh-title" style="font-size: 1.2rem;">{{ fullName || '-' }}</div>
              <div class="sh-subtitle mt-1">{{ data.nomUtilisateur || '-' }}</div>
            </div>
          </div>

          <!-- General information -->
          <div class="sh-section-title py-2">General Information</div>
          <v-divider />
          <div class="sh-detail-list">
            <div class="sh-detail-row">
              <span class="sh-detail-label">Full Name</span>
              <span class="sh-detail-value">{{ fullName || '-' }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Username</span>
              <span class="sh-detail-value">{{ data.nomUtilisateur || '-' }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Email</span>
              <span class="sh-detail-value">{{ data.email || '-' }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Role</span>
              <span class="sh-badge sh-badge--info">{{ data.role?.nomRole || '-' }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Active</span>
              <span class="sh-badge" :class="data.actif ? 'sh-badge--success' : 'sh-badge--danger'">
                <span class="sh-dot" style="background: currentColor;" />
                {{ data.actif ? 'Yes' : 'No' }}
              </span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Last Login</span>
              <span class="sh-detail-value sh-numeric">{{ formatDateTime(data.derniereConnexion) }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Creation Date</span>
              <span class="sh-detail-value sh-numeric">{{ formatDateTime(data.dateCreation) }}</span>
            </div>
          </div>

          <!-- Permissions -->
          <div class="d-flex align-center justify-space-between flex-wrap ga-2 mt-6 mb-3">
            <div class="sh-section-title">Permissions</div>
            <v-btn
              v-if="canEditUser"
              size="small"
              variant="tonal"
              color="primary"
              prepend-icon="mdi-shield-edit"
              @click="goToPermissions"
            >
              Manage Permissions
            </v-btn>
          </div>
          <div class="d-flex align-center flex-wrap ga-2">
            <span v-if="data.a_permissions_personnalisees" class="sh-badge sh-badge--warning">
              Custom Permissions
            </span>
            <span v-else class="sh-badge sh-badge--info">Role Permissions</span>
            <span class="sh-subtitle" style="margin: 0;">
              {{ data.permissions_names?.length || 0 }} permission(s)
            </span>
          </div>
        </div>

        <div v-else class="sh-empty">
          <div class="sh-empty-icon"><v-icon icon="mdi-account-off" size="24" /></div>
          <div class="sh-section-title">No data available</div>
          <p class="sh-subtitle">No data available for this user.</p>
        </div>
      </template>
    </BaseDetailView>

    <!-- Floating edit action -->
    <v-btn
      color="primary"
      size="large"
      icon
      class="floating-edit-button"
      elevation="4"
      @click="editUser"
      v-if="canEditUser"
    >
      <v-icon size="large">mdi-pencil</v-icon>
      <v-tooltip activator="parent" location="left">
        Edit User
      </v-tooltip>
    </v-btn>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStore } from 'vuex';
import BaseDetailView from '@/components/common/BaseDetailView.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL, MEDIA_BASE_URL, BASE_URL } from '@/utils/constants.js';

const route = useRoute();
const router = useRouter();
const store = useStore();
const userId = computed(() => route.params.id);

const userData = ref(null);
const isLoading = ref(true);
const errorMessage = ref('');
const successMessage = ref('');

const api = useApi(API_BASE_URL);

const canEditUser = computed(() => {
        return store.getters.hasPermission('user:edit') || userData.value?.id === store.getters.currentUser.id;
});

const fullName = computed(() => {
        const prenom = userData.value?.prenom ?? '';
        const nomFamille = userData.value?.nomFamille ?? '';
        return `${prenom} ${nomFamille}`.trim();
});

const profilePhotoUrl = computed(() => {
        const path = userData.value?.photoProfil;
        if (!path) return '';
        return `${BASE_URL}${MEDIA_BASE_URL}${path}`;
});

const formatDateTime = (value) => {
        if (!value) return '-';
        const date = new Date(value);
        if (Number.isNaN(date.getTime())) return String(value);
        return new Intl.DateTimeFormat('en-US', {
                dateStyle: 'short',
                timeStyle: 'short',
        }).format(date);
};

const loadUserData = async () => {
        isLoading.value = true;
        errorMessage.value = '';

        if (!userId.value) {
                errorMessage.value = "Cannot display user: missing id in URL.";
                userData.value = null;
                isLoading.value = false;
                return;
        }

        try {
                userData.value = await api.get(`utilisateurs/${userId.value}/`);
        } catch (error) {
                console.error('Error loading user data:', error);
                errorMessage.value = "Error loading user.";
                userData.value = null;
        } finally {
                isLoading.value = false;
        }
};

watch(userId, () => {
        loadUserData();
}, { immediate: true });

const editUser = () => {
        if (!userId.value) {
                errorMessage.value = "Cannot edit user: missing id in URL.";
                return;
        }
        router.push({ name: 'EditUser', params: { id: userId.value } });
};

const goToPermissions = () => {
        router.push({ name: 'UserPermissions', params: { id: userId.value } });
};
</script>

<style scoped>
.sh-detail-page { max-width: 1040px; }
.floating-edit-button {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 1000;
}
.sh-user-avatar { background: var(--sh-primary-soft) !important; color: var(--sh-primary) !important; }
.sh-detail-list { display: flex; flex-direction: column; }
.sh-detail-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 13px 0;
  border-bottom: 1px solid var(--sh-border);
}
.sh-detail-row:last-child { border-bottom: none; }
.sh-detail-label { font-size: 0.75rem; font-weight: 600; color: var(--sh-text-muted); }
.sh-detail-value { font-size: 0.9rem; font-weight: 600; color: var(--sh-text); text-align: right; }
</style>
