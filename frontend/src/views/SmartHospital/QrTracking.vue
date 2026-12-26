<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Asset Identification</div>
        <h1 class="sh-title">QR Equipment Tracking</h1>
        <p class="sh-subtitle">
          Printable QR labels for biomedical equipment. Scanning a label opens the equipment profile
          and allows authorized staff to report breakdowns.
        </p>
      </div>
      <div class="d-flex flex-wrap align-center gap-2">
        <v-btn color="primary" prepend-icon="mdi-qrcode-scan" :to="{ name: 'QrScan' }">
          Scan QR Code
        </v-btn>
        <v-btn variant="outlined" prepend-icon="mdi-printer" href="/api/smart-hospital/qr/print/" target="_blank">
          Print All Labels
        </v-btn>
      </div>
    </div>

    <v-card>
      <div class="sh-card-head">
        <div class="d-flex align-center gap-2">
          <span class="sh-section-title">Equipment Labels</span>
          <span class="sh-badge sh-badge--neutral sh-numeric">{{ items.length }}</span>
        </div>
        <div class="d-flex flex-wrap align-center gap-2">
          <v-text-field
            v-model="search"
            density="compact"
            variant="outlined"
            placeholder="Search designation, reference or location"
            prepend-inner-icon="mdi-magnify"
            clearable
            hide-details
            style="min-width: 260px; max-width: 360px"
            @keyup.enter="fetchLabels"
            @click:clear="fetchLabels"
          />
          <v-btn size="small" variant="tonal" @click="fetchLabels">Search</v-btn>
        </div>
      </div>

      <v-data-table
        :headers="headers"
        :items="items"
        :loading="loading"
        :items-per-page="10"
      >
        <template #item.qr="{ item }">
          <div class="sh-qr-preview">
            <img
              :src="`/api/smart-hospital/qr/${item.equipment_id}/image/`"
              :alt="`QR code for ${item.designation}`"
              width="64"
              height="64"
            />
          </div>
        </template>

        <template #item.status="{ item }">
          <span class="sh-badge" :class="'sh-badge--' + statusBadge(item.status)">
            <span class="sh-dot" :style="{ background: statusDot(item.status) }" />
            {{ statusLabel(item.status) }}
          </span>
        </template>

        <template #item.calibration_status="{ item }">
          <span class="sh-badge" :class="'sh-badge--' + calibrationBadge(item.calibration_status)">
            {{ calibrationLabel(item.calibration_status) }}
          </span>
        </template>

        <template #item.actions="{ item }">
          <div class="d-flex align-center justify-end gap-1">
            <v-btn
              icon="mdi-download-outline"
              size="small"
              variant="text"
              :href="`/api/smart-hospital/qr/${item.equipment_id}/label/`"
              title="Download printable label"
            />
            <v-btn
              v-if="canEdit"
              icon="mdi-certificate-outline"
              size="small"
              variant="text"
              title="Update calibration"
              @click="openCalibration(item)"
            />
          </div>
        </template>

        <template #no-data>
          <div class="sh-empty">
            <div class="sh-empty-icon"><v-icon icon="mdi-qrcode" size="22" /></div>
            <div class="sh-empty-title">No equipment labels found</div>
            <div class="sh-empty-copy">Try a different search term or add equipment to generate labels.</div>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="calibrationDialog" max-width="520">
      <v-card>
        <div class="sh-dialog-head pa-4 pb-3">
          <div class="sh-eyebrow">Metrology</div>
          <div class="sh-title" style="font-size: 1.15rem;">Update Calibration</div>
          <div class="sh-subtitle" style="margin-top: 4px;">{{ selected?.designation }}</div>
        </div>
        <v-card-text class="pa-4">
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="calibrationForm.last_calibration_date"
                label="Last calibration date"
                type="date"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-model="calibrationForm.next_calibration_date"
                label="Next calibration date"
                type="date"
                variant="outlined"
                density="comfortable"
              />
            </v-col>
            <v-col cols="12">
              <v-textarea
                v-model="calibrationForm.notes"
                label="Notes"
                variant="outlined"
                density="comfortable"
                rows="2"
                hide-details
              />
            </v-col>
          </v-row>
          <v-alert v-if="calibrationError" type="error" density="compact" variant="tonal" class="mt-3">
            {{ calibrationError }}
          </v-alert>
        </v-card-text>
        <v-card-actions class="pa-4 pt-0">
          <v-spacer />
          <v-btn variant="text" @click="calibrationDialog = false">Cancel</v-btn>
          <v-btn color="primary" :loading="saving" @click="saveCalibration">Save</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="4000">
      {{ snackbarMessage }}
    </v-snackbar>
  </v-container>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL, EQUIPMENT_STATUS, EQUIPMENT_STATUS_COLORS } from '@/utils/constants'

