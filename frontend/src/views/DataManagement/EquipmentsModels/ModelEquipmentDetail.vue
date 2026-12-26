<template>
  <div class="sh-page sh-detail-page">
    <div class="sh-eyebrow mb-4">Reference data</div>

    <BaseDetailView 
      :data="modelEquipment" 
      :loading="isLoading" 
      :error-message="errorMessage"
      :success-message="successMessage" 
      :title="'Equipment Model Detail'"
      subtitle="Model identification and manufacturer."
      title-class="sh-title" subtitle-class="sh-subtitle"
      :auto-display="false"
      :show-edit-button="false" 
      @delete="handleDelete" 
      @clear-error="errorMessage = ''"
      @clear-success="successMessage = ''">
      
      <template #default>
        <div v-if="modelEquipment">
          <div class="sh-section-title py-2">General Information</div>
          <v-divider />
          <div class="sh-detail-list">
            <div class="sh-detail-row">
              <span class="sh-detail-label">Equipment Model Name</span>
              <span class="sh-detail-value">{{ modelEquipment.nom || '-' }}</span>
            </div>
            <div class="sh-detail-row">
              <span class="sh-detail-label">Manufacturer</span>
              <span class="sh-badge sh-badge--info">{{ modelEquipment.fabricant?.nom || '-' }}</span>
            </div>
          </div>
        </div>

        <div v-else class="sh-empty">
          <div class="sh-empty-icon"><v-icon icon="mdi-cog" size="24" /></div>
          <div class="sh-section-title">{{ isLoading ? 'Loading...' : 'No data available' }}</div>
          <p v-if="!isLoading" class="sh-subtitle">The requested equipment model could not be loaded.</p>
        </div>
      </template>
    </BaseDetailView>

    <!-- Edit action -->
    <v-btn color="primary" size="large" icon class="floating-edit-button" elevation="4" @click="editModelEquipment" v-if="store.getters.hasPermission('eqmod:edit')">
      <v-icon size="large">mdi-pencil</v-icon>
      <v-tooltip activator="parent" location="left">
        Edit Equipment Model
      </v-tooltip>
    </v-btn>
  </div>
</template>

<style scoped>
.sh-detail-page { max-width: 960px; }
.sh-detail-list { display: flex; flex-direction: column; }
.sh-detail-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid var(--sh-border);
}
.sh-detail-row:last-child { border-bottom: none; }
.sh-detail-label { font-size: 0.75rem; font-weight: 600; color: var(--sh-text-muted); }
.sh-detail-value { font-size: 0.9rem; font-weight: 600; color: var(--sh-text); text-align: right; }
</style>

<script setup>
import { ref, onMounted } from 'vue';
import { useStore } from 'vuex';
import { useRoute, useRouter } from 'vue-router';
import { useApi } from '@/composables/useApi.js';
import { API_BASE_URL } from '@/utils/constants';
import BaseDetailView from '@/components/common/BaseDetailView.vue';

const route = useRoute();
const router = useRouter();
const api = useApi(API_BASE_URL);
const store = useStore();

const modelEquipment = ref(null);
const isLoading = ref(true);
const errorMessage = ref('');
const successMessage = ref('');

const loadModelEquipment = async () => {
  console.log('loadModelEquipment called!');
  isLoading.value = true;
  try {
    const id = route.params.id;
    console.log('Retrieved ID:', id);
    
    const response = await api.get(`modele-equipements/${id}/`);
    console.log('API response:', response);
    
    modelEquipment.value = response || null;
  } catch (error) {
    console.error('API error:', error);
    errorMessage.value = 'Error loading equipment model.';
    modelEquipment.value = null;
  } finally {
    isLoading.value = false;
  }
};

const handleDelete = () => {
  // Implémente ta logique de suppression
  console.log('Delete clicked');
};

onMounted(async () => {
  await loadModelEquipment();
});


const editModelEquipment = () => {
  const id = route.params.id;
  router.push({ name: 'EditModelEquipment', params: { id: id } });
};
</script>

<style scoped>
.detail-label {
  font-weight: 600;
  text-transform: uppercase;
  font-size: 0.875rem;
  color: #666;
  margin-bottom: 4px;
}

.detail-value {
  font-size: 1rem;
  color: #333;
  padding: 8px 0;
  border-bottom: 1px solid #e0e0e0;
}

.floating-edit-button {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 1000;
}
</style>
