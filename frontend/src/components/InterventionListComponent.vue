<template>
  <div ref="tableContainer" class="sh-list-wrap">
    <v-alert
      v-if="resolvedErrorMessage"
      type="error"
      variant="tonal"
      density="compact"
      closable
      class="mb-4"
      @click:close="errorMessage = ''; $emit('clear-error')"
    >
      {{ resolvedErrorMessage }}
    </v-alert>

    <v-card class="sh-list-card">
      <div class="sh-list-toolbar">
        <div class="sh-toolbar-filters">
          <v-btn
            :color="showAncien ? 'primary' : undefined"
            :variant="showAncien ? 'flat' : 'outlined'"
            prepend-icon="mdi-history"
            size="small"
            @click="toggleAncien"
          >
            {{ showAncien ? 'View active' : 'Archived' }}
          </v-btn>
          <v-btn
            :color="showTout ? 'primary' : undefined"
            :variant="showTout ? 'flat' : 'outlined'"
            prepend-icon="mdi-format-list-bulleted"
            size="small"
            @click="toggleTout"
          >
            {{ showTout ? 'View active' : 'Show all' }}
          </v-btn>
          <v-select
            v-if="showStatutFilter && !showAncien && !showTout"
            v-model="selectedStatut"
            label="Status"
            :items="statutOptions"
            item-title="title"
            item-value="value"
            density="compact"
            variant="outlined"
            clearable
            hide-details
            class="sh-status-filter"
          />
          <span v-if="activeViewLabel" class="sh-badge sh-badge--info">{{ activeViewLabel }}</span>
          <slot name="filters" />
        </div>

        <div class="sh-toolbar-search">
          <span class="sh-result-count sh-numeric">
            {{ (usesLocalItems ? displayedItems.length : totalItems) }}
            {{ (usesLocalItems ? displayedItems.length : totalItems) === 1 ? 'work order' : 'work orders' }}
          </span>
          <v-text-field
            v-if="showSearch"
            :model-value="usesLocalItems ? localSearch : searchQuery"
            placeholder="Search work orders…"
            prepend-inner-icon="mdi-magnify"
            density="compact"
            variant="outlined"
            clearable
            hide-details
            class="sh-search-field"
            @update:model-value="onSearchInput"
            @click:clear="onSearchInput('')"
          />
        </div>
      </div>

      <div v-if="title || subtitle" class="sh-section-head">
        <div>
          <span v-if="title" class="sh-section-title">{{ title }}</span>
          <p v-if="subtitle" class="sh-toolbar-subtitle">{{ subtitle }}</p>
        </div>
      </div>

      <v-progress-linear v-if="loading && displayedItems.length > 0" indeterminate color="primary" height="2" />

      <div v-if="loading && displayedItems.length === 0" class="sh-table-skeleton" aria-label="Loading work orders">
        <div class="sh-skeleton-row sh-skeleton-row--head" />
        <div v-for="i in 6" :key="i" class="sh-skeleton-row">
          <div v-for="j in 5" :key="j" class="sh-skeleton" style="height: 14px" />
        </div>
      </div>

      <v-data-table
        v-else
        :headers="vuetifyHeaders"
        :items="displayedItems"
        :sort-by="defaultSortBy"
        :search="usesLocalItems && internalSearch ? localSearch : undefined"
        :items-per-page="usesLocalItems ? 10 : -1"
        :hide-default-footer="!usesLocalItems"
        class="bt-table sh-data-table"
        @click:row="onRowClick"
      >
        <template #item.id="{ item }">
          <span class="sh-record-id sh-numeric">{{ formatBTNumber(item.id) }}</span>
        </template>

        <template #item.nom="{ item }">
          <span class="bt-diagnostic-truncate" :title="item.nom || ''">
            {{ item.nom || '—' }}
          </span>
        </template>

        <template #item.date_assignation="{ item }">
          <span class="sh-numeric">{{ formatDateTime(item.date_assignation) }}</span>
        </template>

        <template #item.equipement_designation="{ item }">
          {{ item.equipement_designation || '—' }}
        </template>

        <template #item.diagnostic="{ item }">
          <span class="bt-diagnostic-truncate" :title="item.diagnostic || ''">
            {{ item.diagnostic || '—' }}
          </span>
        </template>

        <template #item.date_cloture="{ item }">
          <span class="sh-numeric">{{ item.date_cloture ? formatDateTime(item.date_cloture) : '—' }}</span>
        </template>

        <template #item.date_prevue="{ item }">
          <span class="sh-numeric">{{ item.date_prevue ? formatDateTime(item.date_prevue) : '—' }}</span>
        </template>

        <template #item.utilisateur_assigne="{ item }">
          <div v-if="item.utilisateur_assigne && item.utilisateur_assigne.length > 0" class="sh-assignees">
            <span v-for="(u, index) in item.utilisateur_assigne" :key="u?.id ?? index" class="sh-assignee-chip">
              {{ formatUserDisplay(u) }}
            </span>
          </div>
          <span v-else class="sh-cell-muted">Unassigned</span>
        </template>

        <template #item.statut="{ item }">
          <span v-if="item.statut" class="sh-badge" :class="`sh-badge--${interventionStatusTone(item.statut)}`">
            <span class="sh-dot" style="background: currentColor" />
            {{ INTERVENTION_STATUS[item.statut] || item.statut }}
          </span>
          <span v-else class="sh-cell-muted">—</span>
        </template>

        <template #no-data>
          <div class="sh-empty">
            <div class="sh-empty-icon">
              <v-icon icon="mdi-wrench-outline" size="24" />
            </div>
            <div class="sh-section-title">{{ noDataText }}</div>
            <div class="sh-empty-hint">Try adjusting your filters or create a new work order.</div>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <ServerPaginationControls
      v-if="!usesLocalItems"
      :page="currentPage"
      :page-size="pageSize"
      :page-count="totalPages"
      :total-items="totalItems"
      item-label-singular="work order"
      item-label-plural="work orders"
      :reserve-fab-space="showCreateButton"
      @update:page="currentPage = $event"
      @update:page-size="pageSize = $event"
    />

    <FloatingCreateButton
      :visible="showCreateButton"
      :tooltip="createButtonText"
      @click="$emit('create')"
    />
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useDisplay } from 'vuetify';
import FloatingCreateButton from '@/components/common/FloatingCreateButton.vue';
import ServerPaginationControls from '@/components/common/ServerPaginationControls.vue';
import { useApi } from '@/composables/useApi';
import { usePaginatedList } from '@/composables/usePaginatedList';
import { formatDateTime } from '@/utils/helpers';
import { API_BASE_URL, TABLE_HEADERS, INTERVENTION_STATUS } from '@/utils/constants';

