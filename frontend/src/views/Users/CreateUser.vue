<template>
	<div class="sh-page sh-form-page">
		<div class="sh-eyebrow mb-4">Access control</div>
		<v-alert v-if="loadingData" type="info" variant="tonal" class="mb-4">
			<v-progress-circular indeterminate size="20" class="mr-2"></v-progress-circular>
			Loading data...
		</v-alert>

		<UserForm
			v-if="!loadingData"
			title="Create User"
			submit-button-text="Create User"
			submit-button-color="success"
			:roles="roles"
			@created="handleCreated"
			@close="handleClose"
		/>
	</div>
</template>

<style scoped>
.sh-form-page { max-width: 960px; }
</style>

<script setup>
import { onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';
import UserForm from '@/components/Forms/UserForm.vue';

const router = useRouter();
const api = useApi(API_BASE_URL);

const loadingData = ref(false);
const roles = ref([]);

const fetchData = async () => {
	loadingData.value = true;
	try {
		const rolesResponse = await api.get('roles/');
		roles.value = Array.isArray(rolesResponse) ? rolesResponse : [];
	} catch (error) {
		console.error('Error loading roles:', error);
	} finally {
		loadingData.value = false;
	}
};

const handleCreated = (newUser) => {
	if (newUser?.id) {
		router.push({ name: 'UserDetail', params: { id: newUser.id } });
	} else {
		router.push({ name: 'UserList' });
	}
};

const handleClose = () => {
	router.push({ name: 'UserList' });
};

onMounted(() => {
	fetchData();
});
</script>
