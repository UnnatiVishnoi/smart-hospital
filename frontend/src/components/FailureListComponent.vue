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
          <span v-if="activeViewLabel" class="sh-badge sh-badge--info">{{ activeViewLabel }}</span>
        </div>

        <div class="sh-toolbar-search">
          <span class="sh-result-count sh-numeric">{{ totalItems }} {{ totalItems === 1 ? 'request' : 'requests' }}</span>
          <v-text-field
            v-if="showSearch"
            :model-value="searchQuery"
            placeholder="Search requests…"
            prepend-inner-icon="mdi-magnify"
            density="compact"
            variant="outlined"
            clearable
            hide-details
            class="sh-search-field"
            @update:model-value="handleSearch"
            @click:clear="handleSearch('')"
          />
        </div>
      </div>

      <div v-if="title" class="sh-section-head">
        <span class="sh-section-title">{{ title }}</span>
      </div>

      <v-progress-linear v-if="loading && failures.length > 0" indeterminate color="primary" height="2" />

      <div v-if="loading && failures.length === 0" class="sh-table-skeleton" aria-label="Loading requests">
        <div class="sh-skeleton-row sh-skeleton-row--head" />
        <div v-for="i in 6" :key="i" class="sh-skeleton-row">
          <div v-for="j in 5" :key="j" class="sh-skeleton" style="height: 14px" />
        </div>
      </div>

      <v-data-table
        v-else
        :headers="tableHeaders"
        :items="failures"
        :items-per-page="-1"
        :hide-default-footer="true"
        class="sh-data-table"
        @click:row="handleRowClick"
      >
        <template #item.id="{ item }">
          <span class="sh-record-id sh-numeric">{{ formatDINumber(item.id) }}</span>
        </template>

        <template #item.commentaire="{ item }">
          <span class="sh-cell-muted" :title="item.commentaire || ''">
            {{ item.commentaire?.length > 50 ? `${item.commentaire.substring(0, 50)}...` : item.commentaire || '—' }}
          </span>
        </template>

        <template #item.statut="{ item }">
          <span v-if="item.statut" class="sh-badge" :class="`sh-badge--${failureStatusTone(item.statut)}`">
            <span class="sh-dot" style="background: currentColor" />
            {{ FAILURE_STATUS[item.statut] || item.statut }}
          </span>
          <span v-else class="sh-cell-muted">—</span>
        </template>

        <template #item.equipement="{ item }">
          {{ item.equipement?.designation || '—' }}
        </template>

        <template #no-data>
          <div class="sh-empty">
            <div class="sh-empty-icon">
              <v-icon :icon="noDataIcon" size="24" />
            </div>
            <div class="sh-section-title">{{ noDataText }}</div>
            <div class="sh-empty-hint">Try adjusting your filters or create a new intervention request.</div>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <ServerPaginationControls
      :page="currentPage"
      :page-size="pageSize"
      :page-count="totalPages"
      :total-items="totalItems"
      item-label-singular="request"
      item-label-plural="requests"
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
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import FloatingCreateButton from '@/components/common/FloatingCreateButton.vue';
import ServerPaginationControls from '@/components/common/ServerPaginationControls.vue';
import { useApi } from '@/composables/useApi';
import { usePaginatedList } from '@/composables/usePaginatedList';
import { TABLE_HEADERS, API_BASE_URL, FAILURE_STATUS } from '@/utils/constants';

const props = defineProps({
  createButtonText: {
    type: String,
    default: 'New intervention request',
  },
  noDataText: {
    type: String,
    default: 'No intervention requests recorded',
  },
  noDataIcon: {
    type: String,
    default: 'mdi-alert-circle-outline',
  },
  apiEndpoint: {
    type: String,
    default: 'demandes-intervention/',
  },
  templateHeader: {
    type: Boolean,
    default: false,
  },
  title: {
    type: String,
    default: 'Intervention Requests List',
  },
  subtitle: {
    type: String,
    default: '',
  },
  showSearch: {
    type: Boolean,
    default: true,
  },
  showCreateButton: {
    type: Boolean,
    default: true,
  },
});

const emit = defineEmits(['create', 'row-click', 'clear-error']);

const failureStatusTone = (code) => (
  {
    EN_ATTENTE: 'warning',
    ACCEPTEE: 'success',
    REFUSEE: 'danger',
    TRANSFORMEE: 'info',
  }[code] || 'neutral'
);

const api = useApi(API_BASE_URL);
const errorMessage = ref('');
const containerWidth = ref(0);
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
  if (showTout.value) return 'All requests';
  return '';
});

const formatDINumber = (id) => (id != null ? `DI-${String(id).padStart(4, '0')}` : '-');

const {
  items: failures,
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
  buildParams: () => {
    if (showAncien.value) return { vue: 'ancien' };
    if (showTout.value) return { vue: 'tout' };
    return {};
  },
  watchSource: () => [props.apiEndpoint, showAncien.value, showTout.value],
});

const resolvedErrorMessage = computed(() => errorMessage.value || paginationErrorMessage.value);

const tableHeaders = computed(() => {
  if (containerWidth.value < 860) {
    return TABLE_HEADERS.FAILURES_SUPER_LIGHT;
  }

  if (props.templateHeader || containerWidth.value < 1000) {
    return TABLE_HEADERS.FAILURES_LIGHT;
  }

  return TABLE_HEADERS.FAILURES;
});

const handleRowClick = (_event, { item }) => {
  emit('row-click', item);
};

const tableContainer = ref(null);
let resizeObserver = null;
let resizeTimeout = null;

const observeTableWidth = () => {
  resizeObserver = new ResizeObserver((entries) => {
    if (resizeTimeout) {
      clearTimeout(resizeTimeout);
    }

    resizeTimeout = setTimeout(() => {
      const entry = entries[0];
      if (entry) {
        containerWidth.value = Math.round(entry.contentRect.width);
      }
    }, 100);
  });

  const element = tableContainer.value?.$el ?? tableContainer.value;
  if (element) {
    resizeObserver.observe(element);
  }
};

onMounted(() => {
  fetchPage().catch(() => {
    errorMessage.value = 'Error loading failures';
  });

  observeTableWidth();
});

onBeforeUnmount(() => {
  if (resizeTimeout) {
    clearTimeout(resizeTimeout);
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

.sh-search-field {
  width: 280px;
  max-width: 100%;
}

.sh-result-count,
.sh-empty-hint {
  font-size: 0.78rem;
  color: var(--sh-text-muted);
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