const props = defineProps({
  title: { type: String, default: 'Work Orders List' },
  subtitle: { type: String, default: '' },
  showSearch: { type: Boolean, default: true },
  internalSearch: { type: Boolean, default: false },
  createButtonText: { type: String, default: '' },
  noDataText: { type: String, default: 'No work orders' },
  showCreateButton: { type: Boolean, default: true },
  items: { type: Array, default: null },
  fetchOnMount: { type: Boolean, default: true },
  apiEndpoint: { type: String, default: 'bons-travail/' },
  variant: {
    type: String,
    default: 'auto',
    validator: (value) => ['auto', 'mobile', 'light', 'full'].includes(value),
  },
  showStatutFilter: { type: Boolean, default: false },
  statut: { type: String, default: '' },
});

const emit = defineEmits(['row-click', 'create', 'loaded', 'clear-error']);

const { smAndDown, lgAndUp } = useDisplay();
const api = useApi(API_BASE_URL);

const errorMessage = ref('');
const localSearch = ref('');
const containerWidth = ref(0);
const tableContainer = ref(null);
const selectedStatut = ref(props.statut || '');
const showAncien = ref(false);
const showTout = ref(false);

const toggleAncien = () => {
  showAncien.value = !showAncien.value;
  if (showAncien.value) showTout.value = false;
};

