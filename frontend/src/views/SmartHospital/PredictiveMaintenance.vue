<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Intelligence</div>
        <h1 class="sh-title">Predictive Maintenance</h1>
        <p class="sh-subtitle">
          Interpretable statistical risk analysis of historical work orders and breakdown records.
        </p>
        <div class="sh-meta-row">
          <span class="sh-meta-item">
            <v-icon icon="mdi-tag-outline" size="14" />
            Model <strong>{{ overview.model_version || '—' }}</strong>
          </span>
          <span class="sh-meta-sep">·</span>
          <span class="sh-meta-item">
            <v-icon icon="mdi-clock-outline" size="14" />
            Computed {{ formatDate(overview.prediction_date) }}
          </span>
        </div>
      </div>
      <v-btn color="primary" prepend-icon="mdi-chart-line" :loading="running" @click="runAnalysis">
        Run Analysis
      </v-btn>
    </div>

    <div class="sh-disclaimer d-flex align-start gap-2 mb-4">
      <v-icon icon="mdi-information-outline" size="18" class="mt-1" />
      <div>
        <div class="sh-disclaimer-text">{{ overview.disclaimer }}</div>
        <div class="sh-disclaimer-note">
          Historical counts and costs are recorded metrics; risk levels and workload figures are
          statistical estimates, not a certification of equipment safety.
        </div>
      </div>
    </div>

    <!-- KPI cards -->
    <v-row dense class="mb-4">
      <v-col v-for="kpi in kpis" :key="kpi.label" cols="6" md="3">
        <v-card class="sh-stat">
          <div class="sh-stat-label">
            <span class="sh-dot" :style="{ background: kpi.color }" />
            {{ kpi.label }}
          </div>
          <div class="sh-stat-value" :style="{ color: kpi.color }">{{ kpi.value }}</div>
          <div class="sh-stat-foot">{{ kpi.foot }}</div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Trend charts -->
    <v-row dense class="mb-4">
      <v-col cols="12" md="6">
        <v-card class="pa-4 pb-3">
          <div class="d-flex align-center justify-space-between gap-2 mb-2">
            <div class="sh-section-title">Failure &amp; Work Order Frequency Trends</div>
            <span class="sh-badge sh-badge--neutral">Historical</span>
          </div>
          <apexchart type="bar" height="240" :options="barOptionsWithCategories" :series="barSeries" />
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4 pb-3">
          <div class="d-flex align-center justify-space-between gap-2 mb-2">
            <div class="sh-section-title">Maintenance Cost Trends</div>
            <span class="sh-badge sh-badge--neutral">Historical</span>
          </div>
          <apexchart type="area" height="240" :options="areaOptionsWithCategories" :series="areaSeries" />
        </v-card>
      </v-col>
    </v-row>

    <!-- High risk equipment -->
    <v-card class="mb-4">
      <div class="sh-card-head">
        <div>
          <div class="sh-section-title">High-Risk Equipment &amp; Recommendations</div>
          <div class="sh-panel-caption">Statistical risk estimates with interpretable explanations</div>
        </div>
        <span class="sh-badge" :class="overview.unacknowledged_high_risk ? 'sh-badge--danger' : 'sh-badge--neutral'">
          {{ overview.unacknowledged_high_risk || 0 }} unacknowledged
        </span>
      </div>
      <v-expansion-panels v-if="highRisk.length" variant="accordion" multiple class="sh-risk-panels pa-4 pt-1">
        <v-expansion-panel v-for="item in highRisk" :key="item.id">
          <v-expansion-panel-title>
            <div class="d-flex align-center flex-wrap gap-2 sh-risk-title">
              <span class="sh-badge" :class="'sh-badge--' + riskBadge(item.risk_level)">
                {{ item.risk_level }}{{ item.risk_score !== null ? ' (' + item.risk_score + '/100)' : '' }}
              </span>
              <strong>{{ item.designation }}</strong>
              <span v-if="item.location" class="sh-panel-caption">{{ item.location }}</span>
              <span v-if="item.acknowledged" class="sh-badge sh-badge--success">Acknowledged</span>
            </div>
          </v-expansion-panel-title>
          <v-expansion-panel-text>
            <ul class="sh-explanation">
              <li v-for="(line, i) in item.explanation" :key="i">{{ line }}</li>
            </ul>
            <div class="d-flex flex-wrap align-center gap-2">
              <v-btn size="small" variant="tonal" :to="item.profile_url" prepend-icon="mdi-open-in-new">
                Equipment Profile
              </v-btn>
              <v-btn
                v-if="canAck && !item.acknowledged"
                size="small"
                color="primary"
                prepend-icon="mdi-check-decagram"
                @click="openAck(item)"
              >
                Acknowledge
              </v-btn>
              <span v-if="item.acknowledged_by" class="sh-panel-caption">Reviewed by {{ item.acknowledged_by }}</span>
            </div>
          </v-expansion-panel-text>
        </v-expansion-panel>
      </v-expansion-panels>
      <div v-else class="sh-empty">
        <div class="sh-empty-icon"><v-icon icon="mdi-shield-check-outline" size="22" /></div>
        <div class="sh-empty-title">No high-risk equipment identified</div>
        <div class="sh-empty-copy">No high-risk equipment identified in the latest analysis.</div>
      </div>
    </v-card>

    <!-- Ranked equipment -->
    <v-card class="mb-4">
      <div class="sh-card-head">
        <div>
          <div class="sh-section-title">Equipment Risk Ranking</div>
          <div class="sh-panel-caption">Recorded history and statistical risk estimates by asset</div>
        </div>
        <div class="d-flex flex-wrap align-center gap-2">
          <v-select
            v-model="filterLevel"
            :items="['All', 'Critical', 'High', 'Moderate', 'Low', 'Insufficient data']"
            label="Risk level"
            density="compact"
            variant="outlined"
            hide-details
            style="min-width: 170px"
            @update:model-value="fetchEquipment"
          />
          <v-text-field
            v-model="search"
            placeholder="Search equipment"
            prepend-inner-icon="mdi-magnify"
            density="compact"
            variant="outlined"
            hide-details
            clearable
            style="min-width: 220px"
            @keyup.enter="fetchEquipment"
            @click:clear="fetchEquipment"
          />
        </div>
      </div>
      <v-data-table
        :headers="headers"
        :items="ranked"
        :loading="loading"
        :items-per-page="10"
      >
        <template #item.risk_level="{ item }">
          <span class="sh-badge" :class="'sh-badge--' + riskBadge(item.risk_level)">
            {{ item.risk_level }}{{ item.risk_score !== null ? ' ' + item.risk_score : '' }}
          </span>
        </template>
        <template #item.actions="{ item }">
          <v-btn size="small" variant="text" :to="item.profile_url" icon="mdi-open-in-new" title="Open equipment" />
        </template>
        <template #no-data>
          <div class="sh-empty">
            <div class="sh-empty-icon"><v-icon icon="mdi-chart-box-outline" size="22" /></div>
            <div class="sh-empty-title">No prediction data available</div>
            <div class="sh-empty-copy">Run an analysis first to generate equipment risk rankings.</div>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <!-- Repeated failures & prediction history -->
    <v-row dense>
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between gap-2 mb-3">
            <div class="sh-section-title">Repeated Failure Analysis</div>
            <span class="sh-badge sh-badge--neutral">Historical</span>
          </div>
          <v-list v-if="overview.repeated_failures?.length" density="compact" class="sh-clean-list pa-0">
            <v-list-item v-for="f in overview.repeated_failures" :key="f.equipment_id" :to="f.profile_url">
              <template #prepend><v-icon icon="mdi-repeat" size="18" class="sh-list-icon" /></template>
              <v-list-item-title class="text-body-2 font-weight-medium">{{ f.designation }}</v-list-item-title>
              <v-list-item-subtitle>
                {{ f.failure_count }} intervention request(s) · {{ f.work_order_count }} work order(s)
              </v-list-item-subtitle>
              <template #append>
                <span class="sh-badge" :class="'sh-badge--' + riskBadge(f.risk_level)">{{ f.risk_level }}</span>
              </template>
            </v-list-item>
          </v-list>
          <div v-else class="sh-empty sh-empty--compact">
            <div class="sh-empty-icon"><v-icon icon="mdi-check-circle-outline" size="20" /></div>
            <div class="sh-empty-copy">No repeated failures recorded.</div>
          </div>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="sh-section-title mb-3">Prediction History (latest runs)</div>
          <v-data-table
            :headers="historyHeaders"
            :items="history"
            :items-per-page="5"
            hide-default-footer
          >
            <template #item.generated_at="{ item }">{{ formatDate(item.generated_at) }}</template>
            <template #no-data>
              <div class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon"><v-icon icon="mdi-history" size="20" /></div>
                <div class="sh-empty-copy">No past analyses.</div>
              </div>
            </template>
          </v-data-table>
        </v-card>
      </v-col>
    </v-row>

    <!-- Acknowledge dialog -->
    <v-dialog v-model="ackDialog" max-width="520">
      <v-card>
        <div class="sh-dialog-head pa-4 pb-3">
          <div class="sh-eyebrow">Engineering Review</div>
          <div class="sh-title" style="font-size: 1.15rem;">Acknowledge Recommendation</div>
        </div>
        <v-card-text class="pa-4">
          <div class="sh-ack-target d-flex flex-wrap align-center gap-2 mb-4">
            <strong>{{ selected?.designation }}</strong>
            <span v-if="selected" class="sh-badge" :class="'sh-badge--' + riskBadge(selected.risk_level)">
              {{ selected.risk_level }}{{ selected.risk_score !== null ? ' (' + selected.risk_score + '/100)' : '' }}
            </span>
          </div>
          <v-textarea
            v-model="ackNote"
            label="Engineering review note (optional)"
            variant="outlined"
            density="comfortable"
            rows="3"
            hide-details
          />
          <v-alert v-if="ackError" type="error" density="compact" variant="tonal" class="mt-3">{{ ackError }}</v-alert>
        </v-card-text>
        <v-card-actions class="pa-4 pt-0">
          <v-spacer />
          <v-btn variant="text" @click="ackDialog = false">Cancel</v-btn>
          <v-btn color="primary" :loading="ackLoading" @click="confirmAck">Confirm</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="4000">{{ snackbarMessage }}</v-snackbar>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const store = useStore()
