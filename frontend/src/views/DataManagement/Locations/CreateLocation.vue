<template>
  <div class="sh-page sh-form-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Reference data</div>
        <h1 class="sh-title">Create Location</h1>
        <p class="sh-subtitle">Add a new location to the hospital hierarchy.</p>
      </div>
    </div>

    <v-alert v-if="loadingData" type="info" variant="tonal" class="mb-4">
      <v-progress-circular indeterminate size="20" class="mr-2"></v-progress-circular>
      Loading data...
    </v-alert>

    <LieuForm
      v-if="!loadingData"
      title="Create New Location"
      submit-button-text="Create Location"
      :useTreeView="false"
      :locations="locationOptions"
      :parent-id="parentIdFromRoute"
      :show-lien-plan="false"
      @created="handleCreated"
      @close="handleClose"
    />
  </div>
</template>

<style scoped>
.sh-form-page { max-width: 880px; }
</style>

<script setup>
import { onMounted, ref } from 'vue'
import LieuForm from '@/components/Forms/LieuForm.vue'
import { useApi } from '@/composables/useApi.js'
import { API_BASE_URL } from '@/utils/constants.js'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const api = useApi(API_BASE_URL)

const locationOptions = ref([])
const loadingData = ref(false)
const parentIdFromRoute = ref(null)

const fetchAvailableLocations = async () => {
  loadingData.value = true
  
  try {
    locationOptions.value = await api.get('lieux/')

    // Définir le parent si présent dans la route
    const parentIdParam = route.query.parentId
    if (parentIdParam && parentIdParam !== 'root') {
      parentIdFromRoute.value = parseInt(parentIdParam, 10)
      console.log('Parent ID set from route:', parentIdFromRoute.value)
    }
  } catch (error) {
    console.error('Error fetching locations:', error)
  } finally {
    loadingData.value = false
  }
}

const handleCreated = (newLocation) => {
  router.push({ name: 'LocationList' })
}

const handleClose = () => {
  router.push({ name: 'LocationList' })
}

onMounted(() => {
  fetchAvailableLocations()
})
</script>