const toggleTout = () => {
  showTout.value = !showTout.value;
  if (showTout.value) showAncien.value = false;
};

const activeViewLabel = computed(() => {
  if (showAncien.value) return 'Archived view';
  if (showTout.value) return 'All work orders';
  return '';
});

const formatBTNumber = (id) => (id != null ? `BT-${String(id).padStart(4, '0')}` : '-');

const interventionStatusTone = (code) => (
  {
    EN_ATTENTE: 'warning',
    EN_COURS: 'info',
    TERMINE: 'success',
    EN_RETARD: 'danger',
    CLOTURE: 'neutral',
  }[code] || 'neutral'
);

let resizeObserver = null;
let rafId = null;

const usesLocalItems = computed(() => Array.isArray(props.items));

const statutOptions = computed(() => {
  const options = [
    { value: '', title: 'All (excluding closed)' },
    { value: 'ALL', title: 'All (including closed)' },
  ];

  for (const [value, label] of Object.entries(INTERVENTION_STATUS)) {
    options.push({ value, title: label });
  }

  return options;
});

const activeStatut = computed(() => {
  if (props.showStatutFilter) {
    return String(selectedStatut.value || '').trim();
  }

  return String(props.statut || '').trim();
});

const {
  items,
  currentPage,
  pageSize,
  totalItems,
  totalPages,
  searchQuery,
  loading,
  errorMessage: paginationErrorMessage,
  fetchPage,
  handleSearch,
} = usePaginatedList({
  api,
  endpoint: () => props.apiEndpoint,
  initialPageSize: 10,
  enabled: () => !usesLocalItems.value && props.fetchOnMount,
  buildParams: () => {
    if (showAncien.value) {
      return { vue: 'ancien' };
    }

    if (showTout.value) {
      return { vue: 'tout' };
    }

    const statut = activeStatut.value;

    if (!statut) {
      return {};
    }

    if (statut === 'ALL') {
      return { cloture: true };
    }

    return {
      statut,
      cloture: statut === 'CLOTURE' ? true : undefined,
    };
  },
  watchSource: () => [props.apiEndpoint, activeStatut.value, showAncien.value, showTout.value, props.fetchOnMount],
  onFetched: (_response, normalized) => {
    emit('loaded', normalized.items);
  },
});

const resolvedErrorMessage = computed(() => errorMessage.value || paginationErrorMessage.value);

const displayedItems = computed(() => {
  if (usesLocalItems.value) {
    const list = Array.isArray(props.items) ? props.items : [];
    const statut = activeStatut.value;

    if (!statut) {
      return list.filter((item) => item && item.statut !== 'CLOTURE');
    }

    if (statut === 'ALL') {
      return list;
    }

    return list.filter((item) => item && item.statut === statut);
  }

  return items.value;
});

const onSearchInput = (value) => {
  if (usesLocalItems.value) {
    localSearch.value = typeof value === 'string' ? value : '';
  } else {
    handleSearch(value);
  }
};

const resolvedVariant = computed(() => {
  if (props.variant === 'auto') {
    if (smAndDown.value) return 'mobile';
    return lgAndUp.value ? 'full' : 'light';
  }

  return props.variant;
});

const baseHeaders = computed(() => {
  if (containerWidth.value < 860 && props.variant === 'auto') {
    return TABLE_HEADERS.INTERVENTIONS_MOBILE || [];
  }

  if (resolvedVariant.value === 'full') return TABLE_HEADERS.INTERVENTIONS || [];
  if (resolvedVariant.value === 'mobile') return TABLE_HEADERS.INTERVENTIONS_MOBILE || [];
  return TABLE_HEADERS.INTERVENTIONS_LIGHT || [];
});

