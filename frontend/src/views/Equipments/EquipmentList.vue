<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Equipment</div>
        <h1 class="sh-title">{{ title }}</h1>
        <p class="sh-subtitle">
          Biomedical equipment registry, location structure and operational status.
        </p>
      </div>
      <div class="d-flex align-center flex-wrap gap-2">
        <v-btn
          v-if="hasCreationPermission && showCreateButton"
          color="primary"
          prepend-icon="mdi-plus"
          size="small"
          @click="handleCreate"
        >
          {{ createButtonText }}
        </v-btn>
      </div>
    </div>

    <v-row dense>
      <!-- Left sidebar: location hierarchy & equipment models -->
      <v-col cols="12" md="4" lg="3">
        <v-card class="mb-3">
          <div class="sh-panel-head">
            <div>
              <div class="sh-section-title">Location Structure</div>
              <div class="sh-panel-sub">Filter by site, floor or room</div>
            </div>
            <v-btn
              v-if="selectedTreeNodes.length"
              variant="text"
              color="primary"
              size="small"
              @click="clearLocations"
            >
              Clear
            </v-btn>
          </div>
          <v-divider />
          <div class="pa-2">
            <div v-if="!locations || locations.length === 0" class="sh-empty sh-empty--compact">
              <div class="sh-empty-icon"><v-icon size="20">mdi-map-marker-off-outline</v-icon></div>
              <span>No locations recorded</span>
            </div>
            <VTreeview
              v-else
              v-model:selected="selectedTreeNodes"
              :items="locations"
              item-title="nomLieu"
              item-children="children"
              item-value="id"
              select-strategy="independent"
              selectable
              density="compact"
              class="sh-treeview"
              @update:selected="onSelectLocation"
            >
              <template #prepend="{ item, open }">
                <v-icon
                  v-if="item.children && item.children.length > 0 && item.nomLieu !== 'Tous'"
                  size="16"
                  @click.stop="toggleNode(item)"
                  :class="{ 'rotate-icon': open }"
                >
                  mdi-chevron-right
                </v-icon>
                <span v-else class="tree-icon-placeholder" />
              </template>
              <template #label="{ item }">
                <span class="tree-label" :title="item.nomLieu">{{ item.nomLieu }}</span>
              </template>
            </VTreeview>
          </div>
        </v-card>

        <v-card>
          <div class="sh-panel-head">
            <div>
              <div class="sh-section-title">Equipment Types</div>
              <div class="sh-panel-sub">Filter by model family</div>
            </div>
            <v-btn
              v-if="selectedTypeEquipments.length"
              variant="text"
              color="primary"
              size="small"
              @click="handleEquipmentTypeSelected(null)"
            >
              Clear
            </v-btn>
          </div>
          <v-divider />
          <v-list density="compact" class="pa-1">
            <v-list-item
              link
              class="sh-filter-item"
              :class="{ 'sh-filter-item--active': selectedTypeEquipments.length === 0 }"
              @click="handleEquipmentTypeSelected(null)"
            >
              <v-list-item-title>All models</v-list-item-title>
            </v-list-item>
            <v-list-item
              v-for="(model, index) in equipmentModels"
              :key="index"
              link
              class="sh-filter-item"
              :class="{ 'sh-filter-item--active': isEquipmentTypeSelected(model) }"
              @click="handleEquipmentTypeSelected(model)"
            >
              <v-list-item-title :title="model.nom">{{ model.nom }}</v-list-item-title>
            </v-list-item>
          </v-list>
        </v-card>
      </v-col>

      <!-- Main column -->
      <v-col cols="12" md="8" lg="9" ref="tableContainer">
        <EquipmentListComponent
          :title="title"
          :show-search="showSearch"
          :no-data-text="noDataText"
          :table-headers="computedTableHeaders"
          :filtered-items="filteredEquipments"
          :server-pagination="true"
          :reserve-fab-space="hasCreationPermission && showCreateButton"
          :selected-location-ids="selectedLocationIds"
          :selected-model-ids="selectedModelIds"
          @row-click="handleRowClick"
          @equipments-loaded="handleEquipmentsLoaded"
          @locations-loaded="handleLocationsLoaded"
          @models-loaded="handleModelsLoaded"
          ref="equipmentListComponentRef"
        />

        <div class="d-md-none">
          <FloatingCreateButton
            :visible="hasCreationPermission && showCreateButton"
            :tooltip="createButtonText"
            @click="handleCreate"
          />
        </div>
      </v-col>
    </v-row>
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { useRouter } from "vue-router";
import { useStore } from "vuex";
import { VTreeview } from "vuetify/labs/components";
import FloatingCreateButton from "@/components/common/FloatingCreateButton.vue";
import EquipmentListComponent from "@/components/EquipmentListComponent.vue";

const store = useStore();

const hasCreationPermission = computed(() => {
  return store.getters.hasPermission('eq:create');
});

const props = defineProps({
  title: {
    type: String,
    default: "Equipment List",
  },
  showSearch: {
    type: Boolean,
    default: true,
  },
  showCreateButton: {
    type: Boolean,
    default: true,
  },
  createButtonText: {
    type: String,
    default: "Add Equipment",
  },
  noDataText: {
    type: String,
    default: "No equipment found with these filters",
  },
  height: {
    type: String,
    default: null,
  },
  maxHeight: {
    type: String,
    default: null,
  },
});

const router = useRouter();

// Data
const equipmentListComponentRef = ref(null);
const equipments = ref([]);
const locations = ref([]);
const equipmentModels = ref([]);

