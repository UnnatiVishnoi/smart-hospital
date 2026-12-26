<template>
  <BaseDetailView
    :title="consumable?.designation"
    :subtitle="''"
    :data="consumable"
    :loading="loading"
    :breadcrumbs="breadcrumbs"
    show-back-button
  >
    <!-- Main content -->
    <template #default>
      <v-row>
        <!-- Consumable information -->
        <v-col cols="12" md="4">
          <v-card class="mb-4">
            <v-card-title class="py-3">
              <span class="sh-section-title">Information</span>
            </v-card-title>
            <v-divider />
            <v-card-text>
              <div v-if="consumable?.lienImageConsommable" class="mb-4 text-center">
                <v-img :src="consumable.lienImageConsommable" max-height="200" contain class="rounded-lg"></v-img>
              </div>
              <div class="sh-detail-list">
                <div class="sh-detail-row">
                  <span class="sh-detail-label">Description</span>
                  <span class="sh-detail-value">{{ consumable?.designation || '-' }}</span>
                </div>
                <div class="sh-detail-row">
                  <span class="sh-detail-label">Low Stock Threshold</span>
                  <span class="sh-detail-value sh-numeric">{{ consumable?.seuilStockFaible || '-' }}</span>
                </div>
                <div class="sh-detail-row">
                  <span class="sh-detail-label">Quantity in Stock</span>
                  <span class="sh-detail-value">
                    <span
                      class="sh-badge"
                      :class="consumable?.quantite_totale === 0 ? 'sh-badge--danger' : (consumable?.seuilStockFaible && consumable.quantite_totale <= consumable.seuilStockFaible ? 'sh-badge--warning' : 'sh-badge--success')"
                    >
                      <span class="sh-dot" style="background: currentColor;" />
                      {{ consumable?.quantite_totale ?? 0 }}
                    </span>
                  </span>
                </div>
              </div>
            </v-card-text>
          </v-card>
        </v-col>

        <!-- Warehouse stock -->
        <v-col cols="12" md="8">
          <v-card class="mb-4">
            <v-card-title class="d-flex flex-wrap align-center justify-space-between py-3 gap-2">
              <span class="sh-section-title">Warehouse Stock</span>
              <v-btn
                v-if="consumable?.stocks?.length && store.getters.hasPermission('stock:transfer')"
                color="primary"
                prepend-icon="mdi-transfer"
                size="small"
                variant="tonal"
                @click="showTransferDialog = true"
              >
                <span class="d-none d-sm-inline">Transfer</span>
              </v-btn>
            </v-card-title>
            <v-divider />
            <v-card-text>
              <v-data-table
                v-if="consumable?.stocks?.length"
                :headers="stockHeaders"
                :items="consumable.stocks.filter(stock => !stock.quantite == 0)"
                hide-default-footer
                :items-per-page="-1"
                density="compact"
                mobile-breakpoint="sm"
              >
                <template #item.quantite="{ item }">
                  <span class="sh-badge sh-numeric" :class="item.quantite === 0 ? 'sh-badge--danger' : 'sh-badge--success'">
                    {{ item.quantite }}
                  </span>
                </template>
              </v-data-table>
              <div v-else class="sh-empty">
                <div class="sh-empty-icon"><v-icon icon="mdi-warehouse" size="24" /></div>
                <div class="sh-section-title">No stock recorded</div>
                <p class="sh-subtitle">Record a purchase to add stock to a warehouse.</p>
              </div>
            </v-card-text>
          </v-card>

          <!-- Purchase history -->
          <v-card>
            <v-card-title class="d-flex flex-wrap align-center justify-space-between py-3 gap-2">
              <span class="sh-section-title">Purchase History</span>
              <v-btn
                v-if="store.getters.hasPermission('stock:addPurchase')"
                color="primary"
                prepend-icon="mdi-plus"
                size="small"
                variant="tonal"
                @click="showAddPurchaseDialog = true"
              >
                <span class="d-none d-sm-inline">Add Purchase</span>
                <span class="d-inline d-sm-none">Add</span>
              </v-btn>
            </v-card-title>
            <v-divider />
            <v-card-text>
              <v-data-table
                v-if="consumable?.fournitures?.length"
                :headers="purchaseHeaders"
                :items="formattedPurchases"
                :items-per-page="5"
                density="compact"
                mobile-breakpoint="0"
              >
                <template #item.date_reference_prix="{ item }">
                  {{ formatDate(item.date_reference_prix) }}
                </template>
                <template #item.prix_unitaire="{ item }">
                  {{ formatPrice(item.prix_unitaire) }}
                </template>
                <template #item.total="{ item }">
                  {{ formatPrice(item.total) }}
                </template>
              </v-data-table>
              <div v-else class="sh-empty">
                <div class="sh-empty-icon"><v-icon icon="mdi-receipt-text-outline" size="24" /></div>
                <div class="sh-section-title">No purchase history</div>
                <p class="sh-subtitle">Purchases recorded for this consumable will appear here.</p>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <!-- Floating actions -->
      <div class="floating-buttons">
        <v-btn
          v-if="consumable && !consumable.archive && store.getters.hasPermission('cons:archive')"
          color="warning"
          size="large"
          icon
          elevation="4"
          @click="showArchiveDialog = true"
        >
          <v-icon>mdi-archive-arrow-down</v-icon>
          <v-tooltip activator="parent" location="left">Archive</v-tooltip>
        </v-btn>

        <v-btn
          v-if="consumable && store.getters.hasPermission('cons:edit')"
          color="primary"
          size="large"
          icon
          elevation="4"
          @click="goToEditConsumable"
        >
          <v-icon>mdi-pencil</v-icon>
          <v-tooltip activator="parent" location="left">Edit</v-tooltip>
        </v-btn>
      </div>

      <!-- Archive confirmation -->
      <ConfirmationModal v-model="showArchiveDialog"
      title="Confirm Archiving"
      message="Are you sure you want to archive this consumable?
            It will no longer be visible in the consumables list."
      confirmText="Archive"
      @confirm="archiveConsumable"
      @cancel="showArchiveDialog = false"
      />
    </template>
    
    <template #additional-content>
      <AddPurchaseForm
        v-model="showAddPurchaseDialog"
        :consumable-id="route.params.id"
        @purchase-added="fetchConsumable"
      />
      <TransferStockForm
        v-model="showTransferDialog"
        :consumable="consumable"
        @transfer-complete="fetchConsumable"
      />
    </template>
  </BaseDetailView>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useDisplay } from 'vuetify';