const api = useApi(API_BASE_URL)
const canAck = computed(() => store.getters.hasPermission('sh:prediction.ack'))

const overview = ref({})
const ranked = ref([])
const history = ref([])
const loading = ref(false)
const running = ref(false)
const filterLevel = ref('All')
const search = ref('')

const ackDialog = ref(false)
const ackLoading = ref(false)
const ackError = ref('')
const ackNote = ref('')
const selected = ref(null)

const snackbar = ref(false)
const snackbarColor = ref('success')
const snackbarMessage = ref('')

const highRisk = computed(() => overview.value.high_risk_equipment || [])
const trends = computed(() => overview.value.trends || [])
const kpis = computed(() => {
  const c = overview.value.counts || {}
  return [
    { label: 'Critical / High Risk', value: (c.Critical || 0) + (c.High || 0), color: 'var(--sh-danger)', foot: 'Statistical risk estimate' },
    { label: 'Moderate Risk', value: c.Moderate || 0, color: 'var(--sh-warning)', foot: 'Statistical risk estimate' },
    { label: 'Insufficient Data', value: overview.value.insufficient_data_count || 0, color: 'var(--sh-text-subtle)', foot: 'No reliable estimate' },
    { label: 'Est. Monthly Workload', value: overview.value.estimated_total_monthly_workload || 0, color: 'var(--sh-primary)', foot: 'Projected from historical records' },
  ]
})

