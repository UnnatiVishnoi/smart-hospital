<template>
  <div class="sh-page sh-detail-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Reference data</div>
        <h1 class="sh-title">Location Details</h1>
        <p class="sh-subtitle">Location information and hierarchy placement.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="goBack">Back</v-btn>
    </div>

    <v-alert v-if="loading" type="info" variant="tonal" class="mb-4">
      <v-progress-circular indeterminate size="20" class="mr-2"></v-progress-circular>
      Loading data...
    </v-alert>

    <v-alert v-else-if="error" type="error" class="mb-4">
      {{ error }}
    </v-alert>

    <v-card v-else-if="location">
      <v-card-title class="py-4 px-6 d-flex align-center justify-space-between flex-wrap ga-2">
        <div>
          <div class="sh-eyebrow mb-0">Location</div>
          <span class="sh-section-title" style="font-size: 1.1rem;">{{ location.nomLieu }}</span>
        </div>
        <v-btn
          v-if="canEdit"
          color="primary"
          variant="tonal"
          prepend-icon="mdi-pencil"
          size="small"
          @click="openEditDialog"
        >
          Edit
        </v-btn>
      </v-card-title>
      <v-divider />
      <v-card-text class="pa-6">
        <div class="sh-detail-list">
          <div class="sh-detail-row">
            <span class="sh-detail-label">Location Name</span>
            <span class="sh-detail-value">{{ location.nomLieu }}</span>
          </div>
          <div class="sh-detail-row">
            <span class="sh-detail-label">Location Type</span>
            <span class="sh-badge sh-badge--info">
              {{ LOCATION_TYPE_LABELS[location.typeLieu] || location.typeLieu }}
            </span>
          </div>
          <div v-if="location.lieuParent" class="sh-detail-row">
            <span class="sh-detail-label">Parent Location</span>
            <span class="sh-detail-value">{{ location.lieuParent.nomLieu }}</span>
          </div>
          <div v-if="location.lienPlan" class="sh-detail-row">
            <span class="sh-detail-label">Layout Link</span>
            <span class="sh-detail-value">
              <a :href="location.lienPlan" target="_blank" rel="noopener">{{ location.lienPlan }}</a>
            </span>
          </div>
        </div>
      </v-card-text>
    </v-card>

    <div v-else class="sh-empty">
      <div class="sh-empty-icon"><v-icon icon="mdi-map-marker-off" size="24" /></div>
      <div class="sh-section-title">No location available</div>
      <p class="sh-subtitle">The requested location could not be loaded.</p>
    </div>

    <!-- Edit location dialog -->
    <v-dialog v-model="showEditDialog" max-width="600" scrollable>
      <v-card>
        <v-card-text class="pa-6">
          <LieuForm
            title="Edit Location"
            submit-button-text="Save"
            :is-edit="true"
            :initial-data="editData"
            :locations="locations"
            @updated="onUpdated"
            @close="showEditDialog = false"
          />
        </v-card-text>
      </v-card>
    </v-dialog>
  </div>
</template>

<style scoped>
.sh-detail-page { max-width: 960px; }
.sh-detail-list { display: flex; flex-direction: column; }
.sh-detail-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid var(--sh-border);
}
.sh-detail-row:last-child { border-bottom: none; }
.sh-detail-label { font-size: 0.75rem; font-weight: 600; color: var(--sh-text-muted); }
.sh-detail-value { font-size: 0.875rem; font-weight: 600; color: var(--sh-text); text-align: right; }
</style>

<script setup>
import { useApi } from '@/composables/useApi'
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter, useRoute } from 'vue-router'
import { API_BASE_URL, LOCATION_TYPE_LABELS } from '@/utils/constants'
import LieuForm from '@/components/Forms/LieuForm.vue'

const router = useRouter()
const route = useRoute()
const store = useStore()
const api = useApi(API_BASE_URL)

const location = ref(null)
const loading = ref(false)
const error = ref('')
const showEditDialog = ref(false)
const locations = ref([])

const canEdit = computed(() => store.getters.hasPermission('loc:edit'))

const editData = computed(() => {
  if (!location.value) return {}
  return {
    id: location.value.id,
    nomLieu: location.value.nomLieu || '',
    typeLieu: location.value.typeLieu || '',
    lienPlan: location.value.lienPlan || '',
    lieuParent: location.value.lieuParent?.id || location.value.lieuParent || null,
  }
})

const fetchLocation = async () => {
  loading.value = true
  error.value = ''

  try {
    location.value = await api.get(`lieux/${route.params.id}/`)
  } catch (err) {
    console.error('Error loading the location:', err)
    error.value = 'Error loading location'
  } finally {
    loading.value = false
  }
}

const fetchLocations = async () => {
  try {
    locations.value = await api.get('lieux/hierarchy/')
  } catch (err) {
    console.error('Error loading locations hierarchy:', err)
  }
}

const openEditDialog = () => {
  showEditDialog.value = true
}

const onUpdated = async () => {
  showEditDialog.value = false
  await fetchLocation()
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchLocation()
  fetchLocations()
})
</script>