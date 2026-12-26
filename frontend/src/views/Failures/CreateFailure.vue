<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Create Intervention Request</h1>
        <p class="sh-subtitle">Report an equipment failure and attach supporting documentation.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="handleClose">Back</v-btn>
    </div>

    <div v-if="loadingData" class="sh-skeleton" style="height: 260px" aria-label="Loading form data" />

    <FailureForm
      v-else
      title=""
      submit-button-text="Submit"
      :equipments="equipments"
      :types-documents="typesDocuments"
      :connected-user-id="connectedUser?.id"
      :initial-data="initialData"
      @created="handleCreated"
      @close="handleClose"
    />
  </v-container>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from 'vuex'
import FailureForm from '@/components/Forms/FailureForm.vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'
import { fetchAllPages } from '@/utils/paginatedApi'

const router = useRouter()
const route = useRoute()
const store = useStore()
const api = useApi(API_BASE_URL)

const loadingData = ref(false)
const equipments = ref([])
const typesDocuments = ref([])
const connectedUser = computed(() => store.getters.currentUser)
const initialData = ref({})

const fetchData = async () => {
  loadingData.value = true

  try {
    const [equipmentsResponse, typesDocumentsResponse] = await Promise.all([
      fetchAllPages(api, 'equipements/'),
      api.get('types-documents/')
    ])

    equipments.value = equipmentsResponse
    typesDocuments.value = typesDocumentsResponse

    const equipmentId = route.params.equipmentId
    if (equipmentId) {
      initialData.value.equipement_id = parseInt(equipmentId)
    }
  } catch (error) {
    console.error('Error retrieving data:', error)
  } finally {
    loadingData.value = false
  }
}

const handleCreated = (newFailure) => {
  router.push({ name: 'FailureDetail', params: { id: newFailure.id } })
}

const handleClose = () => {
  router.back()
}

onMounted(() => {
  fetchData()
})
</script>
