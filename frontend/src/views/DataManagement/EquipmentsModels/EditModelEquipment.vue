<template>
    <div class="sh-page sh-form-page">
        <div class="sh-eyebrow mb-4">Reference data</div>
        <v-alert v-if="loading" type="info" variant="tonal" class="mb-4">
            <v-progress-circular indeterminate size="20" class="mr-2"></v-progress-circular>
            Loading data...
        </v-alert>

        <v-alert v-else-if="errorLoading" type="error" variant="tonal" class="mb-4">
            {{ errorLoading }}
        </v-alert>

        <ModeleEquipementForm
            v-if="!loading && modelEquipment"
            title="Edit Equipment Model"
            submit-button-text="Save Changes"
            :is-edit="true"
            :initial-data="modelEquipment"
            :fabricants="fabricants"
            :connected-user-id="connectedUserId"
            @updated="handleUpdated"
            @close="handleClose"
            @fabricant-created="handleFabricantCreated"
        />
    </div>
</template>

<style scoped>
.sh-form-page { max-width: 880px; }
</style>

<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useApi } from '@/composables/useApi'
import { useStore } from 'vuex'
import { API_BASE_URL } from '@/utils/constants'
import ModeleEquipementForm from '@/components/Forms/ModeleEquipementForm.vue'

const route = useRoute()
const router = useRouter()
const store = useStore()
const api = useApi(API_BASE_URL)

const modelEquipment = ref(null)
const fabricants = ref([])
const loading = ref(false)
const errorLoading = ref('')

const connectedUserId = computed(() => store.getters.currentUser?.id)

const loadModelEquipmentData = async () => {
    loading.value = true
    errorLoading.value = ''

    try {
        const response = await api.get(`modele-equipements/${route.params.id}/`)
        console.log('Data loaded:', response)
        modelEquipment.value = response
    } catch (error) {
        console.error('Error loading model equipment:', error)
        errorLoading.value = 'Error loading data'
    } finally {
        loading.value = false
    }
}

const loadFabricants = async () => {
    try {
        fabricants.value = await api.get('fabricants/')
    } catch (error) {
        console.error('Error loading fabricants:', error)
    }
}

const handleUpdated = (updatedModel) => {
    router.push({
        name: 'ModelEquipmentDetail',
        params: { id: updatedModel.id }
    })
}

const handleClose = () => {
    router.push({
        name: 'ModelEquipmentDetail',
        params: { id: route.params.id }
    })
}

const handleFabricantCreated = (newFabricant) => {
    fabricants.value.push(newFabricant)
}

onMounted(() => {
    loadModelEquipmentData()
    loadFabricants()
})
</script>