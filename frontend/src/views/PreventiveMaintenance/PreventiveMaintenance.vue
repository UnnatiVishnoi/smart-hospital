<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Preventive Maintenance</h1>
        <p class="sh-subtitle">Configure calendar and counter-based maintenance schedules for biomedical equipment.</p>
      </div>
      <div class="d-flex flex-wrap align-center ga-2">
        <v-btn
          color="secondary"
          variant="outlined"
          prepend-icon="mdi-calculator-variant"
          :loading="forcing"
          @click="forcerCalcul"
        >
          <span class="d-none d-sm-inline">Recalculate Preventive Work Orders</span>
          <span class="d-inline d-sm-none">Recalculate</span>
        </v-btn>
        <v-btn color="primary" prepend-icon="mdi-plus" @click="openCreateDialog(null)">
          <span class="d-none d-sm-inline">Add Preventive Maintenance</span>
          <span class="d-inline d-sm-none">Add PM</span>
        </v-btn>
      </div>
    </div>

    <!--Summary strip derived from loaded equipment and plan data -->
    <v-row dense class="mb-4">
      <v-col v-for="k in kpis" :key="k.label" cols="6" md="3">
        <v-card class="sh-stat">
          <div class="sh-stat-label">
            <span class="sh-dot" :style="{ background: k.color }" />
            {{ k.label }}
          </div>
          <div class="sh-stat-value" :style="{ color: k.color }">{{ k.value }}</div>
        </v-card>
      </v-col>
    </v-row>

    <v-card class="mb-4">
      <div class="sh-list-toolbar">
        <div class="d-flex flex-wrap align-center ga-2">
          <span class="sh-section-title">Schedules</span>
          <span class="sh-badge sh-badge--neutral sh-numeric">
            {{ loadingData ? '—' : filteredEquipments.length }} equipment
          </span>
        </div>
        <v-text-field
          v-model="search"
          prepend-inner-icon="mdi-magnify"
          placeholder="Search equipment by name or code…"
          variant="outlined"
          density="compact"
          clearable
          hide-details
          class="sh-search-field"
        />
      </div>
      <v-progress-linear v-if="loadingData && equipments.length > 0" indeterminate color="primary" height="2" />
    </v-card>

    <v-row v-if="loadingData && equipments.length === 0" dense>
      <v-col v-for="i in 6" :key="i" cols="12" md="6" lg="4">
        <v-card class="pa-4">
          <div class="sh-skeleton mb-3" style="height: 20px; width: 65%" />
          <div class="sh-skeleton mb-4" style="height: 12px; width: 40%" />
          <div class="sh-skeleton" style="height: 48px" />
        </v-card>
      </v-col>
    </v-row>

    <v-row v-else dense>
      <v-col v-for="equipment in filteredEquipments" :key="equipment.id" cols="12" md="6" lg="4">
        <v-card class="pm-card pa-4 h-100">
          <div class="d-flex align-start justify-space-between ga-2 mb-3">
            <div class="sh-card-copy">
              <div class="sh-section-title sh-truncate" :title="equipment.designation">
                {{ equipment.designation }}
              </div>
              <div class="sh-muted text-caption sh-numeric">{{ equipment.reference || '—' }}</div>
            </div>
            <v-btn
              size="small"
              color="primary"
              prepend-icon="mdi-plus"
              variant="tonal"
              @click="openCreateDialog(equipment)"
            >
              Add
            </v-btn>
          </div>

          <v-divider class="mb-3" />

          <div class="d-flex align-center justify-space-between mb-2">
            <span class="sh-meta-label">Maintenance plans</span>
            <span
              v-if="plansByEquipment[equipment.id]?.length"
              class="sh-badge sh-badge--success"
            >
              {{ plansByEquipment[equipment.id].length }} configured
            </span>
            <span v-else-if="loadingPlans[equipment.id]" class="sh-badge sh-badge--neutral">Loading…</span>
            <span v-else class="sh-badge sh-badge--neutral">None</span>
          </div>

          <div v-if="plansByEquipment[equipment.id]?.length > 0" class="d-flex flex-wrap ga-2">
            <button
              v-for="plan in plansByEquipment[equipment.id]"
              :key="plan.id"
              type="button"
              class="sh-plan-chip"
              @click="openEditDialog(plan, equipment)"
            >
              <span>{{ plan.nom }}</span>
              <v-icon size="14">mdi-pencil-outline</v-icon>
            </button>
          </div>
          <div v-else-if="!loadingPlans[equipment.id]" class="sh-empty sh-empty--compact">
            <span class="text-body-2">No maintenance plan defined</span>
          </div>
        </v-card>
      </v-col>
    </v-row>

    <v-card v-if="!loadingData && filteredEquipments.length === 0" class="mt-4">
      <div class="sh-empty">
        <div class="sh-empty-icon">
          <v-icon icon="mdi-clipboard-list-outline" size="24" />
        </div>
        <div class="sh-section-title">No equipment found</div>
        <div class="sh-muted text-body-2">Try a different search term to see preventive maintenance schedules.</div>
      </div>
    </v-card>

    <!-- Edit redirect dialog -->
    <v-dialog v-model="showEditDialog" max-width="480">
      <v-card>
        <div class="sh-dialog-head">
          <div class="sh-eyebrow">Maintenance</div>
          <div class="sh-section-title">Edit Preventive Maintenance</div>
        </div>
        <v-divider />
        <v-card-text class="pa-5">
          <p class="text-body-2 mb-4">
            To modify <strong>{{ editPlan?.nom }}</strong>,
            <template v-if="editPlan?.compteur_id">
              open the associated counter detail page.
            </template>
            <template v-else>
              open the equipment detail page to manage counters and thresholds.
            </template>
          </p>
          <v-btn block color="primary"
            :prepend-icon="editPlan?.compteur_id ? 'mdi-counter' : 'mdi-tools'"
            @click="goToCounterDetail">
            {{ editPlan?.compteur_id ? 'Open Counter' : 'Open Equipment' }}
          </v-btn>
        </v-card-text>
        <v-card-actions class="px-4 pb-4 justify-end">
          <v-btn variant="text" @click="showEditDialog = false">Close</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <!-- Creation dialog -->
    <v-dialog v-model="showDialog" max-width="820" scrollable persistent>
      <v-card>
        <div class="sh-dialog-head">
          <div class="sh-eyebrow">Maintenance</div>
          <div class="sh-section-title">
            Add Preventive Maintenance<span v-if="dialogEquipment"> · {{ dialogEquipment.designation }}</span>
          </div>
          <p class="sh-dialog-subtitle">Define the trigger, threshold and operation for this equipment.</p>
        </div>
        <v-divider />
        <v-card-text class="pa-5">
          <CreatePreventiveMaintenanceForm
            :equipments="equipments"
            :types-p-m="typesPM"
            :consumables="consumables"
            :initial-equipment-id="dialogEquipment?.id ?? null"
            @saved="onSaved"
            @cancel="showDialog = false"
          />
        </v-card-text>
      </v-card>
    </v-dialog>

    <v-snackbar v-model="snackbar" :color="snackbarColor === 'error' ? 'error' : 'success'" timeout="4000">
      {{ snackbarMessage }}
    </v-snackbar>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useApi } from '@/composables/useApi'