const headers = [
  { title: 'Equipment', value: 'designation' },
  { title: 'Location', value: 'location' },
  { title: 'Risk', value: 'risk_level', align: 'center' },
  { title: 'Failures', value: 'failure_count', align: 'center' },
  { title: 'Work Orders', value: 'work_order_count', align: 'center' },
  { title: 'Overdue PM', value: 'overdue_pm_count', align: 'center' },
  { title: 'Est. Cost', value: 'maintenance_cost', align: 'end' },
  { title: 'Actions', value: 'actions', sortable: false, align: 'end' },
]
const historyHeaders = [
  { title: 'Date', value: 'generated_at' },
  { title: 'Model', value: 'model_version' },
  { title: 'Snapshots', value: 'count' },
]

const chartAppearance = computed(() => {
  const dark = typeof document !== 'undefined' && document.documentElement.getAttribute('data-theme') === 'dark'
  return {
    grid: dark ? '#22334d' : '#e2e8f0',
    label: dark ? '#94a3b8' : '#64748b',
    tooltip: dark ? 'dark' : 'light',
  }
})
const barOptions = computed(() => ({
  chart: { toolbar: { show: false }, fontFamily: 'Inter, sans-serif' },
  colors: ['#0d9488', '#06b6d4'],
  dataLabels: { enabled: false },
  plotOptions: { bar: { borderRadius: 4, columnWidth: '52%', gap: 6 } },
  grid: { borderColor: chartAppearance.value.grid, strokeDashArray: 4, padding: { left: 6, right: 6 } },
  legend: {
    position: 'bottom', fontSize: '12px',
    labels: { colors: chartAppearance.value.label },
    markers: { radius: 3 },
  },
  xaxis: {
    categories: [],
    axisBorder: { show: false }, axisTicks: { show: false },
    labels: { style: { colors: chartAppearance.value.label, fontSize: '11px' } },
  },
  yaxis: { labels: { style: { colors: chartAppearance.value.label, fontSize: '11px' } } },
  tooltip: { theme: chartAppearance.value.tooltip, borderRadius: 8, fontFamily: 'Inter, sans-serif' },
}))
const areaOptions = computed(() => ({
  chart: { toolbar: { show: false }, fontFamily: 'Inter, sans-serif' },
  colors: ['#d97706'],
  dataLabels: { enabled: false },
  stroke: { curve: 'smooth', width: 2 },
  fill: { type: 'gradient', gradient: { shadeIntensity: 0.25, opacityFrom: 0.32, opacityTo: 0.02 } },
  grid: { borderColor: chartAppearance.value.grid, strokeDashArray: 4, padding: { left: 6, right: 6 } },
  legend: {
    position: 'bottom', fontSize: '12px',
    labels: { colors: chartAppearance.value.label },
    markers: { radius: 3 },
  },
  xaxis: {
    categories: [],
    axisBorder: { show: false }, axisTicks: { show: false },
    labels: { style: { colors: chartAppearance.value.label, fontSize: '11px' } },
  },
  yaxis: { labels: { style: { colors: chartAppearance.value.label, fontSize: '11px' } } },
  tooltip: { theme: chartAppearance.value.tooltip, borderRadius: 8, fontFamily: 'Inter, sans-serif' },
}))
const barSeries = computed(() => [
  { name: 'Intervention Requests', data: trends.value.map((t) => t.failures) },
  { name: 'Work Orders', data: trends.value.map((t) => t.work_orders) },
])
const areaSeries = computed(() => [{ name: 'Confirmed Cost', data: trends.value.map((t) => Number(t.cost || 0)) }])
const barOptionsWithCategories = computed(() => ({
  ...barOptions.value, xaxis: { ...barOptions.value.xaxis, categories: trends.value.map((t) => t.month) }
}))
const areaOptionsWithCategories = computed(() => ({
  ...areaOptions.value, xaxis: { ...areaOptions.value.xaxis, categories: trends.value.map((t) => t.month) }
}))

