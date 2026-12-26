<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <h1 class="sh-title">Intervention Requests</h1>
        <p class="sh-subtitle">Track reported equipment failures, triage requests and convert them into work orders.</p>
      </div>
      <div class="d-flex align-center ga-2">
        <v-btn
          v-if="canCreateDI"
          color="primary"
          prepend-icon="mdi-plus"
          @click="handleCreate"
        >
          New intervention request
        </v-btn>
      </div>
    </div>

    <FailureListComponent
      title=""
      :show-create-button="false"
      @create="handleCreate"
      @row-click="handleRowClick"
    />
  </v-container>
</template>

<script setup>
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { useStore } from 'vuex';
import FailureListComponent from '@/components/FailureListComponent.vue';

const router = useRouter();
const store = useStore();

const canCreateDI = computed(() => store.getters.hasPermission('di:create'));

const handleCreate = () => {
  router.push({ name: 'CreateFailure' });
};

const handleRowClick = (item) => {
  router.push({ name: 'FailureDetail', params: { id: item.id } });
};
</script>