const vuetifyHeaders = computed(() =>
  baseHeaders.value.map((header) => ({
    title: header.title,
    key: header.key || header.value,
    value: header.value,
    align: header.align,
    sortable: header.sortable,
    width: header.width,
    maxWidth: header.maxWidth,
  })),
);

const defaultSortBy = [{ key: 'id', order: 'desc' }];

const onRowClick = (_event, { item }) => {
  emit('row-click', item);
};

const formatUserDisplay = (user) => {
  if (!user) return '';

  const prenom = String(user.prenom || '').trim();
  const nomFamille = String(user.nomFamille || '').trim();

  if (prenom || nomFamille) {
    return `${prenom} ${nomFamille}`.trim();
  }

  return String(user.nomUtilisateur || '').trim();
};

const observeTableContainer = () => {
  if (!resizeObserver) return;

  const tableElement = tableContainer.value?.$el?.querySelector('.v-data-table') || tableContainer.value?.$el;
  if (tableElement) {
    resizeObserver.observe(tableElement);
  }
};

onMounted(() => {
  if (!usesLocalItems.value && props.fetchOnMount) {
    fetchPage().catch(() => {
      errorMessage.value = 'Error loading work orders';
    });
  } else if (usesLocalItems.value) {
    emit('loaded', displayedItems.value);
  }

  resizeObserver = new ResizeObserver((entries) => {
    if (entries?.[0]) {
      if (rafId) {
        cancelAnimationFrame(rafId);
      }

      rafId = requestAnimationFrame(() => {
        containerWidth.value = Math.round(entries[0].contentRect.width);
      });
    }
  });

  nextTick(() => {
    observeTableContainer();
  });
});

watch(
  () => props.items,
  (value) => {
    if (Array.isArray(value)) {
      emit('loaded', displayedItems.value);
    }
  },
);

onBeforeUnmount(() => {
  if (rafId) {
    cancelAnimationFrame(rafId);
  }

  if (resizeObserver) {
    resizeObserver.disconnect();
  }
});
</script>

<style scoped>
.sh-list-wrap {
  max-width: 100%;
}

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

.sh-toolbar-filters,
.sh-toolbar-search {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.sh-status-filter {
  max-width: 210px;
  min-width: 170px;
}

.sh-search-field {
  width: 280px;
  max-width: 100%;
}

.sh-result-count,
.sh-empty-hint,
.sh-toolbar-subtitle {
  font-size: 0.78rem;
  color: var(--sh-text-muted);
}

.sh-toolbar-subtitle {
  margin: 4px 0 0;
}

.sh-section-head {
  padding: 14px 16px;
  border-bottom: 1px solid var(--sh-border);
}

.sh-record-id {
  font-weight: 700;
  font-size: 0.85rem;
  color: var(--sh-primary-dark);
  letter-spacing: -0.01em;
}

.sh-cell-muted {
  color: var(--sh-text-muted);
}

.sh-assignees {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.sh-assignee-chip {
  font-size: 0.75rem;
  padding: 2px 7px;
  border-radius: 6px;
  background: var(--sh-surface-subtle);
  border: 1px solid var(--sh-border);
  color: var(--sh-text);
  white-space: nowrap;
}

.sh-table-skeleton {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.sh-skeleton-row {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 16px;
  align-items: center;
}

.sh-skeleton-row--head {
  padding-bottom: 6px;
}

.sh-skeleton-row--head .sh-skeleton {
  height: 10px;
}

.bt-diagnostic-truncate {
  display: block;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

:deep(.bt-table .v-table__wrapper > table) {
  table-layout: fixed;
  width: 100%;
  min-width: 600px;
}

:deep(.bt-table td) {
  overflow: hidden;
}

@media (max-width: 720px) {
  .sh-search-field {
    width: 100%;
  }
  .sh-toolbar-search {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
