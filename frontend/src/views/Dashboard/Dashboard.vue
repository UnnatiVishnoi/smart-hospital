<template>
  <v-container fluid class="sh-page pa-0">
    <!-- Command centre header -->
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Command Centre · {{ todayLabel }}</div>
        <h1 class="sh-title">Biomedical Engineering Overview</h1>
        <p class="sh-subtitle">Live operational status, maintenance workload and clinical equipment intelligence.</p>
      </div>
      <div class="d-flex flex-wrap gap-2">
        <v-btn v-if="$store.getters.hasPermission('sh:assistant.use')" color="primary" size="small"
          prepend-icon="mdi-robot-outline" :to="{ name: 'AiAssistant' }">Ask AI Assistant</v-btn>
        <v-btn v-if="$store.getters.hasPermission('sh:qr.scan')" variant="outlined" size="small"
          prepend-icon="mdi-qrcode-scan" :to="{ name: 'QrScan' }">Scan QR</v-btn>
        <v-btn v-if="isResponsableGmao" variant="outlined" size="small"
          prepend-icon="mdi-database-import-outline" :loading="seeding" @click="showSeedConfirm = true">
          Load Demo Data
        </v-btn>
        <v-btn v-if="$store.getters.hasPermission('mp:create')" variant="tonal" size="small"
          prepend-icon="mdi-calculator-variant" :loading="forcing" @click="forcerCalcul">
          Recalculate Preventive Work Orders
        </v-btn>
      </div>
    </div>

    <!-- KPI strip -->
    <v-row dense class="mb-4">
      <v-col v-for="k in kpis" :key="k.label" cols="6" md="4" lg="3">
        <v-card class="sh-stat sh-hoverable" :to="k.to || undefined">
          <div class="sh-stat-label">
            <v-icon :icon="k.icon" size="16" :color="k.color || 'primary'" />
            {{ k.label }}
          </div>
          <div class="sh-stat-value" :style="{ color: k.color || 'var(--sh-text)' }">{{ k.value }}</div>
          <div class="sh-stat-foot">{{ k.foot }}</div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Visualizations -->
    <v-row dense class="mb-4">
      <v-col cols="12" md="4">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Equipment Status</span>
            <span class="text-caption text-medium-emphasis">{{ equipment.length }} devices</span>
          </div>
          <div v-if="statusSeries.some((v) => v > 0)">
            <apexchart type="donut" height="220" :options="donutOptions" :series="statusSeries" />
          </div>
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-chart-donut" /></div>
            <div class="text-body-2">No equipment registered</div>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Maintenance Trends</span>
            <span class="text-caption text-medium-emphasis">Historical</span>
          </div>
          <apexchart v-if="trendLabels.length" type="bar" height="220"
            :options="trendOptions" :series="trendSeries" />
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-chart-bar" /></div>
            <div class="text-body-2">No historical maintenance activity</div>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Maintenance Costs</span>
            <span class="text-caption text-medium-emphasis">Confirmed consumables</span>
          </div>
          <apexchart v-if="trendLabels.length" type="area" height="220"
            :options="costOptions" :series="costSeries" />
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-currency-usd" /></div>
            <div class="text-body-2">No confirmed cost records</div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <v-row dense class="mb-4">
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Equipment by Department</span>
            <span class="text-caption text-medium-emphasis">{{ departmentLabels.length }} department(s)</span>
          </div>
          <apexchart v-if="departmentLabels.length" type="bar" height="210"
            :options="departmentOptions" :series="departmentSeries" />
          <div v-else class="sh-empty py-7">
            <div class="sh-empty-icon"><v-icon icon="mdi-office-building-outline" /></div>
            <div class="text-body-2">No department data</div>
          </div>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Technician Workload</span>
            <span class="text-caption text-medium-emphasis">Assigned work orders</span>
          </div>
          <apexchart v-if="technicianLabels.length" type="bar" height="210"
            :options="technicianOptions" :series="technicianSeries" />
          <div v-else class="sh-empty py-7">
            <div class="sh-empty-icon"><v-icon icon="mdi-account-hard-hat" /></div>
            <div class="text-body-2">No technician assignments recorded</div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Alerts, timeline, recent activity -->
    <v-row dense class="mb-4">
      <v-col cols="12" md="4">
        <v-card class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Critical Alerts</span>
            <span class="sh-badge sh-badge--danger">{{ alerts.length }}</span>
          </div>
          <v-list v-if="alerts.length" density="compact" class="pa-0">
            <v-list-item v-for="(a, i) in alerts.slice(0, 6)" :key="i" :to="a.to" class="px-0">
              <template #prepend><v-icon :icon="a.icon" :color="a.color" size="18" class="mr-3" /></template>
              <v-list-item-title class="text-body-2 font-weight-medium">{{ a.title }}</v-list-item-title>
              <v-list-item-subtitle class="text-caption">{{ a.subtitle }}</v-list-item-subtitle>
            </v-list-item>
          </v-list>
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-shield-check-outline" /></div>
            <div class="text-body-2">No critical alerts</div>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Upcoming Maintenance</span>
            <v-btn v-if="$store.getters.hasPermission('menu:calendar')" variant="text" size="small"
              :to="{ name: 'Calendar' }">Calendar</v-btn>
          </div>
          <v-list v-if="upcomingMaintenance.length" density="compact" class="pa-0">
            <v-list-item v-for="(m, i) in upcomingMaintenance.slice(0, 6)" :key="i"
              :to="m.to || undefined" class="px-0">
              <template #prepend><v-icon icon="mdi-calendar-clock" :color="m.overdue ? 'error' : 'primary'" size="18" class="mr-3" /></template>
              <v-list-item-title class="text-body-2 font-weight-medium">{{ m.title }}</v-list-item-title>
              <v-list-item-subtitle class="text-caption">{{ m.subtitle }}</v-list-item-subtitle>
            </v-list-item>
          </v-list>
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-calendar-check-outline" /></div>
            <div class="text-body-2">No scheduled maintenance</div>
          </div>
        </v-card>
      </v-col>

      <v-col cols="12" md="4">
        <v-card class="pa-4 h-100">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">AI Insight</span>
            <v-btn v-if="$store.getters.hasPermission('sh:assistant.use')" variant="text" size="small"
              :to="{ name: 'AiAssistant' }">Open Assistant</v-btn>
          </div>
          <template v-if="latestAiInsight">
            <div class="text-body-2" style="white-space: pre-line; max-height: 190px; overflow-y: auto;">
              {{ latestAiInsight.content }}
            </div>
            <div class="text-caption text-medium-emphasis mt-3">
              From your latest assistant conversation
            </div>
          </template>
          <div v-else class="sh-empty py-8">
            <div class="sh-empty-icon"><v-icon icon="mdi-robot-outline" /></div>
            <div class="text-body-2">No AI insights generated yet</div>
            <div class="text-caption">Ask the assistant about your equipment to see results here.</div>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <!-- Recent work orders & breakdowns -->
    <v-row dense>
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Recent Work Orders</span>
            <v-btn v-if="$store.getters.hasPermission('bt:viewList')" variant="text" size="small"
              :to="{ name: 'InterventionList' }">View all</v-btn>
          </div>
          <v-data-table :headers="btHeaders" :items="recentWorkOrders" :items-per-page="5"
            hide-default-footer dense no-data-text="No work orders yet">
            <template #item.statut="{ item }">
              <span class="sh-badge" :class="statusBadge(item.statut)">{{ item.statut }}</span>
            </template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-arrow-right" size="x-small" variant="text"
                :to="{ name: 'InterventionDetail', params: { id: item.id } }" />
            </template>
          </v-data-table>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card class="pa-4">
          <div class="d-flex align-center justify-space-between mb-3">
            <span class="sh-section-title">Recent Breakdowns</span>
            <v-btn v-if="$store.getters.hasPermission('di:viewList')" variant="text" size="small"
              :to="{ name: 'FailureList' }">View all</v-btn>
          </div>
          <v-data-table :headers="diHeaders" :items="recentBreakdowns" :items-per-page="5"
            hide-default-footer dense no-data-text="No intervention requests yet">
            <template #item.statut="{ item }">
              <span class="sh-badge" :class="statusBadge(item.statut)">{{ item.statut }}</span>
            </template>
            <template #item.actions="{ item }">
              <v-btn icon="mdi-arrow-right" size="x-small" variant="text"
                :to="{ name: 'FailureDetail', params: { id: item.id } }" />
            </template>
          </v-data-table>
        </v-card>
      </v-col>
    </v-row>

    <ConfirmationModal v-model="showSeedConfirm" type="warning" title="Load demo data"
      message="This replaces existing operational data with a demonstration dataset. Continue?"
      confirm-text="Load demo data" @confirm="seedDemoData" />
    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="4000">{{ snackbarMessage }}</v-snackbar>
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { fetchAllPages } from '@/utils/paginatedApi'
import { API_BASE_URL } from '@/utils/constants'
import ConfirmationModal from '@/components/common/ConfirmationModal.vue'

