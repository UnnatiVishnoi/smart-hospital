<template>
  <div>
    <!-- Structured toolbar: search + advanced filters -->
    <v-card class="mb-3">
      <div class="sh-toolbar">
        <div class="sh-toolbar-row">
          <v-text-field
            v-if="showSearch"
            v-model="searchInput"
            placeholder="Search code, designation…"
            aria-label="Search"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="sh-search"
            @keydown.enter.prevent
          />

          <v-select
            v-model="statusFilter"
            :items="statusOptions"
            label="Status"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="sh-filter"
          />

          <v-select
            v-model="locationFilter"
            :items="locationOptions"
            label="Location"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="sh-filter"
          />

          <v-select
            v-model="modelFilter"
            :items="modelOptions"
            label="Model"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="sh-filter"
          />

          <v-select
            v-model="manufacturerFilter"
            :items="manufacturerOptions"
            label="Manufacturer"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="sh-filter"
          />

          <div v-if="store.getters.hasPermission('eq:create')" class="sh-toolbar-actions">
            <v-btn
              variant="outlined"
              color="primary"
              prepend-icon="mdi-file-download-outline"
              size="small"
              @click="downloadTemplate"
              :loading="downloadingTemplate"
            >
              <span class="d-none d-sm-inline">Excel Template</span>
              <span class="d-inline d-sm-none">Template</span>
            </v-btn>
            <v-btn
              variant="outlined"
              color="primary"
              prepend-icon="mdi-file-upload-outline"
              size="small"
              @click="showImportDialog = true"
            >
              <span class="d-none d-sm-inline">Import from Excel</span>
              <span class="d-inline d-sm-none">Import</span>
            </v-btn>
          </div>
        </div>

        <div v-if="activeFilterChips.length" class="sh-chip-row">
          <span class="sh-chip-label">Filters</span>
          <v-chip
            v-for="chip in activeFilterChips"
            :key="chip.key"
            size="small"
            variant="tonal"
            closable
            @click:close="chip.clear"
          >
            {{ chip.label }}
          </v-chip>
          <v-btn size="small" variant="text" color="primary" @click="clearAllFilters">
            Reset all
          </v-btn>
        </div>
      </div>
    </v-card>

    <FormAlert
      v-if="errorMessage"
      :message="errorMessage"
      type="error"
      dismissible
      class="mb-3"
      @close="errorMessage = ''"
    />

    <!-- Equipment table -->
    <v-card>
      <div v-if="loading && !isInitialLoading" class="sh-progress" />

      <div class="sh-table-head">
        <div class="d-flex align-center gap-2 flex-wrap">
          <span class="sh-section-title">{{ title }}</span>
          <span class="sh-count sh-numeric">{{ tableItems.length }} shown</span>
        </div>
        <v-btn
          v-if="activeFilterChips.length"
          size="small"
          variant="text"
          color="primary"
          @click="clearAllFilters"
        >
          Clear filters
        </v-btn>
      </div>

      <!-- Initial loading skeleton -->
      <div v-if="isInitialLoading" class="pa-4">
        <div v-for="n in 6" :key="n" class="sh-skeleton-row">
          <div
            v-for="(header, idx) in tableHeaders"
            :key="header.key"
            class="sh-skeleton"
            :style="{ flex: idx === 1 ? '2' : '1', height: '14px' }"
          />
        </div>
      </div>

      <v-data-table
        v-else
        :headers="tableHeaders"
        :items="tableItems"
        density="compact"
        hide-default-footer
        :items-per-page="-1"
        class="sh-table"
        @click:row="handleRowClick"
      >
        <template #item.reference="{ item }">
          <span class="sh-code sh-numeric">{{ item.reference || "Not recorded" }}</span>
        </template>

        <template #item.designation="{ item }">
          <span class="sh-cell-primary">{{ item.designation || "Not recorded" }}</span>
        </template>

        <template #item.lieu.nomLieu="{ item }">
          <span class="sh-cell-muted">{{ item.lieu?.nomLieu || "Not recorded" }}</span>
        </template>

        <template #item.modele="{ item }">
          <span class="sh-cell-muted">{{ item.modele || "Not recorded" }}</span>
        </template>

        <template #item.statut.statut="{ item }">
          <span
            v-if="item.statut && item.statut.statut"
            class="sh-badge"
            :class="statusBadge(item.statut.statut)"
          >
            <span class="sh-dot" style="background: currentColor" />
            {{ getStatusLabel(item.statut.statut) }}
          </span>
          <span v-else class="sh-badge sh-badge--neutral">Not specified</span>
        </template>

        <template #no-data>
          <div class="sh-empty">
            <div class="sh-empty-icon"><v-icon size="24">mdi-package-variant-closed</v-icon></div>
            <div class="sh-section-title">No equipment found</div>
            <div class="text-body-2">{{ noDataText }}</div>
            <v-btn
              v-if="activeFilterChips.length"
              size="small"
              variant="text"
              color="primary"
              class="mt-1"
              @click="clearAllFilters"
            >
              Clear filters
            </v-btn>
          </div>
        </template>
      </v-data-table>
    </v-card>

    <ServerPaginationControls
      v-if="serverPagination"
      :page="currentPage"
      :page-size="pageSize"
      :page-count="totalPages"
      :total-items="totalItems"
      item-label-singular="equipment"
      item-label-plural="equipment"
      :reserve-fab-space="reserveFabSpace"
      @update:page="currentPage = $event"
      @update:page-size="pageSize = $event"
    />

    <!-- Import equipment from Excel -->
    <v-dialog v-model="showImportDialog" max-width="700" scrollable persistent>
      <v-card>
        <div class="sh-dialog-head">
          <span class="sh-section-title">Import Equipment from Excel</span>
        </div>
        <v-divider />
        <v-card-text class="pa-4">
          <p class="text-body-2 mb-4">
            Download the Excel template, fill it in with your data, then import it here.
            Any locations, manufacturers, suppliers, and families listed will be created
            automatically if they do not already exist.
          </p>

          <v-file-input
            v-model="importFile"
            label="Excel file (.xlsx)"
            accept=".xlsx"
            variant="outlined"
            density="compact"
            prepend-icon="mdi-file-excel-outline"
            :disabled="importing"
          />

          <v-alert v-if="importError" type="error" variant="tonal" density="compact" class="mt-2">
            {{ importError }}
          </v-alert>

          <div v-if="importResults.length" class="mt-4">
            <div v-for="result in importResults" :key="result.onglet" class="mb-3">
              <div class="d-flex align-center flex-wrap gap-2">
                <strong>{{ result.onglet }}</strong>
                <span class="sh-badge sh-badge--success">{{ result.crees }} created</span>
                <span class="sh-badge sh-badge--neutral">{{ result.existants_reutilises }} already existing</span>
                <span v-if="result.erreurs.length" class="sh-badge sh-badge--danger">
                  {{ result.erreurs.length }} error(s)
                </span>
              </div>
              <ul v-if="result.erreurs.length" class="text-caption text-error mt-1">
                <li v-for="(err, idx) in result.erreurs" :key="idx">
                  Row {{ err.ligne }}: {{ err.message }}
                </li>
              </ul>
            </div>
          </div>
        </v-card-text>
        <v-divider />
        <v-card-actions class="pa-4">
          <v-spacer />
          <v-btn variant="text" @click="closeImportDialog">Close</v-btn>
          <v-btn color="primary" :loading="importing" :disabled="!importFile" @click="submitImport">
            Import
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useStore } from "vuex";
import FormAlert from "@/components/common/FormAlert.vue";
import ServerPaginationControls from "@/components/common/ServerPaginationControls.vue";
import { useApi } from "@/composables/useApi";
import http from "@/composables/http";
import { getStatusLabel } from "@/utils/helpers";
import { API_BASE_URL, EQUIPMENT_STATUS } from "@/utils/constants";
import { extractItems, fetchAllPages } from "@/utils/paginatedApi";