import { useRouter } from 'vue-router'
import { API_BASE_URL } from '@/utils/constants'
import { fetchAllPages } from '@/utils/paginatedApi'
import CreatePreventiveMaintenanceForm from './CreatePreventiveMaintenanceForm.vue'

const api = useApi(API_BASE_URL)
const router = useRouter()

const equipments     = ref([])
const typesPM        = ref([])
const consumables    = ref([])
const plansByEquipment = ref({})
const loadingData    = ref(false)
const loadingPlans   = ref({})
const search         = ref('')
const showDialog     = ref(false)
const dialogEquipment = ref(null)
const showEditDialog = ref(false)
const editPlan       = ref(null)
const editEquipment  = ref(null)
const snackbar       = ref(false)
const snackbarMessage = ref('')
const snackbarColor  = ref('success')
const forcing        = ref(false)

const notify = (message, color = 'success') => {
  snackbarMessage.value = message
  snackbarColor.value = color
  snackbar.value = true
}

const totalPlans = computed(() =>
  Object.values(plansByEquipment.value).reduce((sum, plans) => sum + (Array.isArray(plans) ? plans.length : 0), 0)
)

const equippedWithPlans = computed(() =>
  equipments.value.filter((eq) => (plansByEquipment.value[eq.id]?.length || 0) > 0).length
)