const store = useStore()
const api = useApi(API_BASE_URL)

const loading = ref(true)
const equipment = ref([])
const workOrders = ref([])
const breakdowns = ref([])
const calibrations = ref([])
const predictionOverview = ref({})
const calendarEvents = ref([])
const latestAiInsight = ref(null)

const seeding = ref(false)
const forcing = ref(false)
const showSeedConfirm = ref(false)
const snackbar = ref(false)
const snackbarColor = ref('success')
const snackbarMessage = ref('')

const isResponsableGmao = computed(() => store.getters.userRole === 'Responsable GMAO')
const todayLabel = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })

const statusOf = (eq) => eq.statut?.statut || 'UNKNOWN'
const operational = computed(() => equipment.value.filter((e) => statusOf(e) === 'EN_FONCTIONNEMENT').length)
const underMaintenance = computed(() => equipment.value.filter((e) => ['DEGRADE', 'A_LARRET', 'HORS_SERVICE'].includes(statusOf(e))).length)
const openWorkOrders = computed(() => workOrders.value.filter((b) => !['TERMINE', 'CLOTURE'].includes(b.statut)).length)
const overdueWorkOrders = computed(() => workOrders.value.filter((b) => b.statut === 'EN_RETARD').length)
const criticalAlerts = computed(() => (predictionOverview.value.high_risk_equipment || []).filter((h) => ['Critical', 'High'].includes(h.risk_level)).length)
const upcomingCalibrations = computed(() => calibrations.value.length)
const availability = computed(() => equipment.value.length
  ? Math.round((operational.value / equipment.value.length) * 100) + '%' : '—')

