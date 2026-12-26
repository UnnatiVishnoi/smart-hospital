<template>
  <v-card elevation="2" class="mb-4 pa-4">
    <div class="d-flex flex-wrap align-center justify-space-between mb-3">
      <div>
        <h2 class="text-h6 font-weight-bold">SmartHospital Intelligence</h2>
        <p class="text-caption text-medium-emphasis mb-0">
          Biomedical equipment alerts, calibration reminders and quick tools
        </p>
      </div>
      <div class="d-flex flex-wrap gap-2">
        <v-btn size="small" color="primary" prepend-icon="mdi-robot-outline" :to="{ name: 'AiAssistant' }">
          Ask AI Assistant
        </v-btn>
        <v-btn size="small" variant="tonal" prepend-icon="mdi-qrcode-scan" :to="{ name: 'QrScan' }">
          Scan QR
        </v-btn>
      </div>
    </div>

    <v-row dense>
      <!-- High-risk alerts -->
      <v-col cols="12" md="4">
        <div class="text-caption font-weight-bold text-medium-emphasis mb-2">HIGH-RISK EQUIPMENT</div>
        <v-list v-if="highRisk.length" density="compact" class="pa-0">
          <v-list-item v-for="item in highRisk.slice(0, 3)" :key="item.id" :to="item.profile_url">
            <template #prepend><v-icon color="error" size="18">mdi-alert-octagon</v-icon></template>
            <v-list-item-title class="text-body-2">{{ item.designation }}</v-list-item-title>
            <v-list-item-subtitle class="text-caption">
              {{ item.risk_level }} · {{ item.failure_count }} failures
            </v-list-item-subtitle>
          </v-list-item>
        </v-list>
        <div v-else class="text-body-2 text-medium-emphasis">No high-risk equipment flagged.</div>
      </v-col>

      <!-- Equipment requiring maintenance -->
      <v-col cols="12" md="4">
        <div class="text-caption font-weight-bold text-medium-emphasis mb-2">EQUIPMENT REQUIRING MAINTENANCE</div>
        <v-list v-if="dueMaintenance.length" density="compact" class="pa-0">
          <v-list-item v-for="item in dueMaintenance.slice(0, 3)" :key="item.equipment_id" :to="item.profile_url">
            <template #prepend><v-icon color="warning" size="18">mdi-wrench-clock</v-icon></template>
            <v-list-item-title class="text-body-2">{{ item.designation }}</v-list-item-title>
            <v-list-item-subtitle class="text-caption">
              {{ item.overdue_pm_count }} overdue preventive task(s)
            </v-list-item-subtitle>
          </v-list-item>
        </v-list>
        <div v-else class="text-body-2 text-medium-emphasis">No overdue preventive maintenance.</div>
      </v-col>

      <!-- Calibration reminders -->
      <v-col cols="12" md="4">
        <div class="text-caption font-weight-bold text-medium-emphasis mb-2">CALIBRATION REMINDERS</div>
        <v-list v-if="calibrations.length" density="compact" class="pa-0">
          <v-list-item v-for="c in calibrations.slice(0, 3)" :key="c.equipment_id"
                       :to="`/EquipmentDetail/${c.equipment_id}`">
            <template #prepend>
              <v-icon :color="c.status === 'overdue' ? 'error' : 'warning'" size="18">mdi-certificate</v-icon>
            </template>
            <v-list-item-title class="text-body-2">{{ c.designation }}</v-list-item-title>
            <v-list-item-subtitle class="text-caption">
              {{ c.status === 'overdue' ? 'Overdue' : 'Due' }} {{ c.next_calibration_date }}
            </v-list-item-subtitle>
          </v-list-item>
        </v-list>
        <div v-else class="text-body-2 text-medium-emphasis">No upcoming calibration reminders.</div>
      </v-col>
    </v-row>

    <div class="d-flex flex-wrap gap-2 mt-3">
      <v-btn size="x-small" variant="text" :to="{ name: 'PredictiveMaintenance' }">
        Open Predictive Maintenance →
      </v-btn>
      <v-btn size="x-small" variant="text" :to="{ name: 'QrTracking' }">
        Manage QR Labels →
      </v-btn>
    </div>
  </v-card>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const store = useStore()
const api = useApi(API_BASE_URL)
const overview = ref({})
const equipment = ref([])
const calibrations = ref([])

const highRisk = computed(() => overview.value.high_risk_equipment || [])
const dueMaintenance = computed(() => equipment.value.filter((e) => e.overdue_pm_count > 0))

onMounted(async () => {
  try {
    const jobs = []
    if (store.getters.hasPermission('sh:prediction.view')) {
      jobs.push(
        api.get('smart-hospital/predictions/overview/').then((r) => { overview.value = r }).catch(() => {}),
        api.get('smart-hospital/predictions/equipment/').then((r) => { equipment.value = r.results || [] }).catch(() => {}),
      )
    }
    if (store.getters.hasPermission('eq:viewList')) {
      jobs.push(
        api.get('smart-hospital/calibration/due/').then((r) => { calibrations.value = r.results || [] }).catch(() => {}),
      )
    }
    await Promise.all(jobs)
  } catch { /* dashboard remains usable if SmartHospital data is unavailable */ }
})
</script>