const kpis = computed(() => [
  { label: 'Equipment tracked', value: loadingData.value ? '—' : equipments.value.length, color: 'var(--sh-text)' },
  { label: 'With maintenance plan', value: loadingData.value ? '—' : equippedWithPlans.value, color: 'var(--sh-primary)' },
  { label: 'Active plans', value: loadingData.value ? '—' : totalPlans.value, color: 'var(--sh-success)' },
  { label: 'Without plan', value: loadingData.value ? '—' : equipments.value.length - equippedWithPlans.value, color: 'var(--sh-warning)' },
])

const forcerCalcul = async () => {
  if (forcing.value) return
  forcing.value = true
  try {
    const res = await api.post('plans-maintenance/forcer_calcul/')
    notify(res?.message || 'Preventive maintenance calculation completed.', 'success')
    await fetchData()
  } catch (e) {
    console.error(e)
    notify("Error calculating preventive maintenance.", 'error')
  } finally {
    setTimeout(() => { forcing.value = false }, 4000)
  }
}

const filteredEquipments = computed(() => {
  const q = search.value?.toLowerCase().trim()
  if (!q) return equipments.value
  return equipments.value.filter(e =>
    e.designation?.toLowerCase().includes(q) || e.reference?.toLowerCase().includes(q)
  )
})

const openCreateDialog = (equipment) => {
  dialogEquipment.value = equipment
  showDialog.value = true
}

const openEditDialog = (plan, equipment) => {
  editPlan.value = plan
  editEquipment.value = equipment
  showEditDialog.value = true
}

const goToCounterDetail = () => {
  showEditDialog.value = false
  if (editPlan.value.compteur_id) {
    router.push({
      name: 'CounterDetail',
      params: { id: editPlan.value.compteur_id },
      query: { from: 'preventive', equipmentId: editEquipment.value?.id }
    })
  } else {
    router.push({
      name: 'EquipmentDetail',
      params: { id: editEquipment.value?.id }
    })
  }
}

const onSaved = async (equipementId) => {
  showDialog.value = false
  notify('Preventive maintenance saved successfully.', 'success')
  const id = equipementId || dialogEquipment.value?.id
  if (id) {
    await loadPlansForEquipment(id)
  }
}

const loadPlansForEquipment = async (equipmentId) => {
  loadingPlans.value[equipmentId] = true
  try {
    const data = await api.get(`plans-maintenance/par_equipement/?equipement_id=${equipmentId}`)
    plansByEquipment.value[equipmentId] = Array.isArray(data) ? data : (data.results ?? [])
  } catch (e) {
    console.error(e)
    plansByEquipment.value[equipmentId] = []
  } finally {
    loadingPlans.value[equipmentId] = false
  }
}

const fetchData = async () => {
  loadingData.value = true
  try {
    equipments.value = await fetchAllPages(api, 'equipements/')
    equipments.value.forEach(eq => loadPlansForEquipment(eq.id))
  } catch (e) {
    console.error('Error loading equipment:', e)
  } finally {
    loadingData.value = false
  }

  try {
    const formData = await api.get('equipements/form-data/', { minimal: true })
    typesPM.value = (formData.typesPM || []).filter(
      t => t.libelle === 'Préventive conditionnelle' || t.libelle === 'Préventive systématique'
    )
    consumables.value = formData.consumables || []
  } catch (e) {
    console.error('Error loading form-data:', e)
  }
}

onMounted(fetchData)
</script>

<style scoped>
.sh-list-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--sh-border);
  background: var(--sh-surface-subtle);
}

.sh-search-field {
  width: 300px;
  max-width: 100%;
}

.sh-card-copy {
  min-width: 0;
  flex: 1;
}

.sh-truncate {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sh-muted,
.sh-meta-label {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--sh-text-muted);
}

.sh-dialog-head {
  padding: 20px 24px 16px;
}

.sh-dialog-subtitle {
  font-size: 0.85rem;
  color: var(--sh-text-muted);
  margin: 6px 0 0;
}

.sh-plan-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid rgba(6, 182, 212, 0.22);
  background: rgba(6, 182, 212, 0.12);
  color: #0891b2;
  font-family: var(--sh-font);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 140ms ease, border-color 140ms ease;
}

.sh-plan-chip:hover {
  background: rgba(6, 182, 212, 0.2);
  border-color: rgba(6, 182, 212, 0.4);
}

[data-theme='dark'] .sh-plan-chip { color: #22d3ee; }

.sh-empty--compact {
  padding: 16px 8px;
  gap: 4px;
}

@media (max-width: 720px) {
  .sh-search-field { width: 100%; }
}
</style>