const formatDate = (s) => (s ? new Date(s).toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }) : '—')
const riskBadge = (level) => ({ Critical: 'danger', High: 'warning', Moderate: 'info', Low: 'success' }[level] || 'neutral')

async function fetchAll() {
  loading.value = true
  try {
    const [ov, eq, hist] = await Promise.all([
      api.get('smart-hospital/predictions/overview/'),
      api.get('smart-hospital/predictions/equipment/'),
      api.get('smart-hospital/predictions/history/'),
    ])
    overview.value = ov
    ranked.value = eq.results || []
    history.value = hist.results || []
  } catch (err) {
    snackbarColor.value = 'error'
    snackbarMessage.value = err?.response?.data?.detail || 'Failed to load predictive analytics.'
    snackbar.value = true
  } finally {
    loading.value = false
  }
}

async function fetchEquipment() {
  const params = {}
  if (filterLevel.value !== 'All') params.risk_level = filterLevel.value
  if (search.value) params.search = search.value
  try {
    const res = await api.get('smart-hospital/predictions/equipment/', params)
    ranked.value = res.results || []
  } catch { /* keep existing rows */ }
}

async function runAnalysis() {
  running.value = true
  try {
    const res = await api.post('smart-hospital/predictions/run/', { window_days: 180 })
    snackbarColor.value = 'success'
    snackbarMessage.value = res.created
      ? `Analysis complete: ${res.created} equipment assessed.`
      : 'Analysis was already run recently (10-minute cooldown).'
    snackbar.value = true
    await fetchAll()
  } catch (err) {
    snackbarColor.value = 'error'
    snackbarMessage.value = err?.response?.data?.detail || 'Unable to run analysis.'
    snackbar.value = true
  } finally {
    running.value = false
  }
}

