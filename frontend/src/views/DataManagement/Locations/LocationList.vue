<template>
  <div class="sh-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Reference data</div>
        <h1 class="sh-title">Locations</h1>
        <p class="sh-subtitle">Browse and maintain the hospital's location hierarchy.</p>
      </div>
    </div>

    <v-row justify="center">
      <v-col cols="12" lg="9">
        <v-card class="pa-4">
          <LocationTreeView
            :items="locations"
            :showCreateButton="store.getters.hasPermission('loc:create')"
            :showEditButton="store.getters.hasPermission('loc:edit')"
            @create="createLieu"
            @edit="editLieu"
          />
        </v-card>
      </v-col>
    </v-row>

    <!-- Edit location dialog -->
    <v-dialog v-model="showEditDialog" max-width="600" scrollable>
      <v-card>
        <v-card-text class="pa-6">
          <LieuForm
            v-if="showEditDialog"
            title="Edit Location"
            submit-button-text="Save"
            :is-edit="true"
            :initial-data="editData"
            :locations="locations"
            @updated="onLieuUpdated"
            @close="showEditDialog = false"
          />
        </v-card-text>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { API_BASE_URL } from '@/utils/constants.js';
import { useStore } from 'vuex';
import { useApi } from '@/composables/useApi.js';
import { useRouter } from 'vue-router';
import LocationTreeView from '@/components/LocationTreeView.vue';
import LieuForm from '@/components/Forms/LieuForm.vue';

const api = useApi(API_BASE_URL);
const store = useStore();
const locations = ref([]);
const router = useRouter();
const showEditDialog = ref(false);
const editData = ref({});

const fetchLocations = async () => {
  console.log("Fetching locations...");
  try {
    locations.value = await api.get('lieux/hierarchy/');
  } catch (error) {
    console.error(error);
  }
  console.log("Locations fetched:", locations.value);
};

onMounted(async () => {
  await fetchLocations();
});

// Modification d'un lieu
const editLieu = (item) => {
  editData.value = {
    id: item.id,
    nomLieu: item.nomLieu || '',
    typeLieu: item.typeLieu || '',
    lienPlan: item.lienPlan || '',
    lieuParent: item.lieuParent?.id || item.lieuParent || null,
  };
  showEditDialog.value = true;
};

const onLieuUpdated = async () => {
  showEditDialog.value = false;
  await fetchLocations();
};

// Création d'un nouveau lieu
const createLieu = (parentItemId) => {
  console.log("Creating location with parent:", parentItemId); // Debug

  // Dans LocationList
  router.push({ 
    name: 'CreateLocation', 
    query: { parentId: parentItemId ? parentItemId : null } });
};
</script>