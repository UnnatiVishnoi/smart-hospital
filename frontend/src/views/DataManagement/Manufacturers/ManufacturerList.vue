<template>
  <div class="sh-page">
    <div class="sh-eyebrow mb-4">Reference data</div>
    <BaseListView :title="title" :headers="TABLE_HEADERS.SUPPLIERS" :items="manufacturers" :loading="loading"
      :error-message="errorMessage" :show-search="true" :show-create-button="false"
      title-class="sh-title" subtitle-class="sh-subtitle" card-class="rounded-lg" fluid
      no-data-icon="mdi-package-variant-closed" @row-click="goToManufacturerDetail($event.id)"
      @clear-error="errorMessage = ''" :internal-search="true">

      <template #item.serviceApresVente="{ item }">
        <span class="sh-badge" :class="item.serviceApresVente ? 'sh-badge--success' : 'sh-badge--neutral'">
          <span class="sh-dot" style="background: currentColor;" />
          {{ item.serviceApresVente ? 'Yes' : 'No' }}
        </span>
      </template>

      <template #item.actions="{ item }" v-if="store.getters.hasPermission('man:viewDetail')">
        <v-btn icon size="small" variant="text" @click.stop="goToManufacturerDetail(item.id)">
          <v-icon>mdi-eye</v-icon>
        </v-btn>
      </template>
    </BaseListView>

    <!-- Floating create action -->
    <v-btn color="primary" size="large" icon class="floating-add-button" elevation="4" @click="goToManufacturerCreation" v-if="store.getters.hasPermission('man:create')">
      <v-icon size="large">mdi-plus</v-icon>
      <v-tooltip activator="parent" location="left">
        {{ createButtonText }}
      </v-tooltip>
    </v-btn>
  </div>
</template>


<script setup>
import BaseListView from '@/components/common/BaseListView.vue';
import { ref, onMounted } from 'vue';
import { useStore } from 'vuex';
import { useApi } from '@/composables/useApi.js';
import { API_BASE_URL, TABLE_HEADERS } from '@/utils/constants';
import { useRouter } from 'vue-router';

// Données 
const title = 'Manufacturer List';
const api = useApi(API_BASE_URL);
const manufacturers = ref([]);
const store = useStore();
const loading = ref(true);
const errorMessage = ref('');
const router = useRouter();
const createButtonText = 'Create New Manufacturer';


// Récup des données
onMounted(async () => {
  loadManufacturers();
})


const loadManufacturers = async () => {
  try {
    manufacturers.value = await api.get('fabricants/');
    loading.value = false;
  } catch (error) {
    errorMessage.value = 'Error loading manufacturers.';
  } finally {
    loading.value = false;
  }
};


// Navigation
const goToManufacturerDetail = (id) => {
  router.push({
    name: 'ManufacturerDetail',
    params: { id: id },
  })
};

const goToManufacturerCreation = () => {
  router.push({ name: 'CreateManufacturer' });
};

</script>

<style scoped>
.floating-add-button {
  position: fixed !important;
  bottom: 24px;
  right: 24px;
  z-index: 100;
}

.floating-add-button:hover {
  transform: scale(1.1);
  transition: transform 0.2s ease;
}
</style>