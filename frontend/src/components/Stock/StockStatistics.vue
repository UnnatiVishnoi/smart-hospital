<template>
  <v-row>
    <v-col cols="6" md="3">
      <v-card
        class="sh-stat cursor-pointer stat-card stat-card--danger"
        :class="{ 'selected-stat': selectedFilter === 'hors-stock' }"
        @click="handleFilterClick('hors-stock')"
      >
        <div class="d-flex align-center justify-space-between">
          <div class="sh-stat-label">
            <span class="sh-dot" style="background: var(--sh-danger);" />
            Out of stock
          </div>
          <v-icon size="22" color="error" class="stat-icon">mdi-alert-circle</v-icon>
        </div>
        <div class="sh-stat-value text-error">{{ horsStockCount }}</div>
        <div class="sh-stat-foot">Requires restocking</div>
      </v-card>
    </v-col>

    <v-col cols="6" md="3">
      <v-card
        class="sh-stat cursor-pointer stat-card stat-card--warning"
        :class="{ 'selected-stat': selectedFilter === 'sous-seuil' }"
        @click="handleFilterClick('sous-seuil')"
      >
        <div class="d-flex align-center justify-space-between">
          <div class="sh-stat-label">
            <span class="sh-dot" style="background: var(--sh-warning);" />
            Below threshold
          </div>
          <v-icon size="22" color="warning" class="stat-icon">mdi-alert</v-icon>
        </div>
        <div class="sh-stat-value text-warning">{{ sousSeuilCount }}</div>
        <div class="sh-stat-foot">At or under low-stock level</div>
      </v-card>
    </v-col>

    <v-col cols="6" md="3">
      <v-card
        class="sh-stat cursor-pointer stat-card stat-card--success"
        :class="{ 'selected-stat': selectedFilter === 'stock-suffisant' }"
        @click="handleFilterClick('stock-suffisant')"
      >
        <div class="d-flex align-center justify-space-between">
          <div class="sh-stat-label">
            <span class="sh-dot" style="background: var(--sh-success);" />
            In stock
          </div>
          <v-icon size="22" color="success" class="stat-icon">mdi-check-circle</v-icon>
        </div>
        <div class="sh-stat-value text-success">{{ stockSuffisantCount }}</div>
        <div class="sh-stat-foot">Healthy stock level</div>
      </v-card>
    </v-col>

    <v-col cols="6" md="3">
      <v-card class="sh-stat stat-card stat-card--info">
        <div class="d-flex align-center justify-space-between">
          <div class="sh-stat-label">
            <span class="sh-dot" style="background: var(--sh-primary);" />
            Pending work orders
          </div>
          <v-icon size="22" color="primary" class="stat-icon">mdi-clipboard-list</v-icon>
        </div>
        <div class="sh-stat-value text-primary">{{ btCount }}</div>
        <div class="sh-stat-foot">Awaiting parts reservation</div>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  consommables: {
    type: Array,
    default: () => []
  },
  summary: {
    type: Object,
    default: () => null
  },
  selectedFilter: {
    type: String,
    default: null
  },
  btCount: {
    type: Number,
    default: 0
  }
});

const emit = defineEmits(['filter-change']);

// Statistiques de stock
const horsStockCount = computed(() => {
  if (props.summary && Number.isFinite(Number(props.summary.hors_stock_count))) {
    return Number(props.summary.hors_stock_count);
  }
  return props.consommables.filter(c => (c.quantite ?? c.quantite_totale ?? 0) === 0).length;
});

const sousSeuilCount = computed(() => {
  if (props.summary && Number.isFinite(Number(props.summary.sous_seuil_count))) {
    return Number(props.summary.sous_seuil_count);
  }
  return props.consommables.filter(c => {
    const quantite = c.quantite ?? c.quantite_totale ?? 0;
    return quantite > 0 && c.seuilStockFaible !== null && quantite <= c.seuilStockFaible;
  }).length;
});

const stockSuffisantCount = computed(() => {
  if (props.summary && Number.isFinite(Number(props.summary.stock_suffisant_count))) {
    return Number(props.summary.stock_suffisant_count);
  }
  return props.consommables.filter(c => {
    const quantite = c.quantite ?? c.quantite_totale ?? 0;
    return c.seuilStockFaible === null || quantite > c.seuilStockFaible;
  }).length;
});

const handleFilterClick = (filterType) => {
  if (props.selectedFilter === filterType) {
    emit('filter-change', null);
  } else {
    emit('filter-change', filterType);
  }
};
</script>

<style scoped>
.cursor-pointer { cursor: pointer; }
.stat-icon { opacity: 0.7; }
.stat-card { transition: transform 150ms ease, border-color 150ms ease, box-shadow 150ms ease; }
.cursor-pointer:hover {
  transform: translateY(-2px);
  border-color: var(--sh-border-strong) !important;
  box-shadow: var(--sh-shadow-md) !important;
}
.selected-stat {
  border-color: var(--sh-primary) !important;
  box-shadow: inset 0 0 0 1px var(--sh-primary), var(--sh-shadow-sm) !important;
}
</style>
