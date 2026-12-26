<template>
  <div class="magasin-filter">
    <div v-if="magasins.length === 0" class="sh-empty">
      <div class="sh-empty-icon">
        <v-icon icon="mdi-warehouse" size="24" />
      </div>
      <div class="sh-section-title">No warehouses available</div>
      <p class="sh-subtitle">Add a warehouse to organize your stock.</p>
    </div>

    <v-row v-else dense>
      <!-- All warehouses -->
      <v-col cols="12" sm="6">
        <div
          class="magasin-item"
          :class="{ 'magasin-item--selected': selectedMagasin === null }"
          @click="handleSelectMagasin(null)"
        >
          <v-icon size="20" color="primary" class="mr-3">mdi-view-grid</v-icon>
          <div class="magasin-item__content">
            <span class="magasin-item__name">All warehouses</span>
            <span class="sh-badge sh-badge--neutral mt-1">{{ totalCount }} consumables</span>
          </div>
          <v-icon v-if="selectedMagasin === null" color="primary" size="18">mdi-check</v-icon>
        </div>
      </v-col>

      <!-- Each warehouse -->
      <v-col
        v-for="magasin in magasins"
        :key="magasin.id"
        cols="12"
        sm="6"
      >
        <div
          class="magasin-item"
          :class="{ 'magasin-item--selected': selectedMagasin === magasin.id }"
        >
          <div class="magasin-item-select" @click="handleSelectMagasin(magasin.id)">
            <v-icon
              size="20"
              :color="magasin.estMobile ? 'warning' : 'primary'"
              class="mr-3"
            >
              {{ magasin.estMobile ? 'mdi-truck' : 'mdi-warehouse' }}
            </v-icon>
            <div class="magasin-item__content">
              <span class="magasin-item__name">{{ magasin.nom }}</span>
              <div class="d-flex align-center ga-2 mt-1">
                <span class="sh-badge sh-badge--neutral">
                  {{ getConsommableCountByMagasin(magasin.id) }} consumables
                </span>
                <span v-if="magasin.estMobile" class="sh-badge sh-badge--warning">Mobile</span>
              </div>
            </div>
            <v-icon v-if="selectedMagasin === magasin.id" color="primary" size="18">mdi-check</v-icon>
          </div>
          <div class="magasin-item-actions">
            <v-btn
              icon
              size="x-small"
              variant="text"
              color="warning"
              class="magasin-item-archive"
              @click.stop="handleArchiveMagasin(magasin)"
              v-if="magasin && !magasin.archive && store.getters.hasPermission('mag:archive')"
            >
              <v-icon size="16">mdi-archive-outline</v-icon>
              <v-tooltip activator="parent" location="top">Archive</v-tooltip>
            </v-btn>
            <v-btn
              icon
              size="x-small"
              variant="text"
              color="primary"
              class="magasin-item-edit"
              @click.stop="handleEditMagasin(magasin)"
            >
              <v-icon size="16">mdi-pencil</v-icon>
              <v-tooltip activator="parent" location="top">Edit</v-tooltip>
            </v-btn>
          </div>
        </div>
      </v-col>
    </v-row>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useStore } from 'vuex';

const store = useStore();

const props = defineProps({
  magasins: {
    type: Array,
    default: () => []
  },
  consommables: {
    type: Array,
    default: () => []
  },
  selectedMagasin: {
    type: Number,
    default: null
  }
});

const emit = defineEmits(['update:selectedMagasin', 'edit:magasin', 'archive:magasin']);

const totalCount = computed(() => props.consommables.length);

const getConsommableCountByMagasin = (magasinId) => {
  return props.consommables.filter(c => 
    Array.isArray(c.stocks) && c.stocks.some(s => s.magasin === magasinId)
  ).length;
};

const handleSelectMagasin = (magasinId) => {
  emit('update:selectedMagasin', magasinId);
};

const handleEditMagasin = (magasin) => {
  emit('edit:magasin', magasin);
};

const handleArchiveMagasin = (magasin) => {
  emit('archive:magasin', magasin);
};
</script>

<style scoped>
.magasin-item {
  display: flex;
  align-items: center;
  padding: 12px 14px;
  border-radius: var(--sh-radius-sm);
  border: 1px solid var(--sh-border);
  background: var(--sh-surface-subtle);
  transition: border-color 150ms ease, background-color 150ms ease;
  gap: 8px;
  min-height: 68px;
}

.magasin-item:hover {
  border-color: var(--sh-primary);
  background: var(--sh-surface-hover);
}

.magasin-item--selected {
  border-color: var(--sh-primary);
  background: var(--sh-primary-soft);
}

.magasin-item-select {
  display: flex;
  align-items: center;
  flex: 1;
  cursor: pointer;
  min-width: 0;
}

.magasin-item__content {
  flex: 1;
  min-width: 0;
}

.magasin-item__name {
  display: block;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--sh-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.magasin-item-actions {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
}
</style>