const kpis = computed(() => [
  { label: 'Total Equipment', value: equipment.value.length, icon: 'mdi-medical-bag', to: { name: 'EquipmentList' }, foot: 'Registered devices' },
  { label: 'Operational', value: operational.value, icon: 'mdi-check-circle-outline', color: 'var(--sh-success)', foot: 'In service' },
  { label: 'Under Maintenance', value: underMaintenance.value, icon: 'mdi-wrench-outline', color: 'var(--sh-warning)', to: { name: 'InterventionList' }, foot: 'Degraded / stopped / out of service' },
  { label: 'Critical Alerts', value: criticalAlerts.value, icon: 'mdi-alert-octagon-outline', color: 'var(--sh-danger)', to: { name: 'PredictiveMaintenance' }, foot: 'High & critical risk devices' },
  { label: 'Open Work Orders', value: openWorkOrders.value, icon: 'mdi-clipboard-list-outline', to: { name: 'InterventionList' }, foot: 'Not closed' },
  { label: 'Overdue Maintenance', value: overdueWorkOrders.value, icon: 'mdi-clock-alert-outline', color: 'var(--sh-danger)', foot: 'Past scheduled date' },
  { label: 'Upcoming Calibration', value: upcomingCalibrations.value, icon: 'mdi-certificate-outline', color: 'var(--sh-warning)', to: { name: 'Calibration' }, foot: 'Due within 90 days' },
  { label: 'Availability', value: availability.value, icon: 'mdi-chart-arc', color: 'var(--sh-primary)', foot: 'Operational / total' },
])

const statusCounts = computed(() => ({
  operational: operational.value,
  degraded: equipment.value.filter((e) => statusOf(e) === 'DEGRADE').length,
  stopped: equipment.value.filter((e) => statusOf(e) === 'A_LARRET').length,
  outOfService: equipment.value.filter((e) => statusOf(e) === 'HORS_SERVICE').length,
  unknown: equipment.value.filter((e) => statusOf(e) === 'UNKNOWN').length,
}))
const statusSeries = computed(() => Object.values(statusCounts.value))
const donutOptions = computed(() => ({
  chart: { toolbar: { show: false } },
  labels: ['Operational', 'Degraded', 'Stopped', 'Out of service', 'Unknown'],
  colors: ['#059669', '#f59e0b', '#f97316', '#e11d48', '#94a3b8'],
  legend: { position: 'bottom', fontSize: '11px' },
  stroke: { width: 2 },
  dataLabels: { enabled: false },
}))

