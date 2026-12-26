<template>
  <v-card>
    <div class="sh-section-head">
      <div>
        <div class="sh-section-title">Status History</div>
        <div class="sh-section-sub">Operational status periods recorded for this equipment</div>
      </div>
      <span v-if="plages.length" class="sh-count sh-numeric">{{ plages.length }} change(s)</span>
    </div>
    <v-divider />

    <v-card-text class="pa-4">
      <!-- Loading -->
      <div v-if="loading" class="d-flex flex-column gap-3">
        <div class="sh-skeleton" style="height: 34px" />
        <div class="sh-skeleton" style="height: 130px" />
      </div>

      <!-- Error -->
      <v-alert v-else-if="erreur" type="error" variant="tonal" density="compact">
        Unable to load the status history.
      </v-alert>

      <!-- Empty -->
      <div v-else-if="!plages.length" class="sh-empty">
        <div class="sh-empty-icon"><v-icon size="22">mdi-chart-timeline-variant</v-icon></div>
        <div class="sh-section-title">No status history</div>
        <div class="text-body-2">No status history available for this equipment.</div>
      </div>

      <template v-else>
        <!-- Date range filter -->
        <div class="d-flex flex-wrap align-center gap-2 mb-3">
          <v-text-field
            v-model="filtreDebut"
            type="date"
            label="From"
            density="compact"
            variant="outlined"
            hide-details
            clearable
            :max="filtreFin || undefined"
            style="max-width: 170px; min-width: 140px"
          />
          <v-text-field
            v-model="filtreFin"
            type="date"
            label="To"
            density="compact"
            variant="outlined"
            hide-details
            clearable
            :min="filtreDebut || undefined"
            style="max-width: 170px; min-width: 140px"
          />
          <v-btn variant="text" color="primary" size="small" @click="toutVoir">View all</v-btn>
        </div>

        <div v-if="!series.length" class="sh-empty">
          <div class="sh-empty-icon"><v-icon size="22">mdi-calendar-range</v-icon></div>
          <div class="text-body-2">No statuses recorded for this period.</div>
        </div>

        <template v-else>
          <div class="sh-chart-scroll">
            <apexchart
              type="rangeBar"
              height="160"
              :width="chartWidth"
              :options="chartOptions"
              :series="series"
            />
          </div>
          <div class="text-caption text-center mt-1 sh-hint">
            <v-icon size="13" class="mr-1">mdi-gesture-swipe-horizontal</v-icon>
            Scroll horizontally to view the entire period
          </div>

          <!-- Chronological status log -->
          <v-divider class="my-3" />
          <div class="sh-log">
            <div v-for="(entry, idx) in historique" :key="idx" class="sh-log-row">
              <span class="sh-log-dot" :style="{ background: statusColor(entry.statut) }" />
              <span
                class="sh-badge"
                :class="statusBadge(entry.statut)"
              >
                {{ STATUTS_CONFIG[entry.statut]?.label ?? entry.statut }}
              </span>
              <span class="sh-log-date sh-numeric">{{ formatMoment(entry.dateChangement) }}</span>
              <span class="sh-log-period text-caption">
                {{ idx < historique.length - 1 ? `until ${formatMoment(historique[idx + 1].dateChangement)}` : 'Current' }}
              </span>
            </div>
          </div>
        </template>
      </template>
    </v-card-text>
  </v-card>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useApi }       from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';

// ── Props ────────────────────────────────────────────────────────────────────
const props = defineProps({
  equipementId: {
    type: [Number, String],
    required: true,
  },
});

// ── Constantes ───────────────────────────────────────────────────────────────
const STATUTS_CONFIG = {
  EN_FONCTIONNEMENT: { label: 'Operational', couleur: '#059669', badge: 'sh-badge--success' },
  DEGRADE:           { label: 'Degraded',    couleur: '#d97706', badge: 'sh-badge--warning' },
  A_LARRET:          { label: 'Stopped',     couleur: '#e11d48', badge: 'sh-badge--danger' },
  HORS_SERVICE:      { label: 'Out of service', couleur: '#64748b', badge: 'sh-badge--neutral' },
};

const statusBadge = (code) => STATUTS_CONFIG[code]?.badge ?? 'sh-badge--neutral';
const statusColor = (code) => STATUTS_CONFIG[code]?.couleur ?? '#94a3b8';
const formatMoment = (value) => {
  const d = new Date(value);
  return isNaN(d.getTime())
    ? (value || 'Not recorded')
    : d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: '2-digit' });
};

// ── État ─────────────────────────────────────────────────────────────────────
const historiqueApi = useApi(API_BASE_URL);
const loading       = ref(true);
const erreur        = ref(false);
const historique    = ref([]);

const filtreDebut = ref(null);
const filtreFin   = ref(null);

// ── Chargement ───────────────────────────────────────────────────────────────
const fetchHistorique = async () => {
  loading.value = true;
  erreur.value  = false;
  try {
    historique.value = await historiqueApi.get(
      `equipements/${props.equipementId}/historique_statuts/`
    );
  } catch {
    erreur.value = true;
  } finally {
    loading.value = false;
  }
};

