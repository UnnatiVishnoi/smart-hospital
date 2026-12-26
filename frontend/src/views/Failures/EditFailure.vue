<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Edit Intervention Request #{{ failureId }}</h1>
        <p class="sh-subtitle">Update the assumed equipment status, comments and supporting documents.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="handleClose">Back</v-btn>
    </div>

    <v-alert v-if="errorLoading" type="error" variant="tonal" density="compact" class="mb-4">
      {{ errorLoading }}
    </v-alert>

    <div v-if="loading" class="sh-skeleton" style="height: 260px" aria-label="Loading request data" />

    <FailureForm
      v-else-if="failureData"
      title=""
      submit-button-text="Save Changes"
      :is-edit="true"
      :initial-data="failureData"
      :equipments="equipments"
      :types-documents="typesDocuments"
      @updated="handleUpdated"
      @close="handleClose"
    />
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import FailureForm from '@/components/Forms/FailureForm.vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'
import { fetchAllPages } from '@/utils/paginatedApi'

const router = useRouter()
const route = useRoute()
const api = useApi(API_BASE_URL)

const failureId = computed(() => route.params.id || null)
const loading = ref(false)
const errorLoading = ref('')
const failureData = ref(null)
const equipments = ref([])
const typesDocuments = ref([])

const fetchEquipments = async () => {
  try {
    equipments.value = await fetchAllPages(api, 'equipements/')
  } catch (error) {
    console.error('Error retrieving equipment:', error)
  }
}

const fetchTypesDocuments = async () => {
  try {
    typesDocuments.value = await api.get('types-documents/')
  } catch (error) {
    console.error('Error retrieving document types:', error)
  }
}

const fetchFailureData = async () => {
  loading.value = true
  errorLoading.value = ''

  try {
    const response = await api.get(`demandes-intervention/${failureId.value}/`)

    const documentsLines = Array.isArray(response?.documentsDI)
      ? response.documentsDI.map((d) => ({
          document_id: d?.id ?? null,
          nomDocument: d?.nomDocument || d?.titre || '',
          typeDocument_id: d?.type ?? null,
          file: null,
          existingFileName: d?.path ? d.path.split('/').pop() : null
        }))
      : []

    failureData.value = {
      id: failureId.value,
      nom: response.nom || '',
      commentaire: response.commentaire || '',
      equipement_id: response.equipement?.id || null,
      documents: documentsLines.length ? documentsLines : [],
      statut_suppose: response.statut_suppose || '',
    }
  } catch (error) {
    console.error('Error retrieving data:', error)
    errorLoading.value = 'Error loading request data'
  } finally {
    loading.value = false
  }
}

const handleUpdated = () => {
  router.back()
}

const handleClose = () => {
  router.back()
}

onMounted(() => {
  fetchEquipments()
  fetchTypesDocuments()
  fetchFailureData()
})
</script>