// Filters
const selectedLocationIds = ref([]);
const selectedTypeEquipments = ref([]);
const selectedTreeNodes = ref([]);
const openNodes = ref(new Set());

// Container
const tableContainer = ref(null);
const containerWidth = ref(0);

let resizeObserver;

const handleEquipmentsLoaded = (data) => {
  equipments.value = data;
};

const handleLocationsLoaded = (data) => {
  locations.value = data;
};

const handleModelsLoaded = (data) => {
  equipmentModels.value = data;
};

const handleCreate = () => {
  router.push("/CreateEquipment");
};

const handleRowClick = (item) => {
  router.push({ name: "EquipmentDetail", params: { id: item.id } });
};

const findItem = (items, id) => {
  for (const item of items) {
    if (item.id === id) return item;
    if (item.children) {
      const found = findItem(item.children, id);
      if (found) return found;
    }
  }
  return null;
};

const getAllDescendantIds = (item) => {
  let ids = [item.id];
  if (item.children && item.children.length > 0) {
    item.children.forEach((child) => {
      ids = ids.concat(getAllDescendantIds(child));
    });
  }
  return ids;
};

const onSelectLocation = (items) => {
  if (items.length > 0) {
    const allLocationIds = [];

    items.forEach((id) => {
      const selectedItem = findItem(locations.value, id);
      if (selectedItem) {
        allLocationIds.push(...getAllDescendantIds(selectedItem));
      }
    });

    selectedLocationIds.value = [...new Set(allLocationIds)];
  } else {
    selectedLocationIds.value = [];
  }
};

const clearLocations = () => {
  selectedTreeNodes.value = [];
  onSelectLocation([]);
};

const toggleNode = (item) => {
  if (openNodes.value.has(item.id)) {
    openNodes.value.delete(item.id);
  } else {
    openNodes.value.add(item.id);
  }
};

const handleEquipmentTypeSelected = (model) => {
  if (model === null) {
    selectedTypeEquipments.value = [];
  } else {
    const index = selectedTypeEquipments.value.findIndex((m) => m.nom === model.nom);
    if (index > -1) {
      selectedTypeEquipments.value.splice(index, 1);
    } else {
      selectedTypeEquipments.value.push(model);
    }
  }
};

const isEquipmentTypeSelected = (model) => {
  return selectedTypeEquipments.value.some((m) => m.nom === model.nom);
};

const filteredEquipments = computed(() => {
  return equipments.value || [];
});

const selectedModelIds = computed(() =>
  selectedTypeEquipments.value
    .map((model) => model.id)
    .filter((id) => Number.isInteger(id)),
);

const computedTableHeaders = computed(() => {
  if (containerWidth.value < 700) {
    return compactHeaders;
  }
  return fullHeaders;
});

const fullHeaders = [
  { title: "GMAO Code", key: "reference", sortable: true, align: "start" },
  { title: "Description", key: "designation", sortable: true, align: "start" },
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
];

const compactHeaders = [
  { title: "GMAO Code", key: "reference", align: "start" },
  { title: "Description", key: "designation", align: "start" },
  { title: "Status", key: "statut.statut", align: "start" },
];

const containerStyle = computed(() => {
  const styles = {};
  if (props.height) {
    styles.height = props.height;
    styles.overflow = "auto";
  }
  if (props.maxHeight) {
    styles.maxHeight = props.maxHeight;
    styles.overflow = "auto";
  }
  return styles;
});

onMounted(() => {
  resizeObserver = new ResizeObserver((entries) => {
    const entry = entries[0];
    containerWidth.value = Math.round(entry.contentRect.width);
  });

  if (tableContainer.value) {
    resizeObserver.observe(tableContainer.value.$el ?? tableContainer.value);
  }
});

onBeforeUnmount(() => {
  resizeObserver?.disconnect();
});
</script>

<style scoped>
.sh-panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 16px 12px;
}
.sh-panel-sub {
  font-size: 0.72rem;
  color: var(--sh-text-subtle);
  margin-top: 2px;
}
.sh-empty--compact {
  padding: 24px 12px;
  font-size: 0.8rem;
}
.sh-empty--compact .sh-empty-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
}
.sh-filter-item {
  min-height: 34px !important;
  border-radius: var(--sh-radius-sm) !important;
  margin: 1px 0 !important;
  color: var(--sh-text-muted) !important;
}
.sh-filter-item :deep(.v-list-item-title) {
  font-size: 0.82rem !important;
  font-weight: 500;
}
.sh-filter-item:hover {
  background: var(--sh-surface-hover) !important;
  color: var(--sh-text) !important;
}
.sh-filter-item--active {
  background: var(--sh-primary-soft) !important;
  color: var(--sh-primary-dark) !important;
  box-shadow: inset 3px 0 0 var(--sh-primary);
}
.sh-filter-item--active :deep(.v-list-item-title) {
  color: var(--sh-primary-dark) !important;
  font-weight: 600 !important;
}

.sh-treeview :deep(.v-treeview-node__root),
.sh-treeview :deep(.v-treeview-item) {
  min-height: 32px !important;
  border-radius: var(--sh-radius-sm);
}
.sh-treeview :deep(.v-treeview-node--selected),
.sh-treeview :deep(.v-treeview-item--selected) {
  background: var(--sh-primary-soft) !important;
  color: var(--sh-primary-dark) !important;
}
.tree-label {
  font-size: 0.8rem;
  max-width: 200px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  display: inline-block;
}
.tree-icon-placeholder {
  display: inline-block;
  width: 20px;
  height: 20px;
  margin-right: 2px;
}
.rotate-icon {
  transform: rotate(90deg);
}
</style>