const trends = computed(() => predictionOverview.value.trends || [])
const trendLabels = computed(() => trends.value.map((t) => t.month))
const trendSeries = computed(() => [
  { name: 'Intervention Requests', data: trends.value.map((t) => t.failures) },
  { name: 'Work Orders', data: trends.value.map((t) => t.work_orders) },
])
const trendOptions = computed(() => ({
  chart: { toolbar: { show: false }, stacked: false },
  colors: ['#0d9488', '#06b6d4'],
  legend: { position: 'bottom', fontSize: '11px' },
  xaxis: { categories: trendLabels.value },
  plotOptions: { bar: { borderRadius: 3, columnWidth: '55%' } },
}))
const costSeries = computed(() => [{ name: 'Confirmed consumable cost', data: trends.value.map((t) => Number(t.cost || 0)) }])
const costOptions = computed(() => ({
  chart: { toolbar: { show: false } },
  colors: ['#0d9488'],
  xaxis: { categories: trendLabels.value },
  stroke: { curve: 'smooth', width: 2 },
  fill: { type: 'gradient', gradient: { opacityFrom: 0.35, opacityTo: 0.02 } },
}))

const departmentStats = computed(() => {
  const map = {}
  for (const e of equipment.value) {
    const key = e.lieu?.nomLieu || 'Unassigned'
    map[key] = (map[key] || 0) + 1
  }
  return Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, 8)
})
const departmentLabels = computed(() => departmentStats.value.map((x) => x[0]))
const departmentSeries = computed(() => [{ name: 'Equipment', data: departmentStats.value.map((x) => x[1]) }])
const departmentOptions = computed(() => ({
  chart: { toolbar: { show: false } },
  colors: ['#0d9488'],
  plotOptions: { bar: { horizontal: true, borderRadius: 3, barHeight: '60%' } },
  xaxis: { categories: departmentLabels.value },
}))

const technicianStats = computed(() => {
  const map = {}
  for (const b of workOrders.value) {
    for (const u of (b.utilisateur_assigne || [])) {
      const key = `${u.prenom || ''} ${u.nomFamille || ''}`.trim() || u.nomUtilisateur
      map[key] = (map[key] || 0) + 1
    }
  }
  return Object.entries(map).sort((a, b) => b[1] - a[1]).slice(0, 8)
})
const technicianLabels = computed(() => technicianStats.value.map((x) => x[0]))
const technicianSeries = computed(() => [{ name: 'Assigned work orders', data: technicianStats.value.map((x) => x[1]) }])
const technicianOptions = computed(() => ({
  chart: { toolbar: { show: false } },
  colors: ['#0284c7'],
  plotOptions: { bar: { horizontal: true, borderRadius: 3, barHeight: '60%' } },
  xaxis: { categories: technicianLabels.value },
}))

const alerts = computed(() => {
  const list = []
  for (const h of (predictionOverview.value.high_risk_equipment || [])) {
    if (['Critical', 'High'].includes(h.risk_level)) {
      list.push({ title: `${h.risk_level} risk — ${h.designation}`, subtitle: `${h.failure_count} failures · score ${h.risk_score}/100`, icon: 'mdi-alert-octagon-outline', color: 'error', to: h.profile_url })
    }
  }
  for (const b of workOrders.value.filter((b) => b.statut === 'EN_RETARD').slice(0, 3)) {
    list.push({ title: `Overdue: ${b.nom}`, subtitle: `WO-${String(b.id).padStart(4, '0')}`, icon: 'mdi-clock-alert-outline', color: 'error', to: { name: 'InterventionDetail', params: { id: b.id } } })
  }
  return list
})

const upcomingMaintenance = computed(() => {
  const list = []
  for (const c of calibrations.value.slice(0, 4)) {
    list.push({ title: `Calibration: ${c.designation}`, subtitle: `${c.status === 'overdue' ? 'Overdue' : 'Due'} ${c.next_calibration_date}`, overdue: c.status === 'overdue', to: `/EquipmentDetail/${c.equipment_id}` })
  }
  const ordinalToDate = (v) => {
    try { return new Date(Date.UTC(1, 0, 1) + (Number(v) - 1) * 86400000).toISOString().slice(0, 10) } catch { return '—' }
  }
  for (const ev of calendarEvents.value.slice(0, 6)) {
    if (!ev.planMaintenance || ev.compteur?.type?.toUpperCase() !== 'CALENDAIRE') continue
    const dt = ordinalToDate(ev.prochaineMaintenance)
    list.push({ title: ev.planMaintenance.nom, subtitle: `${ev.equipement?.nom || 'Equipment'} · ${dt}`, overdue: new Date(dt) < new Date(), to: ev.equipement?.id ? `/EquipmentDetail/${ev.equipement.id}` : undefined })
  }
  return list.sort((a, b) => Number(a.overdue) - Number(b.overdue)).slice(0, 6)
})

