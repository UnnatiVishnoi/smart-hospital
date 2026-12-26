<template>
  <div class="sh-page">
    <div class="sh-eyebrow mb-4">Reference data</div>
    <BaseListView :title="title" :items="modelEquipments" :loading="loading" :error-message="errorMessage"
      :headers="TABLE_HEADERS.MODEL_EQUIPMENTS" title-class="sh-title" subtitle-class="sh-subtitle"
      card-class="rounded-lg" fluid @row-click="goToModelEquipmentDetail($event.id)"
      @create-button-click="goToModelEquipmentCreation" :show-create-button="false">

      <template #item.fabricant="{ item }">
        <span class="sh-badge sh-badge--neutral">{{ item.fabricant?.nom || '-' }}</span>
      </template>

      <template #item.action="{ item }" v-if="store.getters.hasPermission('eqmod:viewDetail')">
        <v-btn icon size="small" variant="text" @click.stop="goToModelEquipmentDetail(item.id)">
          <v-icon>mdi-eye</v-icon>
        </v-btn>
      </template>

    </BaseListView>

    <!-- Floating create action -->
    <v-btn color="primary" size="large" icon class="floating-add-button" elevation="4" v-if="store.getters.hasPermission('eqmod:create')"
      @click="goToModelEquipmentCreation">
      <v-icon size="large">mdi-plus</v-icon>
      <v-tooltip activator="parent" location="left">
        {{ createButtonText }}
      </v-tooltip>
    </v-btn>
  </div>
</template>

<script setup>
import BaseListView from '@/components/common/BaseListView.vue';
import { useStore } from 'vuex';
import { ref, onMounted } from 'vue';
import { useApi } from '@/composables/useApi.js';
import { API_BASE_URL, TABLE_HEADERS } from '@/utils/constants';
import { useRouter } from 'vue-router';

// Données
const title = 'Equipment Model List';
const api = useApi(API_BASE_URL);
const modelEquipments = ref([]);
const loading = ref(true);
const errorMessage = ref('');
const router = useRouter();
const createButtonText = 'Create New Equipment Model';
const store = useStore();



// Récup des données
onMounted(async () => {
  console.log('Headers : ', TABLE_HEADERS.MODEL_EQUIPMENTS);
  loadModelEquipments();
})

const loadModelEquipments = async () => {
  try {
    modelEquipments.value = await api.get('modele-equipements/');
    loading.value = false;
  } catch (error) {
    errorMessage.value = 'Error loading equipment models.';
  } finally {
    loading.value = false;
  }
};

// Navigation
const goToModelEquipmentDetail = (id) => {
  router.push({
    name: 'ModelEquipmentDetail',
    params: { id: id },
  })

};
const goToModelEquipmentCreation = () => {
  router.push({ name: 'CreateModelEquipment' });
};
</script>

<style scoped>
.floating-add-button {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 1000;
}
</style>