const store = useStore();

const props = defineProps({
  title: {
    type: String,
    default: "Equipment List",
  },
  showSearch: {
    type: Boolean,
    default: true,
  },
  noDataText: {
    type: String,
    default: "No equipment found",
  },
  additionalHeaders: {
    type: Array,
    default: () => [],
  },
  tableHeaders: {
    type: Array,
    default: () => [
      { title: "CMMS Code", key: "reference", sortable: true, align: "start" },
      { title: "Name", key: "designation", sortable: true, align: "start" },
      { title: "Location", key: "lieu.nomLieu", sortable: false, align: "start" },
      { title: "Model", key: "modele", sortable: false, align: "start" },
      {
        title: "Status",
        key: "statut.statut",
        sortable: true,
        align: "start",
        sort: (a, b) => {
          const order = ["EN_FONCTIONNEMENT", "DEGRADE", "A_LARRET", "HORS_SERVICE"];
          return order.indexOf(a) - order.indexOf(b);
        },
      },
    ],
  },
  filteredItems: {
    type: Array,
    default: () => [],
  },
  getItemsBySelf: {
    type: Boolean,
    default: false,
  },
  serverPagination: {
    type: Boolean,
    default: false,
  },
  selectedLocationIds: {
    type: Array,
    default: () => [],
  },
  selectedModelIds: {
    type: Array,
    default: () => [],
  },
  reserveFabSpace: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["row-click", "equipments-loaded", "locations-loaded", "models-loaded"]);

const equipmentsApi = useApi(API_BASE_URL);
const locationsApi = useApi(API_BASE_URL);
const modelsApi = useApi(API_BASE_URL);
const importApi = useApi(API_BASE_URL);

// Import d'équipements depuis un fichier Excel
const showImportDialog = ref(false);
const importFile = ref(null);
const importing = ref(false);
const importError = ref("");
const importResults = ref([]);
const downloadingTemplate = ref(false);

const downloadTemplate = async () => {
  downloadingTemplate.value = true;
  try {
    const response = await http.get("import/equipements/template/", { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "equipment_import_template.xlsx");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch (error) {
    console.error("Error downloading the template:", error);
    errorMessage.value = "Error downloading the Excel template";
  } finally {
    downloadingTemplate.value = false;
  }
};

const closeImportDialog = () => {
  showImportDialog.value = false;
  importFile.value = null;
  importError.value = "";
  importResults.value = [];
};

const submitImport = async () => {
  const file = Array.isArray(importFile.value) ? importFile.value[0] : importFile.value;
  if (!file) return;

  importing.value = true;
  importError.value = "";
  importResults.value = [];

  const form = new FormData();
  form.append("file", file);

  try {
    const response = await importApi.post("import/equipements/", form);
    importResults.value = response?.resultats || [];
    await fetchData();
  } catch (error) {
    console.error("Error during import:", error);
    importError.value = error?.response?.data?.error || "An error occurred while importing the file.";
  } finally {
    importing.value = false;
  }
};

const errorMessage = ref("");
const currentItems = ref([]);
const currentPage = ref(1);
const pageSize = ref(25);
const totalItems = ref(0);
const serverSearch = ref("");
const pageSizeOptions = [10, 25, 50, 100];

// Local advanced filters (applied to the loaded page — no extra API calls)
const statusFilter = ref(null);
const locationFilter = ref(null);
const modelFilter = ref(null);
const manufacturerFilter = ref(null);

let searchDebounceId = null;

const locations = computed(() => extractItems(locationsApi.data.value));
const equipmentModels = computed(() => extractItems(modelsApi.data.value));
const loading = computed(
  () =>
    equipmentsApi.loading.value || locationsApi.loading.value || modelsApi.loading.value,
);
const totalPages = computed(() => Math.max(1, Math.ceil(totalItems.value / pageSize.value)));

const displayedItems = computed(() => {
  if (props.serverPagination || props.getItemsBySelf) {
    return currentItems.value;
  }
  return props.filteredItems;
});

const isInitialLoading = computed(() => loading.value && displayedItems.value.length === 0);

const statusOptions = computed(() =>
  Object.entries(EQUIPMENT_STATUS).map(([value, title]) => ({ value, title })),
);

const flattenLocations = (nodes, prefix = "") => {
  const result = [];
  for (const node of nodes || []) {
    const label = prefix ? `${prefix} / ${node.nomLieu}` : node.nomLieu;
    result.push({ value: node.id, title: label });
    if (node.children?.length) {
      result.push(...flattenLocations(node.children, label));
    }
  }
  return result;
};

const locationOptions = computed(() => flattenLocations(locations.value));

const modelOptions = computed(() => {
  const names = new Set();
  for (const model of equipmentModels.value) {
    if (model?.nom) names.add(model.nom);
  }
  for (const item of displayedItems.value) {
    if (item?.modele) names.add(item.modele);
  }
  return [...names].sort((a, b) => a.localeCompare(b)).map((nom) => ({ value: nom, title: nom }));
});

const manufacturerOptions = computed(() => {
  const names = new Set();
  for (const model of equipmentModels.value) {
    const fabricant = model?.fabricant;
    const nom = typeof fabricant === "object" ? fabricant?.nom : null;
    if (nom) names.add(nom);
  }
  return [...names].sort((a, b) => a.localeCompare(b)).map((nom) => ({ value: nom, title: nom }));
});

const manufacturerNameOf = (item) => {
  if (item?.fabricant && typeof item.fabricant === "object" && item.fabricant.nom) {
    return item.fabricant.nom;
  }
  if (item?.modele) {
    const model = equipmentModels.value.find((m) => m.nom === item.modele);
    if (model?.fabricant) {
      if (typeof model.fabricant === "object" && model.fabricant.nom) return model.fabricant.nom;
      const byId = manufacturerOptions.value.find((o) => String(o.value) === String(model.fabricant));
      if (byId) return byId.title;
    }
  }
  return null;
};

const tableItems = computed(() =>
  (displayedItems.value || []).filter((item) => {
    if (statusFilter.value && item.statut?.statut !== statusFilter.value) return false;
    if (locationFilter.value && String(item.lieu?.id) !== String(locationFilter.value)) return false;
    if (modelFilter.value && item.modele !== modelFilter.value) return false;
    if (manufacturerFilter.value && manufacturerNameOf(item) !== manufacturerFilter.value) return false;
    return true;
  }),
);

const activeFilterChips = computed(() => {
  const chips = [];
  if (serverSearch.value) {
    chips.push({ key: "search", label: `Search: ${serverSearch.value}`, clear: () => { searchInput.value = ""; } });
  }
  if (statusFilter.value) {
    chips.push({ key: "status", label: `Status: ${getStatusLabel(statusFilter.value)}`, clear: () => { statusFilter.value = null; } });
  }
  if (locationFilter.value) {
    const loc = locationOptions.value.find((o) => String(o.value) === String(locationFilter.value));
    chips.push({ key: "location", label: `Location: ${loc?.title || locationFilter.value}`, clear: () => { locationFilter.value = null; } });
  }
  if (modelFilter.value) {
    chips.push({ key: "model", label: `Model: ${modelFilter.value}`, clear: () => { modelFilter.value = null; } });
  }
  if (manufacturerFilter.value) {
    chips.push({ key: "manufacturer", label: `Manufacturer: ${manufacturerFilter.value}`, clear: () => { manufacturerFilter.value = null; } });
  }
  return chips;
});

const clearAllFilters = () => {
  searchInput.value = "";
  statusFilter.value = null;
  locationFilter.value = null;
  modelFilter.value = null;
  manufacturerFilter.value = null;
};

const statusBadge = (code) => ({
  EN_FONCTIONNEMENT: "sh-badge--success",
  DEGRADE: "sh-badge--warning",
  A_LARRET: "sh-badge--danger",
  HORS_SERVICE: "sh-badge--neutral",
}[code] || "sh-badge--neutral");

const handleRowClick = (_event, { item }) => {
  emit("row-click", item);
};

const buildEquipementParams = () => {
  if (!props.serverPagination) {
    return {};
  }

  const params = {
    page: currentPage.value,
    page_size: pageSize.value,
  };

  const searchValue = serverSearch.value.trim();
  if (searchValue) {
    params.search = searchValue;
  }

  if (props.selectedLocationIds.length > 0) {
    params.lieu_ids = props.selectedLocationIds.join(",");
  }

  if (props.selectedModelIds.length > 0) {
    params.modele_ids = props.selectedModelIds.join(",");
  }

  return params;
};

const fetchEquipments = async () => {
  const response = props.serverPagination
    ? await equipmentsApi.get("equipements/", buildEquipementParams())
    : await fetchAllPages(equipmentsApi, "equipements/");
  const items = extractItems(response);

  currentItems.value = items;
  totalItems.value = props.serverPagination ? Number(response?.count || 0) : items.length;
  emit("equipments-loaded", items);
};

const fetchSupportData = async () => {
  const [locationsResponse, modelsResponse] = await Promise.all([
    locationsApi.get("lieux/hierarchy/"),
    modelsApi.get("modele-equipements/"),
  ]);

  emit("locations-loaded", extractItems(locationsResponse));
  emit("models-loaded", extractItems(modelsResponse));
};

const fetchData = async () => {
  try {
    await Promise.all([fetchSupportData(), fetchEquipments()]);
  } catch (error) {
    console.error("Error loading data:", error);
    errorMessage.value = "Error loading data";
  }
};

const resetToFirstPageAndFetch = () => {
  if (currentPage.value !== 1) {
    currentPage.value = 1;
    return;
  }
  fetchEquipments().catch((error) => {
    console.error("Error loading equipment:", error);
    errorMessage.value = "Error loading equipment";
  });
};

const handleSearch = (value) => {
  if (!props.serverPagination) {
    return;
  }

  serverSearch.value = typeof value === "string" ? value : value?.target?.value || "";

  if (searchDebounceId) {
    clearTimeout(searchDebounceId);
  }

  searchDebounceId = setTimeout(() => {
    resetToFirstPageAndFetch();
  }, 300);
};

const searchInput = computed({
  get: () => serverSearch.value,
  set: (value) => handleSearch(value),
});

watch(currentPage, () => {
  if (!props.serverPagination) {
    return;
  }
  fetchEquipments().catch((error) => {
    console.error("Error loading equipment:", error);
    errorMessage.value = "Error loading equipment";
  });
});

watch(pageSize, () => {
  if (!props.serverPagination) {
    return;
  }
  resetToFirstPageAndFetch();
});

watch(
  () => [props.selectedLocationIds.join(","), props.selectedModelIds.join(",")],
  () => {
    if (!props.serverPagination) {
      return;
    }
    resetToFirstPageAndFetch();
  },
);

defineExpose({
  fetchData,
  fetchEquipments,
  locations,
  equipmentModels,
});

onMounted(() => {
  fetchData();
});

onBeforeUnmount(() => {
  if (searchDebounceId) {
    clearTimeout(searchDebounceId);
  }
});
</script>

<style scoped>
.sh-toolbar {
  padding: 14px 16px;
}
.sh-toolbar-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.sh-search {
  flex: 1 1 240px;
  min-width: 200px;
  max-width: 340px;
}
.sh-filter {
  flex: 0 1 165px;
  min-width: 135px;
}
.sh-toolbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}
.sh-chip-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--sh-border);
}
.sh-chip-label {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--sh-text-subtle);
}
.sh-progress {
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--sh-primary), transparent);
  background-size: 200% 100%;
  animation: sh-loading 1.2s ease-in-out infinite;
}
@keyframes sh-loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
.sh-table-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  padding: 14px 16px;
  border-bottom: 1px solid var(--sh-border);
}
.sh-count {
  font-size: 0.75rem;
  color: var(--sh-text-subtle);
  background: var(--sh-surface-subtle);
  border: 1px solid var(--sh-border);
  padding: 2px 7px;
  border-radius: 6px;
}
.sh-skeleton-row {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 13px 8px;
  border-bottom: 1px solid var(--sh-border);
}
.sh-skeleton-row:last-child { border-bottom: none; }
.sh-code {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--sh-primary-dark);
  background: var(--sh-primary-soft);
  padding: 2px 7px;
  border-radius: 5px;
}
.sh-cell-primary {
  font-weight: 600;
  color: var(--sh-text);
}
.sh-cell-muted {
  color: var(--sh-text-muted);
}
.sh-dialog-head {
  padding: 16px 20px 12px;
}
.sh-table :deep(tbody tr) {
  cursor: pointer;
}
</style>
