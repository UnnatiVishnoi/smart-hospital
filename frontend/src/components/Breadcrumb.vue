<template>
  <nav class="sh-breadcrumbs" aria-label="Breadcrumb">
    <router-link to="/" class="sh-crumb-link">Dashboard</router-link>
    <template v-for="(crumb, idx) in trail" :key="idx">
      <v-icon icon="mdi-chevron-right" size="14" class="sh-crumb-sep" />
      <router-link v-if="idx < trail.length - 1 && crumb.to" :to="crumb.to" class="sh-crumb-link">
        {{ crumb.label }}
      </router-link>
      <span v-else class="sh-crumb-current">{{ crumb.label }}</span>
    </template>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { BREADCRUMBS } from '@/utils/breadcrumbs'

const route = useRoute()

const trail = computed(() => {
  const name = route.name
  if (!name || name === 'Dashboard') return []
  const label = BREADCRUMBS[name] || route.meta?.title || String(name)
  const id = route.params?.id || route.params?.equipementReference
  const crumb = { label: id ? `${label} #${id}` : label, to: null }
  // Parent link: list page for detail routes
  const parentMap = {
    EquipmentDetail: 'EquipmentList', EditEquipment: 'EquipmentList',
    CounterDetail: 'EquipmentList', FailureDetail: 'FailureList',
    EditFailure: 'FailureList', InterventionDetail: 'InterventionList',
    EditIntervention: 'InterventionList', UserDetail: 'UserList',
    EditUser: 'UserList', UserPermissions: 'UserList',
    ConsumableDetail: 'Stocks', EditConsumable: 'Stocks',
    MagasinDetail: 'MagasinList', EditMagasin: 'MagasinList',
    ManufacturerDetail: 'ManufacturerList', EditManufacturer: 'ManufacturerList',
    SupplierDetail: 'SupplierList', EditSupplier: 'SupplierList',
    LocationDetail: 'LocationList', ModelEquipmentDetail: 'ModelEquipmentList',
    EditModelEquipment: 'ModelEquipmentList',
  }
  const parent = parentMap[name]
  return parent ? [{ label: BREADCRUMBS[parent] || parent, to: { name: parent } }, crumb] : [crumb]
})
</script>

<style scoped>
.sh-breadcrumbs {
  display: flex; align-items: center; flex-wrap: wrap; gap: 6px;
  font-size: 0.76rem; color: var(--sh-text-muted);
  margin-bottom: 18px;
}
.sh-crumb-link { color: var(--sh-text-muted); text-decoration: none; transition: color 140ms ease; }
.sh-crumb-link:hover { color: var(--sh-primary); }
.sh-crumb-current { color: var(--sh-text); font-weight: 600; }
.sh-crumb-sep { color: var(--sh-text-subtle); }
</style>
