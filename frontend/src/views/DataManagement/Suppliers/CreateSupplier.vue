<template>
  <div class="sh-page sh-form-page">
    <div class="sh-eyebrow mb-4">Reference data</div>
    <FournisseurForm
      title="Create Supplier"
      submit-button-text="Create Supplier"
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
import FournisseurForm from '@/components/Forms/FournisseurForm.vue'

const router = useRouter()

const handleCreated = (newFournisseur) => {
  router.push({
    name: 'SupplierDetail',
    params: { id: newFournisseur.id }
  })
}

const handleClose = () => {
  router.back()
}
</script>