const btHeaders = [
  { title: 'WO', value: 'id', width: '70px' },
  { title: 'Name', value: 'nom' },
  { title: 'Status', value: 'statut', align: 'center' },
  { title: '', value: 'actions', sortable: false, align: 'end' },
]
const diHeaders = [
  { title: 'DI', value: 'id', width: '70px' },
  { title: 'Request', value: 'nom' },
  { title: 'Status', value: 'statut', align: 'center' },
  { title: '', value: 'actions', sortable: false, align: 'end' },
]
const recentWorkOrders = computed(() => workOrders.value.slice(0, 5))
const recentBreakdowns = computed(() => breakdowns.value.slice(0, 5))
const statusBadge = (s) => ({ EN_ATTENTE: 'warning', EN_COURS: 'info', TERMINE: 'success', CLOTURE: 'neutral', EN_RETARD: 'danger', ACCEPTEE: 'success', REFUSEE: 'danger', TRANSFORMEE: 'info' }[s] || 'neutral')

async function loadAll() {
  loading.value = true
  const jobs = []
  const safe = (fn, fallback) => fn().catch(() => fallback)

  if (store.getters.hasPermission('eq:viewList')) {
    jobs.push(safe(() => fetchAllPages(api, 'equipements/'), []).then((r) => { equipment.value = r }))
    jobs.push(safe(() => api.get('smart-hospital/calibration/due/'), { results: [] }).then((r) => { calibrations.value = r.results || [] }))
  }
  if (store.getters.hasPermission('bt:viewList')) {
    jobs.push(safe(() => fetchAllPages(api, 'bons-travail/'), []).then((r) => { workOrders.value = r }))
  }
  if (store.getters.hasPermission('di:viewList')) {
    jobs.push(safe(() => fetchAllPages(api, 'demandes-intervention/'), []).then((r) => { breakdowns.value = r }))
  }
  if (store.getters.hasPermission('sh:prediction.view')) {
    jobs.push(safe(() => api.get('smart-hospital/predictions/overview/'), {}).then((r) => { predictionOverview.value = r }))
  }
  if (store.getters.hasPermission('menu:calendar')) {
    jobs.push(safe(() => api.get('maintenance/'), []).then((r) => { calendarEvents.value = Array.isArray(r) ? r : [] }))
  }
  if (store.getters.hasPermission('sh:assistant.use')) {
    jobs.push(safe(async () => {
      const convs = await api.get('smart-hospital/assistant/conversations/')
      const first = (convs.results || [])[0]
      if (!first) return null
      const msgs = await api.get(`smart-hospital/assistant/conversations/${first.id}/messages/`)
      return [...(msgs.results || [])].reverse().find((m) => m.role === 'assistant') || null
    }, null).then((r) => { latestAiInsight.value = r }))
  }
  await Promise.all(jobs)
  loading.value = false
}

async function seedDemoData() {
  seeding.value = true
  try {
    await api.post('tasks/seed-demo-data/')
    snackbarColor.value = 'success'
    snackbarMessage.value = 'Demo data loaded.'
    await loadAll()
  } catch (err) {
    snackbarColor.value = 'error'
    snackbarMessage.value = err?.response?.data?.detail || 'Unable to load demo data.'
  } finally {
    seeding.value = false
    snackbar.value = true
  }
}

async function forcerCalcul() {
  forcing.value = true
  try {
    await api.post('plans-maintenance/forcer_calcul/')
    snackbarColor.value = 'success'
    snackbarMessage.value = 'Preventive work orders recalculated.'
    await loadAll()
  } catch (err) {
    snackbarColor.value = 'error'
    snackbarMessage.value = err?.response?.data?.detail || 'Recalculation failed.'
  } finally {
    forcing.value = false
    snackbar.value = true
  }
}

onMounted(loadAll)
</script>
