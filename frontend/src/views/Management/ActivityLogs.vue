<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Governance</div>
        <h1 class="sh-title">Activity Logs</h1>
        <p class="sh-subtitle">Audit trail of changes recorded across the maintenance platform.</p>
      </div>
    </div>

    <v-card>
      <div class="d-flex flex-wrap align-center gap-2 pa-4 pb-2">
        <v-text-field v-model="search" placeholder="Search table or action…" density="compact" variant="outlined"
          prepend-inner-icon="mdi-magnify" clearable hide-details style="max-width: 260px" />
        <v-select v-model="typeFilter" :items="['All', 'création', 'modification', 'suppression']"
          label="Action" density="compact" variant="outlined" hide-details style="max-width: 180px" />
        <v-spacer />
        <span class="text-caption text-medium-emphasis">{{ items.length }} event(s)</span>
      </div>
      <v-data-table :headers="headers" :items="filtered" :loading="loading" :items-per-page="15"
        no-data-text="No activity recorded.">
        <template #item.type="{ item }">
          <span class="sh-badge" :class="badge(item.type)">{{ item.type }}</span>
        </template>
        <template #item.date="{ item }">{{ formatDate(item.date) }}</template>
      </v-data-table>
    </v-card>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const api = useApi(API_BASE_URL)
const items = ref([])
const loading = ref(false)
const search = ref('')
const typeFilter = ref('All')

const headers = [
  { title: 'Date', value: 'date' },
  { title: 'Action', value: 'type' },
  { title: 'Table', value: 'nomTable' },
  { title: 'Record', value: 'idCible' },
  { title: 'User', value: 'utilisateur' },
]
const filtered = computed(() => {
  const q = search.value.trim().toLowerCase()
  return items.value.filter((i) => {
    if (typeFilter.value !== 'All' && i.type !== typeFilter.value) return false
    return !q || (i.nomTable || '').toLowerCase().includes(q) || (i.type || '').toLowerCase().includes(q)
  })
})
const badge = (t) => ({ création: 'success', modification: 'info', suppression: 'danger' }[t] || 'neutral')
const formatDate = (s) => (s ? new Date(s).toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }) : '—')

onMounted(async () => {
  loading.value = true
  try {
    const res = await api.get('logs/')
    items.value = Array.isArray(res) ? res : res.results || []
  } catch { items.value = [] }
  finally { loading.value = false }
})
</script>