const store = useStore()
const api = useApi(API_BASE_URL)
const canEdit = computed(() => store.getters.hasPermission('eq:edit'))

const headers = [
  { title: 'QR Code', value: 'qr', sortable: false, align: 'center' },
  { title: 'Designation', value: 'designation' },
  { title: 'Reference', value: 'reference' },
  { title: 'Location', value: 'location' },
  { title: 'Status', value: 'status', align: 'center' },
  { title: 'Calibration', value: 'calibration_status', align: 'center' },
  { title: 'Actions', value: 'actions', sortable: false, align: 'end' },
]

const items = ref([])
const search = ref('')
const loading = ref(false)
const snackbar = ref(false)
const snackbarMessage = ref('')
const snackbarColor = ref('success')

const calibrationDialog = ref(false)
const saving = ref(false)
const calibrationError = ref('')
const selected = ref(null)
const calibrationForm = reactive({ last_calibration_date: '', next_calibration_date: '', notes: '' })

const statusBadge = (s) => ({
  EN_FONCTIONNEMENT: 'success',
  A_LARRET: 'danger',
  DEGRADE: 'warning',
  HORS_SERVICE: 'neutral',
}[s] || 'neutral')
const statusDot = (s) => ({ green: 'var(--sh-success)', red: 'var(--sh-danger)', orange: 'var(--sh-warning)' }[EQUIPMENT_STATUS_COLORS[s]] || 'var(--sh-text-subtle)')
const statusLabel = (s) => EQUIPMENT_STATUS[s] || s || 'Unknown'

function calibrationLabel(status) {
  return {
    valid: 'Valid',
    due_soon: 'Due soon',
    overdue: 'Overdue',
    certificate_on_file: 'Certificate on file',
    unknown: 'Not recorded',
  }[status] || status || 'Not recorded'
}

function calibrationBadge(status) {
  return {
    valid: 'success', due_soon: 'warning', overdue: 'danger',
    certificate_on_file: 'info', unknown: 'neutral',
  }[status] || 'neutral'
}

async function fetchLabels() {
  loading.value = true
  try {
    const res = await api.get('smart-hospital/qr/', search.value ? { search: search.value } : {})
    items.value = res.results || []
  } catch (err) {
    snackbarColor.value = 'error'
    snackbarMessage.value = err?.response?.data?.detail || 'Failed to load QR labels'
    snackbar.value = true
  } finally {
    loading.value = false
  }
}

function openCalibration(item) {
  selected.value = item
  calibrationError.value = ''
  calibrationForm.last_calibration_date = ''
  calibrationForm.next_calibration_date = ''
  calibrationForm.notes = ''
  calibrationDialog.value = true
  api.get(`smart-hospital/calibration/${item.equipment_id}/`).then((data) => {
    calibrationForm.last_calibration_date = data.last_calibration_date || ''
    calibrationForm.next_calibration_date = data.next_calibration_date || ''
    calibrationForm.notes = data.notes || ''
  }).catch(() => {})
}

async function saveCalibration() {
  saving.value = true
  calibrationError.value = ''
  try {
    await api.put(`smart-hospital/calibration/${selected.value.equipment_id}/`, { ...calibrationForm })
    calibrationDialog.value = false
    snackbarColor.value = 'success'
    snackbarMessage.value = 'Calibration updated'
    snackbar.value = true
    await fetchLabels()
  } catch (err) {
    const data = err?.response?.data
    calibrationError.value = typeof data === 'string' ? data : (data?.detail || 'Unable to save calibration')
  } finally {
    saving.value = false
  }
}

onMounted(fetchLabels)
</script>

<style scoped>
.sh-card-head {
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;
  gap: 12px; padding: 16px 20px; border-bottom: 1px solid var(--sh-border);
}
.sh-qr-preview {
  width: 76px; height: 76px; margin: 6px auto; padding: 5px;
  display: grid; place-items: center;
  background: #ffffff; border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm); box-shadow: var(--sh-shadow-sm);
}
.sh-qr-preview img { display: block; }
.sh-dialog-head { border-bottom: 1px solid var(--sh-border); }
.sh-empty-title { font-size: 0.86rem; font-weight: 600; color: var(--sh-text); }
.sh-empty-copy { font-size: 0.78rem; color: var(--sh-text-muted); line-height: 1.45; }
</style>
