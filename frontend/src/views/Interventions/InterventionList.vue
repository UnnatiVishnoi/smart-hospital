<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Work Orders</h1>
        <p class="sh-subtitle">Plan, assign and follow corrective and preventive maintenance activities.</p>
      </div>
      <div class="d-flex align-center ga-2">
        <v-btn
          v-if="canCreateBT"
          color="primary"
          prepend-icon="mdi-plus"
          @click="handleCreate"
        >
          New Work Order
        </v-btn>
      </div>
    </div>

    <InterventionListComponent
      title=""
      variant="auto"
      show-statut-filter
      :show-create-button="false"
      no-data-text="No work orders recorded"
      @row-click="handleRowClick"
      @create="handleCreate"
    />
  </v-container>
</template>

<script setup>
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { useStore } from 'vuex';
import InterventionListComponent from '../../components/InterventionListComponent.vue';

const router = useRouter();
const store = useStore();

const canCreateBT = computed(() => store.getters.hasPermission('bt:create'));

const handleRowClick = (item) => {
  router.push({ name: 'InterventionDetail', params: { id: item.id } });
};

const handleCreate = () => {
  router.push({ name: 'CreateIntervention' });
};
</script>
