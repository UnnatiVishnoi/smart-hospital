<template>
  <div class="sh-page">
    <div class="sh-eyebrow mb-4">Reference data</div>
    <BaseListView :title="title" :headers="TABLE_HEADERS.SUPPLIERS" :items="suppliers" :loading="loading"
      :error-message="errorMessage" :show-search="true" :show-create-button="false"
      title-class="sh-title" subtitle-class="sh-subtitle" card-class="rounded-lg" fluid
      no-data-icon="mdi-package-variant-closed" @row-click="goToSupplierDetail($event.id)"
      @clear-error="errorMessage = ''" :internal-search="true">

      <template #item.serviceApresVente="{ item }">
        <span class="sh-badge" :class="item.serviceApresVente ? 'sh-badge--success' : 'sh-badge--neutral'">
          <span class="sh-dot" style="background: currentColor;" />
          {{ item.serviceApresVente ? 'Yes' : 'No' }}
        </span>
      </template>

      <template #item.actions="{ item }">
        <v-btn icon size="small" variant="text" @click.stop="goToSupplierDetail(item.id)">
          <v-icon>mdi-eye</v-icon>
        </v-btn>
      </template>
    </BaseListView>

    <!-- Floating create action -->
    <v-btn color="primary" size="large" icon class="floating-add-button" elevation="4" @click="goToSupplierCreation" v-if="store.getters.hasPermission('sup:create')">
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
import { useApi } from '@/composables/useApi.js';
import { API_BASE_URL, TABLE_HEADERS } from '@/utils/constants';
import { useRouter } from 'vue-router';
import { useStore } from 'vuex';

// Données 
const title = 'Supplier List';
const api = useApi(API_BASE_URL);
const suppliers = ref([]);
const loading = ref(true);
const errorMessage = ref('');
const router = useRouter();
const store = useStore();
const createButtonText = 'Create New Supplier';



// Récup des données
onMounted(async () => {
  loadSuppliers();
})


const loadSuppliers = async () => {
  try {
    suppliers.value = await api.get('fournisseurs/');
    loading.value = false;
  } catch (error) {
    errorMessage.value = 'Error loading suppliers.';
  } finally {
    loading.value = false;
  }
};


// Navigation
const goToSupplierDetail = (id) => {
  router.push({
    name: 'SupplierDetail',
    params: { id: id },
  })
};

const goToSupplierCreation = () => {
  router.push({ name: 'CreateSupplier' });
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