function openAck(item) {
  selected.value = item
  ackNote.value = ''
  ackError.value = ''
  ackDialog.value = true
}

async function confirmAck() {
  ackLoading.value = true
  ackError.value = ''
  try {
    await api.post('smart-hospital/predictions/acknowledge/', {
      snapshot_id: selected.value.id,
      note: ackNote.value,
    })
    ackDialog.value = false
    snackbarColor.value = 'success'
    snackbarMessage.value = 'Recommendation acknowledged.'
    snackbar.value = true
    await fetchAll()
  } catch (err) {
    ackError.value = err?.response?.data?.detail || 'Unable to acknowledge.'
  } finally {
    ackLoading.value = false
  }
}

onMounted(fetchAll)
</script>

<style scoped>
.sh-meta-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 10px; }
.sh-meta-item { display: inline-flex; align-items: center; gap: 5px; font-size: 0.78rem; color: var(--sh-text-muted); }
.sh-meta-item strong { color: var(--sh-text); font-weight: 600; }
.sh-meta-item :deep(.v-icon) { color: var(--sh-primary); }
.sh-meta-sep { color: var(--sh-text-subtle); }

.sh-disclaimer {
  padding: 11px 14px;
  border: 1px solid rgba(6, 182, 212, 0.22);
  border-left: 3px solid var(--sh-cyan);
  border-radius: var(--sh-radius-sm);
  background: rgba(6, 182, 212, 0.06);
  font-size: 0.8rem; line-height: 1.5; color: var(--sh-text-muted);
}
.sh-disclaimer :deep(.v-icon) { color: var(--sh-cyan); flex: none; }
.sh-disclaimer-note { color: var(--sh-text-subtle); margin-top: 3px; }

.sh-card-head {
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;
  gap: 12px; padding: 16px 20px; border-bottom: 1px solid var(--sh-border);
}
.sh-panel-caption { font-size: 0.73rem; color: var(--sh-text-subtle); margin-top: 3px; }
.sh-risk-title strong { font-size: 0.875rem; }
.sh-risk-panels :deep(.v-expansion-panel) {
  background: var(--sh-surface-subtle) !important;
  border: 1px solid var(--sh-border) !important;
  border-radius: var(--sh-radius-sm) !important;
  margin-bottom: 8px;
}
.sh-risk-panels :deep(.v-expansion-panel:last-child) { margin-bottom: 0; }
.sh-risk-panels :deep(.v-expansion-panel-title) { min-height: 52px; padding: 10px 16px; }
.sh-risk-panels :deep(.v-expansion-panel-text__wrapper) { padding: 4px 16px 16px; }
.sh-explanation { padding-left: 20px; margin: 4px 0 14px; font-size: 0.85rem; line-height: 1.65; color: var(--sh-text-muted); }
.sh-explanation li + li { margin-top: 4px; }

.sh-clean-list :deep(.v-list-item) { border-bottom: 1px solid var(--sh-border); padding: 8px 4px; }
.sh-clean-list :deep(.v-list-item:last-child) { border-bottom: none; }
.sh-list-icon { color: var(--sh-primary); margin-right: 12px !important; }

.sh-dialog-head { border-bottom: 1px solid var(--sh-border); }
.sh-ack-target { padding: 10px 12px; border-radius: var(--sh-radius-sm); background: var(--sh-surface-subtle); font-size: 0.875rem; }

.sh-empty--compact { padding: 24px 16px; gap: 4px; }
.sh-empty-title { font-size: 0.86rem; font-weight: 600; color: var(--sh-text); }
.sh-empty-copy { font-size: 0.78rem; color: var(--sh-text-muted); line-height: 1.45; }
</style>
