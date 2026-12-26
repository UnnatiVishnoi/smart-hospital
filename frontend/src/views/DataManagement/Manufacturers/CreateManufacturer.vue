<template>
  <div class="sh-page sh-form-page">
    <div class="sh-eyebrow mb-4">Reference data</div>
    <FabricantForm
      title="Create Manufacturer"
      submit-button-text="Create Manufacturer"
      @created="handleCreated"
      @close="handleClose"
    />
  </div>
</template>

<style scoped>
.sh-form-page { max-width: 960px; }
</style>

<script setup>
import { useRouter } from 'vue-router'
import FabricantForm from '@/components/Forms/FabricantForm.vue'

const router = useRouter()

const handleCreated = (newFabricant) => {
  router.push({
    name: 'ManufacturerDetail',
    params: { id: newFabricant.id }
  })
}

const handleClose = () => {
  router.back()
}
</script>
