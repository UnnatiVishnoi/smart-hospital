<template>
  <div>
    <div v-if="showTitle || showCreateButton" class="sh-tree-head">
      <div v-if="showTitle">
        <div class="sh-section-title">Select a location</div>
        <div class="sh-tree-sub">Expand the hierarchy to choose a site or room</div>
      </div>
      <v-btn
        v-if="showCreateButton"
        color="primary"
        size="small"
        prepend-icon="mdi-plus"
        @click="createWithoutParent"
      >
        Create new location
      </v-btn>
    </div>

    <div v-if="!items || items.length === 0" class="sh-empty sh-empty--compact">
      <div class="sh-empty-icon"><v-icon size="20">mdi-map-marker-off-outline</v-icon></div>
      <span>No locations recorded</span>
    </div>

    <VTreeview v-else :items="processedItems" item-value="id" item-title="nomLieu"
      v-model:opened="openNodes" activatable hoverable density="compact" class="sh-location-tree">
      <!-- Checkbox après la flèche par défaut -->
      <template #prepend="{ item }">
        <v-checkbox
          :model-value="isSelected(item)"
          @update:model-value="() => onSelect(item)"
          density="compact"
          hide-details
          :disabled="isLocked && !isSelected(item)"
          :style="{ marginLeft: !item.children ? '28px' : '0' }"
        />
      </template>

      <!-- Titre avec marge à droite -->
      <template #title="{ item }">
        <span class="sh-tree-label">{{ item.nomLieu }}</span>
      </template>

      <!-- Boutons modifier + ajouter à droite -->
      <template #append="{ item }">
        <v-btn
          v-if="showEditButton"
          icon="mdi-pencil-outline"
          color="primary"
          variant="text"
          size="x-small"
          class="mr-1"
          @click.stop="onEdit(item)"
        />
        <v-btn
          v-if="showCreateButton"
          icon="mdi-plus"
          color="primary"
          variant="text"
          size="x-small"
          @click.stop="onCreate(item)"
        />
      </template>
    </VTreeview>

    <!-- Selected location chip -->
    <div v-if="selected" class="mt-2">
      <span class="sh-badge sh-badge--info">
        <v-icon size="12">mdi-map-marker-outline</v-icon>
        Selected: {{ selectedName }}
        <v-icon size="12" class="ml-1 sh-clear" @click.stop="emit('update:selected', null)">mdi-close</v-icon>
      </span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { VTreeview } from 'vuetify/labs/components'

const props = defineProps({
  items: Array,
  selected: [Object, Number, String],
  lockSelection: { type: Boolean, default: false },
  showTitle: { type: Boolean, default: true },
  showCreateButton: { type: Boolean, default: false },
  showEditButton: { type: Boolean, default: false },
});

const emit = defineEmits(["update:selected", "create", "edit"]);

const onEdit = (item) => emit("edit", item);

const cleanItems = (nodes) => {
  if (!nodes) return [];
  return nodes.map(node => {
    const newNode = { ...node };
    if (newNode.children && newNode.children.length > 0) {
      newNode.children = cleanItems(newNode.children);
    } else {
      delete newNode.children;
    }
    return newNode;
  });
};

const processedItems = computed(() => cleanItems(props.items));

const openNodes = ref([]);

// Retrieve path to a node to expand the tree
const getPathToNode = (nodes, targetId, currentPath = []) => {
  if (!nodes) return null;
  for (const node of nodes) {
    if (node.id == targetId) {
      return currentPath;
    }
    if (node.children && node.children.length > 0) {
      const result = getPathToNode(node.children, targetId, [...currentPath, node.id]);
      if (result) return result;
    }
  }
  return null;
};

// Watch selected to expand tree
watch(
  [() => props.selected, () => props.items],
  () => {
    if (!props.selected || !props.items) return;

    const targetId = typeof props.selected === 'object' ? props.selected.id : props.selected;
    console.log("LocationTreeView: targetId for expansion:", targetId);

    if (!targetId) return;

    const path = getPathToNode(props.items, targetId);
    console.log("LocationTreeView: found path:", path);

    if (path) {
      const newOpen = new Set([...openNodes.value, ...path]);
      openNodes.value = Array.from(newOpen);
      console.log("LocationTreeView: new openNodes:", openNodes.value);
    }
  },
  { immediate: true, deep: true }
);

// Détecte si sélection bloquée
const isLocked = computed(() => props.lockSelection && props.selected !== null);

// Détecte si un item est celui sélectionné
const isSelected = (item) => {
  if (!props.selected) return false;
  const selectedId = typeof props.selected === 'object' ? props.selected.id : props.selected;
  return selectedId == item.id;
};

// Sélection via checkbox
const onSelect = (item) => {
  if (isLocked.value && !isSelected(item)) return;

  emit("update:selected", isSelected(item) ? null : item);
};

// Transmission de l’événement de création
const onCreate = (item) => {
  console.log("Create location under parent:", item);
  emit("create", item.id);
};

const createWithoutParent = () => {
  emit("create", null);
};

const findNodeById = (nodes, id) => {
  if (!nodes) return null;
  for (const node of nodes) {
    if (node.id == id) return node;
    if (node.children && node.children.length > 0) {
      const found = findNodeById(node.children, id);
      if (found) return found;
    }
  }
  return null;
};

const selectedName = computed(() => {
  if (!props.selected) return '';
  if (typeof props.selected === 'object') return props.selected.nomLieu;

  const found = findNodeById(props.items, props.selected);
  return found ? found.nomLieu : props.selected;
});
</script>

<style scoped>
.sh-tree-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
}
.sh-tree-sub {
  font-size: 0.75rem;
  color: var(--sh-text-subtle);
  margin-top: 2px;
}
.sh-tree-label {
  font-size: 0.83rem;
  color: var(--sh-text);
  margin-right: 12px;
}
.sh-clear {
  cursor: pointer;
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
.sh-location-tree :deep(.v-treeview-item) {
  border-radius: var(--sh-radius-sm);
  min-height: 36px !important;
}
.sh-location-tree :deep(.v-treeview-item--active),
.sh-location-tree :deep(.v-treeview--hoverable .v-treeview-item:hover) {
  background: var(--sh-primary-soft) !important;
}
.sh-location-tree :deep(.v-treeview-item--active .sh-tree-label) {
  color: var(--sh-primary-dark);
  font-weight: 600;
}
:deep(.v-treeview-item__content) {
  display: flex !important;
  align-items: center !important;
  width: 100% !important;
  gap: 8px !important;
}
:deep(.v-treeview-item__prepend) {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-shrink: 0;
}
:deep(.v-treeview-item__label) {
  flex: 1 !important;
  display: flex;
  align-items: center;
  min-width: 0;
}
:deep(.v-treeview-item__append) {
  margin-left: auto !important;
  display: flex;
  align-items: center;
  flex-shrink: 0;
  padding-left: 16px !important;
}
</style>