// ── Calcul des plages de temps ────────────────────────────────────────────────
const plages = computed(() => {
  if (!historique.value.length) return [];
  return historique.value.map((entry, i) => {
    const debut = new Date(entry.dateChangement).getTime();
    const fin   = i < historique.value.length - 1
      ? new Date(historique.value[i + 1].dateChangement).getTime()
      : Date.now();
    return { statut: entry.statut, debut, fin };
  });
});

// ── Bornes visibles selon le filtre ──────────────────────────────────────────
const limiteMin = computed(() =>
  filtreDebut.value
    ? new Date(filtreDebut.value).getTime()
    : plages.value.length ? Math.min(...plages.value.map(p => p.debut)) : null
);
const limiteMax = computed(() =>
  filtreFin.value
    ? new Date(filtreFin.value + 'T23:59:59').getTime()
    : Date.now()
);

// Plage minimale de l'axe (1 jour) pour éviter un axe dégénéré
const UN_JOUR_MS = 24 * 60 * 60 * 1000;

const axisMin = computed(() => {
  if (limiteMin.value == null || limiteMax.value == null) return undefined;
  const span = limiteMax.value - limiteMin.value;
  if (span < UN_JOUR_MS) {
    return limiteMin.value - (UN_JOUR_MS - span) / 2;
  }
  return limiteMin.value;
});

const axisMax = computed(() => {
  if (limiteMin.value == null || limiteMax.value == null) return undefined;
  const span = limiteMax.value - limiteMin.value;
  if (span < UN_JOUR_MS) {
    return limiteMax.value + (UN_JOUR_MS - span) / 2;
  }
  return limiteMax.value;
});

// ── Plages filtrées ───────────────────────────────────────────────────────────
const plagesFiltrees = computed(() => {
  if (!filtreDebut.value && !filtreFin.value) return plages.value;
  return plages.value.filter(p =>
    p.fin >= limiteMin.value && p.debut <= limiteMax.value
  );
});

// ── Séries ApexCharts ─────────────────────────────────────────────────────────
const series = computed(() => {
  const parStatut = {};
  plagesFiltrees.value.forEach(({ statut, debut, fin }) => {
    const debutAffiche = Math.max(debut, limiteMin.value);
    const finAffiche   = Math.min(fin,   limiteMax.value);
    if (!parStatut[statut]) parStatut[statut] = [];
    parStatut[statut].push({ x: 'Status', y: [debutAffiche, finAffiche] });
  });
  return Object.entries(parStatut).map(([statut, data]) => ({
    name:  STATUTS_CONFIG[statut]?.label  ?? statut,
    color: STATUTS_CONFIG[statut]?.couleur ?? '#94a3b8',
    data,
  }));
});

// ── Largeur du graphique proportionnelle à la durée ──────────────────────────
const chartWidth = computed(() => {
  if (!limiteMin.value || !limiteMax.value) return 800;
  const mois = (limiteMax.value - limiteMin.value) / (30 * 24 * 60 * 60 * 1000);
  return Math.max(800, Math.round(mois * 150));
});

// ── Réinitialiser ─────────────────────────────────────────────────────────────
const toutVoir = () => {
  filtreDebut.value = null;
  filtreFin.value   = null;
};

// ── Options du graphique ──────────────────────────────────────────────────────
const chartOptions = computed(() => ({
  chart: {
    type:    'rangeBar',
    toolbar: { show: false },
    zoom:    { enabled: false },
    fontFamily: 'var(--sh-font)',
  },
  plotOptions: {
    bar: {
      horizontal:        true,
      barHeight:         '50%',
      rangeBarGroupRows: false,
      borderRadius:      3,
    },
  },
  xaxis: {
    type: 'datetime',
    min:  axisMin.value ?? undefined,
    max:  axisMax.value ?? undefined,
    tickAmount: 6,
    labels: {
      style: { colors: '#64748b', fontSize: '11px' },
      datetimeUTC: false,
      datetimeFormatter: {
        year:  'yyyy',
        month: 'MMM yyyy',
        day:   'dd MMM',
        hour:  'HH:mm',
      },
    },
    axisBorder: { show: false },
    axisTicks: { show: false },
  },
  yaxis: { show: false },
  legend: { show: true, position: 'bottom', fontSize: '11px', labels: { colors: '#64748b' } },
  tooltip: {
    x: { format: 'dd MMM yyyy HH:mm' },
    y: { title: { formatter: () => '' } },
  },
  grid: { borderColor: '#e2e8f0', padding: { left: 10, right: 10 } },
}));

onMounted(fetchHistorique);
</script>

<style scoped>
.sh-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 14px 18px 12px;
}
.sh-section-sub {
  font-size: 0.75rem;
  color: var(--sh-text-subtle);
  margin-top: 2px;
}
.sh-count {
  font-size: 0.72rem;
  color: var(--sh-text-muted);
  background: var(--sh-surface-subtle);
  border: 1px solid var(--sh-border);
  padding: 2px 8px;
  border-radius: 6px;
}
.sh-chart-scroll {
  overflow-x: auto;
  overflow-y: hidden;
  width: 100%;
}
.sh-hint {
  color: var(--sh-text-subtle);
}
.sh-log {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 220px;
  overflow-y: auto;
}
.sh-log-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.8rem;
}
.sh-log-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex: none;
}
.sh-log-date {
  color: var(--sh-text);
  font-weight: 500;
}
.sh-log-period {
  color: var(--sh-text-subtle);
  margin-left: auto;
}
</style>