import BaseDetailView from '@/components/common/BaseDetailView.vue';
import AddPurchaseForm from './AddPurchaseForm.vue';
import TransferStockForm from './TransferStockForm.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';
import { useStore } from 'vuex';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';

const route = useRoute();
const router = useRouter();
const api = useApi(API_BASE_URL);
const consumable = ref(null);
const loading = ref(false);
const showAddPurchaseDialog = ref(false);
const showTransferDialog = ref(false);
const showArchiveDialog = ref(false);
const archiving = ref(false);
const store = useStore();


const goToEditConsumable = () => {
    router.push({ name: 'EditConsumable', params: { id: route.params.id } });
};

const { mobile } = useDisplay();

const stockHeaders = [
  { title: 'Warehouse', key: 'magasin_nom' },
  { title: 'Quantity', key: 'quantite' },
];

const purchaseHeaders = computed(() => {
  if (mobile.value) {
    return [
      { title: 'Date', key: 'date_reference_prix' },
      { title: 'Qty', key: 'quantite' },
    ];
  }
  return [
    { title: 'Date', key: 'date_reference_prix' },
    { title: 'Supplier', key: 'fournisseur_nom' },
    { title: 'Manufacturer', key: 'fabricant_nom' },
    { title: 'Qty', key: 'quantite' },
    { title: 'Unit Price', key: 'prix_unitaire' },
    { title: 'Total', key: 'total' },
  ];
});

const breadcrumbs = [
  { title: 'Stocks', disabled: false, href: '/stocks' },
  { title: 'Consumables', disabled: false, href: '/stocks/consommables' },
  { title: 'Detail', disabled: true },
];

const fetchConsumable = async () => {
  loading.value = true;
  try {
    const response = await api.get(`consommables/${route.params.id}/`);
    consumable.value = response;
  } catch (error) {
    console.error('Error loading consumable', error);
  } finally {
    loading.value = false;
  }
};
// ... (rest of script)

const formattedPurchases = computed(() => {
    if (!consumable.value?.fournitures) return [];
    return consumable.value.fournitures.map(achat => ({
        ...achat,
        total: achat.quantite * achat.prix_unitaire
    }));
});

const formatDate = (dateString) => {
    if (!dateString) return '-';
    return new Date(dateString).toLocaleDateString('en-US');
};

const formatPrice = (price) => {
    if (!price) return '-';
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'EUR' }).format(price);
};

const archiveConsumable = async () => {
  archiving.value = true;
  try {
    await api.patch(`consommables/${route.params.id}/set-archive/`, { archive: true });
    showArchiveDialog.value = false;
    router.push({ name: 'Stocks' });
  } catch (error) {
    console.error('Error archiving consumable', error);
  } finally {
    archiving.value = false;
  }
};

onMounted(fetchConsumable);
</script>

<style scoped>
.floating-buttons {
  position: fixed !important;
  bottom: 24px;
  right: 24px;
  z-index: 100;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.sh-detail-list { display: flex; flex-direction: column; }
.sh-detail-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px solid var(--sh-border);
}
.sh-detail-row:last-child { border-bottom: none; }
.sh-detail-label { font-size: 0.75rem; font-weight: 600; color: var(--sh-text-muted); }
.sh-detail-value { font-size: 0.875rem; font-weight: 600; color: var(--sh-text); text-align: right; }
</style>
