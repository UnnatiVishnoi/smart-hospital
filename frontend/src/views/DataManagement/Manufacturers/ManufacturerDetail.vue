<template>
  <div class="sh-page sh-detail-page">
    <div class="sh-eyebrow mb-4">Reference data</div>

    <BaseDetailView :data="manufacturerData" :loading="isLoading" :error-message="errorMessage"
      :title="'Manufacturer Detail'" subtitle="Contact information and address."
      title-class="sh-title" subtitle-class="sh-subtitle"
      :success-message="successMessage" :auto-display="false"
      :show-edit-button="false" @delete="handleDelete" @clear-error="errorMessage = ''"
      @clear-success="successMessage = ''">
      <template #default="{ data }">
        <v-row v-if="data" dense>
          <!-- General information -->
          <v-col cols="12">
            <div class="sh-section-title py-2">General Information</div>
            <v-divider />
          </v-col>

          <v-col cols="12" md="6">
            <div class="sh-detail-label">Name</div>
            <div class="sh-detail-value">{{ data.nom || '-' }}</div>
          </v-col>

          <v-col cols="12" md="6">
            <div class="sh-detail-label">Email</div>
            <div class="sh-detail-value">{{ data.email || '-' }}</div>
          </v-col>

          <v-col cols="12" md="6">
            <div class="sh-detail-label">Phone</div>
            <div class="sh-detail-value">{{ data.numTelephone || '-' }}</div>
          </v-col>

          <v-col cols="12" md="6">
            <div class="sh-detail-label">After-Sales Service</div>
            <div class="mt-1">
              <span class="sh-badge" :class="data.serviceApresVente ? 'sh-badge--success' : 'sh-badge--neutral'">
                <span class="sh-dot" style="background: currentColor;" />
                {{ data.serviceApresVente ? 'Yes' : 'No' }}
              </span>
            </div>
          </v-col>

          <!-- Address -->
          <v-col cols="12" class="mt-4">
            <div class="sh-section-title py-2">Address</div>
            <v-divider />
          </v-col>

          <template v-if="data.adresse">
            <v-col cols="12" md="6">
              <div class="sh-detail-label">Street</div>
              <div class="sh-detail-value">{{ data.adresse.numero }} {{ data.adresse.rue }}</div>
            </v-col>

            <v-col cols="12" md="6">
              <div class="sh-detail-label">Additional Address</div>
              <div class="sh-detail-value">{{ data.adresse.complement || '-' }}</div>
            </v-col>

            <v-col cols="12" md="6">
              <div class="sh-detail-label">City</div>
              <div class="sh-detail-value">{{ data.adresse.ville }}</div>
            </v-col>

            <v-col cols="12" md="6">
              <div class="sh-detail-label">Postal Code</div>
              <div class="sh-detail-value sh-numeric">{{ data.adresse.code_postal }}</div>
            </v-col>

            <v-col cols="12" md="6">
              <div class="sh-detail-label">Country</div>
              <div class="sh-detail-value">{{ data.adresse.pays }}</div>
            </v-col>
          </template>

          <v-col v-else cols="12">
            <div class="sh-empty">
              <div class="sh-empty-icon"><v-icon icon="mdi-map-marker-off" size="24" /></div>
              <p class="sh-subtitle">No address provided</p>
            </div>
          </v-col>
        </v-row>

        <div v-else class="sh-empty">
          <div class="sh-empty-icon"><v-icon icon="mdi-factory" size="24" /></div>
          <div class="sh-section-title">No data available</div>
          <p class="sh-subtitle">No data available for this manufacturer.</p>
        </div>
      </template>
    </BaseDetailView>

    <!-- Floating edit action -->
    <v-btn color="primary" size="large" icon class="floating-edit-button" elevation="4" @click="editManufacturer" v-if="store.getters.hasPermission('man:edit')">
      <v-icon size="large">mdi-pencil</v-icon>
      <v-tooltip activator="parent" location="left">
        Edit Manufacturer
      </v-tooltip>
    </v-btn>
  </div>
</template>

<style scoped>
.sh-detail-page { max-width: 1040px; }
.sh-detail-label { font-size: 0.72rem; font-weight: 600; color: var(--sh-text-muted); }
.sh-detail-value { font-size: 0.9rem; font-weight: 600; color: var(--sh-text); margin-top: 4px; }
</style>

<script setup>

import { onMounted, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useStore } from 'vuex';
import BaseDetailView from '@/components/common/BaseDetailView.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants.js';

// Données
const route = useRoute();
const router = useRouter();
const store = useStore();
const manufacturerId = route.params.id;
const manufacturerData = ref(null);
const isLoading = ref(true);
const api = useApi(API_BASE_URL);


onMounted(async () => {
  loadManufacturerData();
});

const loadManufacturerData = async () => {
  isLoading.value = true;
  try {
    manufacturerData.value = await api.get(`fabricants/${manufacturerId}`);
  } catch (error) {
    console.error('Error loading manufacturer data:', error);
  } finally {
    isLoading.value = false;
  }
};

const editManufacturer = () => {
  router.push({
    name: 'EditManufacturer',
    params: { id: manufacturerId }
  });
};


</script>

<style scoped>
.floating-edit-button {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 1000;
}
</style>