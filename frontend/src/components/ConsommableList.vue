<template>
  <v-container fluid class="sh-page sh-inventory">
    <StockStatistics
      :consommables="displayedConsommables"
      :summary="stockSummary"
      :selected-filter="selectedStockFilter"
      :bt-count="btPendingCount"
      class="mb-5"
      @filter-change="selectedStockFilter = $event"
    />

    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Inventory</div>
        <h1 class="sh-title">{{ title }}</h1>
        <p class="sh-subtitle">{{ currentSubtitle }}</p>
      </div>

      <div class="sh-inventory-toolbar">
        <v-btn
          v-if="store.getters.hasPermission('mag:viewList')"
          prepend-icon="mdi-filter-variant"
          variant="tonal"
          color="primary"
          class="sh-toolbar-btn"
          @click="showMagasinFilterDialog = true"
        >
          Warehouses
          <span v-if="selectedMagasin !== null" class="sh-badge sh-badge--info ml-2">Active</span>
        </v-btn>

        <v-text-field
          v-model="searchInput"
          placeholder="Search consumables..."
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          density="compact"
          hide-details
          clearable
          class="sh-toolbar-search"
          @keydown.enter.prevent
        />
      </div>
    </div>

    <v-row align="start">
      <v-col cols="12" lg="7">
        <v-card>
          <v-data-table
            :headers="tableHeaders"
            :items="displayedConsommables"
            :loading="loading"
            :items-per-page="-1"
            hide-default-footer
            class="elevation-0"
            @click:row="(event, { item }) => $emit('row-click', item)"
          >
            <template #item.quantite="{ item }">
              <span class="sh-badge" :class="`sh-badge--${getQuantiteColor(item.quantite, item.seuilStockFaible)}`">
                <span class="sh-dot" style="background: currentColor;" />
                {{ item.quantite }}
              </span>
            </template>

            <template #no-data>
              <div class="sh-empty">
                <div class="sh-empty-icon">
                  <v-icon icon="mdi-package-variant" size="24" />
                </div>
                <div class="sh-section-title">{{ noDataText }}</div>
                <p class="sh-subtitle">Try adjusting your search or warehouse filter.</p>
              </div>
            </template>
          </v-data-table>

          <v-divider />

          <div class="pa-2">
            <ServerPaginationControls
              :page="currentPage"
              :page-size="pageSize"
              :page-count="totalPages"
              :total-items="totalItems"
              item-label-singular="consumable"
              item-label-plural="consumables"
              :reserve-fab-space="showCreateButton"
              @update:page="currentPage = $event"
              @update:page-size="pageSize = $event"
            />
          </div>
        </v-card>
      </v-col>

      <!-- Work orders awaiting parts reservation -->
      <v-col v-if="store.getters.hasPermission('stock:viewReservations')" cols="12" lg="5">
        <BTStockValidation
          ref="btStockValidationRef"
          @count-updated="btPendingCount = $event"
          @counts-updated="handleBtCountsUpdated"
          @stock-updated="handleStockUpdated"
        />
      </v-col>
    </v-row>

    <FloatingCreateButton
      :visible="showCreateButton"
      :tooltip="createButtonText"
      :elevation="8"
      @click="$emit('create')"
    />

    <v-dialog v-model="showMagasinFilterDialog" max-width="900px">
      <v-card>
        <v-card-title class="d-flex align-center justify-space-between px-5 pt-5 pb-3">
          <div>
            <div class="sh-eyebrow mb-0">Inventory filter</div>
            <div class="sh-section-title">Filter by warehouse</div>
          </div>
          <v-btn icon size="small" variant="text" @click="showMagasinFilterDialog = false">
            <v-icon>mdi-close</v-icon>
          </v-btn>
        </v-card-title>

        <v-divider />

        <v-card-text class="pa-5">
          <MagasinFilter
            v-model:selectedMagasin="selectedMagasin"
            :magasins="magasins"
            :consommables="displayedConsommables"
            @edit:magasin="handleOpenEditMagasin"
            @archive:magasin="handleOpenArchiveMagasin"
          />
        </v-card-text>

        <v-divider />

        <v-card-actions class="pa-4">
          <v-btn prepend-icon="mdi-plus" variant="text" color="primary" @click="handleCreateMagasin">
            Add warehouse
          </v-btn>
          <v-spacer />
          <v-btn variant="outlined" @click="handleCancelFilter">
            Reset
          </v-btn>
          <v-btn color="primary" variant="flat" @click="handleApplyFilter">
            Close
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <v-dialog v-model="showMagasinFormDialog" max-width="500px">
      <v-card>
        <MagasinForm
          :magasin="magasinToEdit"
          @created="handleMagasinCreated"
          @updated="handleMagasinUpdated"
          @close="showMagasinFormDialog = false"
        />
      </v-card>
    </v-dialog>

    <ConfirmationModal
      v-model="showArchiveDialog"
      type="warning"
      title="Confirm archive"
      message="Are you sure you want to archive this warehouse?\nIt will no longer be visible in the warehouse list."
      confirm-text="Archive"
      :loading="archiving"
      @confirm="archiveMagasin"
      @cancel="handleCancelArchive"
    />
  </v-container>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { useStore } from 'vuex';
import MagasinFilter from '@/components/Stock/MagasinFilter.vue';
import MagasinForm from '@/components/Forms/MagasinForm.vue';
import StockStatistics from '@/components/Stock/StockStatistics.vue';
import BTStockValidation from '@/components/Stock/BTStockValidation.vue';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';
import FloatingCreateButton from '@/components/common/FloatingCreateButton.vue';
import ServerPaginationControls from '@/components/common/ServerPaginationControls.vue';
import { useApi } from '@/composables/useApi';
import { usePaginatedList } from '@/composables/usePaginatedList';
import { API_BASE_URL } from '@/utils/constants';

