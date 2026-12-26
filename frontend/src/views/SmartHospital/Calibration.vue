<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Compliance &amp; Metrology</div>
        <h1 class="sh-title">Calibration</h1>
        <p class="sh-subtitle">Track biomedical device calibration dates, certificates and reminders.</p>
      </div>
    </div>

    <v-row dense class="mb-4">
      <v-col v-for="k in kpis" :key="k.label" cols="6" md="3">
        <v-card class="sh-stat">
          <div class="sh-stat-label">{{ k.label }}</div>
          <div class="sh-stat-value" :style="{ color: k.color }">{{ k.value }}</div>
        </v-card>
      </v-col>
    </v-row>

    <v-card>
      <div class="d-flex flex-wrap align-center justify-space-between pa-4 pb-2 gap-2">
        <span class="sh-section-title">Calibration Schedule</span>
        <v-text-field v-model="search" placeholder="Search equipment…" density="compact" variant="outlined"
          prepend-inner-icon="mdi-magnify" clearable hide-details style="max-width: 280px"
          @keyup.enter="load" @click:clear="load" />
      </div>
      <v-data-table :headers="headers" :items="items" :loading="loading" :items-per-page="15"
        no-data-text="No calibration records yet.">
        <template #item.status="{ item }">
          <span class="sh-badge" :class="'sh-badge--' + badge(item.status)">{{ label(item.status) }}</span>
        </template>
        <template #item.actions="{ item }">
          <v-btn v-if="canEdit" icon="mdi-pencil-outline" size="small" variant="text"
            @click="edit(item.equipment_id)" />
        </template>
      </v-data-table>
    </v-card>

    <v-dialog v-model="dialog" max-width="480">
      <v-card>
        <v-card-title class="pa-4">Update Calibration</v-card-title>
        <v-card-text>
          <v-text-field v-model="form.last_calibration_date" label="Last calibration date" type="date"
            variant="outlined" density="comfortable" class="mb-3" />
          <v-text-field v-model="form.next_calibration_date" label="Next calibration date" type="date"
            variant="outlined" density="comfortable" class="mb-3" />
          <v-textarea v-model="form.notes" label="Notes" variant="outlined" density="comfortable" rows="2" />
          <v-alert v-if="error" type="error" density="compact" class="mt-2">{{ error }}</v-alert>
        </v-card-text>
        <v-card-actions class="pa-4 pt-0">
          <v-spacer />
          <v-btn variant="text" @click="dialog = false">Cancel</v-btn>
          <v-btn color="primary" :loading="saving" @click="save">Save</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const store = useStore()
const api = useApi(API_BASE_URL)
const canEdit = computed(() => store.getters.hasPermission('eq:edit'))
const items = ref([])
const search = ref('')
const loading = ref(false)
const dialog = ref(false)
const saving = ref(false)
const error = ref('')
const currentId = ref(null)
const form = reactive({ last_calibration_date: '', next_calibration_date: '', notes: '' })

const headers = [
  { title: 'Equipment', value: 'designation' },
  { title: 'Department', value: 'location' },
  { title: 'Next calibration', value: 'next_calibration_date' },
  { title: 'Status', value: 'status', align: 'center' },
  { title: '', value: 'actions', sortable: false, align: 'end' },
]
const kpis = computed(() => [
  { label: 'Overdue', value: items.value.filter((i) => i.status === 'overdue').length, color: 'var(--sh-danger)' },
  { label: 'Due within 30 days', value: items.value.filter((i) => i.status === 'due_soon').length, color: 'var(--sh-warning)' },
  { label: 'Valid', value: items.value.filter((i) => i.status === 'valid').length, color: 'var(--sh-success)' },
  { label: 'Total tracked', value: items.value.length, color: 'var(--sh-text)' },
])
const badge = (s) => ({ overdue: 'danger', due_soon: 'warning', valid: 'success' }[s] || 'neutral')
const label = (s) => ({ overdue: 'Overdue', due_soon: 'Due soon', valid: 'Valid', unknown: 'Unknown' }[s] || s)

async function load() {
  loading.value = true
  try {
    const res = await api.get('smart-hospital/calibration/due/')
    const q = search.value.trim().toLowerCase()
    items.value = (res.results || []).filter((r) =>
      !q || r.designation?.toLowerCase().includes(q) || r.location?.toLowerCase().includes(q)
    )
  } catch { items.value = [] }
  finally { loading.value = false }
}
async function edit(id) {
  currentId.value = id
  error.value = ''
  try {
    const data = await api.get(`smart-hospital/calibration/${id}/`)
    form.last_calibration_date = data.last_calibration_date || ''
    form.next_calibration_date = data.next_calibration_date || ''
    form.notes = data.notes || ''
  } catch { /* leave blank */ }
  dialog.value = true
}
async function save() {
  saving.value = true
  error.value = ''
  try {
    await api.put(`smart-hospital/calibration/${currentId.value}/`, { ...form })
    dialog.value = false
    await load()
  } catch (err) { error.value = err?.response?.data?.detail || 'Unable to save calibration' }
  finally { saving.value = false }
}
onMounted(load)
</script>
