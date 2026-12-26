<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Create Work Order</h1>
        <p class="sh-subtitle">Schedule an intervention, assign technicians and record required consumables.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="handleClose">Back</v-btn>
    </div>

    <div v-if="loadingData" class="sh-skeleton" style="height: 320px" aria-label="Loading form data" />

    <InterventionForm
      v-else
      title=""
      submit-button-text="Create"
      submit-button-color="primary"
      :equipments="equipments"
      :users="users"
      :consommables="consommables"
      :type-documents="typeDocuments"
      :connected-user-id="connectedUser?.id"
      :initial-data="initialData"
      @created="handleCreated"
      @close="handleClose"
    />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useStore } from 'vuex';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';
import InterventionForm from '@/components/Forms/InterventionForm.vue';
import { fetchAllPages } from '@/utils/paginatedApi';

const router = useRouter();
const store = useStore();
const api = useApi(API_BASE_URL);

const loadingData = ref(false);
const users = ref([]);
const equipments = ref([]);
const consommables = ref([]);
const typeDocuments = ref([]);

const connectedUser = computed(() => store.getters.currentUser);

const initialData = ref({
	responsable_id: null
});

const fetchData = async () => {
	loadingData.value = true;
	try {
		const [usersResponse, equipmentsResponse, consommablesResponse, typeDocumentsResponse] = await Promise.all([
			fetchAllPages(api, 'utilisateurs/'),
			fetchAllPages(api, 'equipements/'),
			fetchAllPages(api, 'consommables/'),
			api.get('types-documents/')
		]);

		users.value = usersResponse;
		equipments.value = equipmentsResponse;
		consommables.value = consommablesResponse;
		typeDocuments.value = typeDocumentsResponse;

		initialData.value.responsable_id = connectedUser.value?.id ?? null;
	} catch (error) {
		console.error('Error loading data:', error);
	} finally {
		loadingData.value = false;
	}
};

const handleCreated = (newBonTravail) => {
	router.push({ name: 'InterventionDetail', params: { id: newBonTravail.id } });
};

const handleClose = () => {
	router.back();
};

onMounted(() => {
	fetchData();
});
</script>