const props = defineProps({
  title: {
    type: String,
    default: 'Consumables List',
  },
  createButtonText: {
    type: String,
    default: 'Add consumable',
  },
  noDataText: {
    type: String,
    default: 'No consumables found',
  },
});

const emit = defineEmits(['create', 'row-click', 'consommables-loaded']);

const consommablesApi = useApi(API_BASE_URL);
const magasinsApi = useApi(API_BASE_URL);
const archiveApi = useApi(API_BASE_URL);
const store = useStore();

const errorMessage = ref('');
const selectedMagasin = ref(null);
const selectedStockFilter = ref(null);
const showMagasinFilterDialog = ref(false);
const showMagasinFormDialog = ref(false);
const showArchiveDialog = ref(false);
const magasinToEdit = ref(null);
const magasinToArchive = ref(null);
const btPendingCount = ref(0);
const btCompletedCount = ref(0);
const btStockValidationRef = ref(null);
const archiving = ref(false);

const magasins = computed(() => magasinsApi.data.value || []);
const showCreateButton = computed(() => store.getters.hasPermission('cons:create'));

const tableHeaders = [
  { title: 'Name', key: 'designation', sortable: true },
  { title: 'Warehouse', key: 'magasin_nom' },
  { title: 'Quantity', key: 'quantite', sortable: true, align: 'center' },
];

const {
  items,
  currentPage,
  pageSize,
  totalItems,
  totalPages,
  searchQuery,
  loading,
  extra,
  fetchPage,
  handleSearch,
} = usePaginatedList({
  api: consommablesApi,
  endpoint: 'consommables/',
  initialPageSize: 10,
  buildParams: () => ({
    magasin_id: selectedMagasin.value ?? undefined,
    stock_status: selectedStockFilter.value ?? undefined,
  }),
  watchSource: () => [selectedMagasin.value ?? '', selectedStockFilter.value ?? ''],
  onFetched: (_response, normalized) => {
    emit('consommables-loaded', normalized.items);
  },
});

const searchInput = computed({
  get: () => searchQuery.value,
  set: (value) => handleSearch(value),
});

const stockSummary = computed(() => extra.value?.summary || null);

const displayedConsommables = computed(() =>
  items.value.map((consommable) => {
    let quantite = consommable.quantite_totale ?? 0;

    if (selectedMagasin.value !== null) {
      const stock = (consommable.stocks || []).find((item) => item.magasin === selectedMagasin.value);
      quantite = stock ? stock.quantite : 0;
    }

    const magasinNom = [...new Set(
      (consommable.stocks || [])
        .map((stock) => stock.magasin_nom)
        .filter(Boolean),
    )].join(', ');

    return {
      ...consommable,
      quantite,
      magasin_nom: magasinNom || '-',
    };
  }),
);

const currentSubtitle = computed(() => {
  if (selectedMagasin.value === null) {
    return `${totalItems.value} consumable(s) in total`;
  }

  const magasin = magasins.value.find((item) => item.id === selectedMagasin.value);
  return magasin ? `Warehouse: ${magasin.nom} - ${totalItems.value} consumable(s)` : '';
});

const getQuantiteColor = (quantite, seuil) => {
  if (quantite === 0) return 'danger';
  if (seuil !== null && seuil !== undefined && quantite <= seuil) return 'warning';
  return 'success';
};

const fetchMagasins = async () => {
  try {
    await magasinsApi.get('magasins/');
  } catch (error) {
    errorMessage.value = 'Error loading warehouses';
  }
};

const fetchData = async () => {
  await Promise.allSettled([fetchPage(), fetchMagasins()]);
};

const handleApplyFilter = () => {
  showMagasinFilterDialog.value = false;
};

const handleCreateMagasin = () => {
  magasinToEdit.value = null;
  showMagasinFormDialog.value = true;
};

const handleOpenEditMagasin = (magasin) => {
  magasinToEdit.value = magasin;
  showMagasinFormDialog.value = true;
};

const handleOpenArchiveMagasin = (magasin) => {
  magasinToArchive.value = magasin;
  showArchiveDialog.value = true;
};

const handleMagasinCreated = async () => {
  await fetchData();
  showMagasinFormDialog.value = false;
};

const handleMagasinUpdated = async () => {
  await fetchData();
  showMagasinFormDialog.value = false;
};

const handleCancelArchive = () => {
  showArchiveDialog.value = false;
  magasinToArchive.value = null;
};

const archiveMagasin = async () => {
  if (!magasinToArchive.value?.id) {
    showArchiveDialog.value = false;
    return;
  }

  archiving.value = true;

  try {
    await archiveApi.patch(`magasins/${magasinToArchive.value.id}/set-archive/`, { archive: true });
    await fetchData();

    if (selectedMagasin.value === magasinToArchive.value.id) {
      selectedMagasin.value = null;
    }

    showArchiveDialog.value = false;
  } catch (error) {
    errorMessage.value = 'Error archiving the warehouse';
  } finally {
    archiving.value = false;
    magasinToArchive.value = null;
  }
};

const handleCancelFilter = () => {
  selectedMagasin.value = null;
  showMagasinFilterDialog.value = false;
};

const handleBtCountsUpdated = ({ pending, completed, reserved }) => {
  btPendingCount.value = pending ?? 0;
  btCompletedCount.value = (reserved ?? completed) ?? 0;
};

const handleStockUpdated = async () => {
  await fetchPage();
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.sh-inventory-toolbar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}
.sh-toolbar-btn { flex: none; }
.sh-toolbar-search {
  min-width: 220px;
  flex: 1 1 240px;
  max-width: 340px;
}
</style>
