<template>
  <v-card>
    <div class="sh-section-head">
      <div>
        <div class="sh-section-title">Corrective Maintenance KPIs</div>
        <div class="sh-section-sub">Reliability indicators computed from recorded work orders</div>
      </div>
    </div>
    <v-divider />

    <v-card-text class="pa-4">
      <!-- Loading -->
      <div v-if="loading" class="d-flex gap-3 flex-wrap">
        <div v-for="n in 3" :key="n" class="sh-kpi-skeleton">
          <div class="sh-skeleton" style="height: 12px; width: 55%" />
          <div class="sh-skeleton" style="height: 30px; width: 40%; margin-top: 14px" />
          <div class="sh-skeleton" style="height: 10px; width: 70%; margin-top: 12px" />
        </div>
      </div>

      <!-- Error -->
      <v-alert v-else-if="erreur" type="error" variant="tonal" density="compact" class="mb-0">
        Unable to load the KPIs.
      </v-alert>

      <!-- KPIs -->
      <div v-else class="d-flex gap-3 flex-wrap">
        <div class="sh-kpi">
          <div class="sh-stat-label">
            <v-icon size="15">mdi-alert-circle-outline</v-icon>
            Number of failures
          </div>
          <div class="sh-stat-value sh-numeric">{{ kpi.nombre_pannes ?? 'Not recorded' }}</div>
          <div class="sh-stat-foot">Corrective interventions on record</div>
        </div>

        <div class="sh-kpi">
          <div class="sh-stat-label">
            <v-icon size="15">mdi-timer-sand</v-icon>
            MTBF (hours)
            <v-tooltip activator="parent" location="bottom">
              Mean time between failures
            </v-tooltip>
          </div>
          <div class="sh-stat-value sh-numeric">
            {{ kpi.mtbf_heures !== null && kpi.mtbf_heures !== undefined ? kpi.mtbf_heures : 'Not recorded' }}
          </div>
          <div class="sh-stat-foot">Mean time between failures</div>
        </div>

        <div class="sh-kpi">
          <div class="sh-stat-label">
            <v-icon size="15">mdi-wrench-clock</v-icon>
            MTTR (hours)
            <v-tooltip activator="parent" location="bottom">
              Mean time to repair
            </v-tooltip>
          </div>
          <div class="sh-stat-value sh-numeric">
            {{ kpi.mttr_heures !== null && kpi.mttr_heures !== undefined ? kpi.mttr_heures : 'Not recorded' }}
          </div>
          <div class="sh-stat-foot">Mean time to repair</div>
        </div>
      </div>

      <p v-if="!loading && !erreur && kpi.mttr_heures === null && kpi.nombre_pannes > 0"
        class="text-caption sh-hint mt-3 mb-0">
        * MTTR cannot be calculated: no closed work order has both a start date
        and an end date recorded.
      </p>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useApi }         from '@/composables/useApi';
import { API_BASE_URL }   from '@/utils/constants';

// ── Props ────────────────────────────────────────────────────────────────────
const props = defineProps({
  equipementId: {
    type: [Number, String],
    required: true,
  },
});

// ── État ─────────────────────────────────────────────────────────────────────
const kpiApi  = useApi(API_BASE_URL);
const loading = ref(true);
const erreur  = ref(false);
const kpi     = ref({ nombre_pannes: 0, mtbf_heures: null, mttr_heures: null });

// ── Chargement des KPI ───────────────────────────────────────────────────────
const fetchKpi = async () => {
  loading.value = true;
  erreur.value  = false;
  try {
    const response = await kpiApi.get(`equipements/${props.equipementId}/kpi/`);
    kpi.value = response;
  } catch {
    erreur.value = true;
  } finally {
    loading.value = false;
  }
};

onMounted(fetchKpi);
</script>

<style scoped>
.sh-section-head {
  padding: 14px 18px 12px;
}
.sh-section-sub {
  font-size: 0.75rem;
  color: var(--sh-text-subtle);
  margin-top: 2px;
}
.sh-kpi, .sh-kpi-skeleton {
  flex: 1 1 180px;
  min-width: 160px;
  padding: 14px 16px;
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  background: var(--sh-surface-subtle);
}
.sh-kpi .sh-stat-label {
  color: var(--sh-text-muted);
}
.sh-kpi .sh-stat-value {
  font-size: 1.5rem;
  margin-top: 8px;
  color: var(--sh-text);
}
.sh-hint {
  color: var(--sh-text-subtle);
}
</style>
