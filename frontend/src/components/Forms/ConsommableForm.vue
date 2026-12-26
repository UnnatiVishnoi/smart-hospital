<template>
    <BaseForm
        v-model="formData"
        :title="isEdit ? 'Edit consumable' : 'Add consumable'"
        title-class="sh-section-title"
        :validation-schema="validationSchema"
        :loading="loading"
        :error-message="errorMessage"
        :success-message="successMessage"
        :handleSubmit="save"
        :custom-cancel-action="close"
        elevation="0"
    >
        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Consumable Details</div>
            <v-row dense>
                <v-col cols="12" md="8">
                    <FormField
                        v-model="formData.designation"
                        field-name="designation"
                        label="Name"
                        placeholder="Enter the consumable name"
                    />
                </v-col>

                <v-col cols="12" md="4">
                    <FormField
                        v-model="formData.seuilStockFaible"
                        field-name="seuilStockFaible"
                        label="Low stock threshold (optional)"
                        placeholder="0"
                        type="number"
                    />
                </v-col>
            </v-row>
        </div>

        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Image</div>
            <FormFileInput
                label="Consumable image (optional)"
                placeholder="Select an image"
                accept="image/*"
                prepend-inner-icon="mdi-camera"
                @update:model-value="handleFileUpload"
            />
        </div>
    </BaseForm>
</template>

<style scoped>
.sh-form-section {
  padding: 16px 18px;
  margin-bottom: 16px;
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  background: var(--sh-surface-subtle);
}
:deep(.field-label) {
  display: block;
  margin-bottom: 6px;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--sh-text-muted);
}
</style>

<script setup>
import { ref, watch, computed, onMounted } from 'vue'
import { BaseForm, FormField, FormFileInput } from '@/components/common'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const props = defineProps({
    initialData: {
        type: Object,
        default: null
    }
})

const emit = defineEmits(['created', 'updated', 'close'])

const formData = ref({
    designation: '',
    seuilStockFaible: null,
    lienImageConsommable: null
})

const isEdit = computed(() => !!props.initialData)

const validationSchema = {
    designation: ['required', { name: 'minLength', params: [2] }, { name: 'maxLength', params: [50] }],
    seuilStockFaible: ['numeric', 'positive']
}

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const close = () => {
    emit('close')
}

const handleFileUpload = (file) => {
    formData.value.lienImageConsommable = file
}

const initForm = () => {
    if (props.initialData) {
        formData.value = {
            designation: props.initialData.designation,
            seuilStockFaible: props.initialData.seuilStockFaible,
            lienImageConsommable: null // On ne charge pas l'image existante dans l'input file
        }
    }
}

watch(() => props.initialData, () => {
    initForm()
}, { deep: true })

onMounted(() => {
    initForm()
})

const save = async () => {
    loading.value = true
    errorMessage.value = ''
    successMessage.value = ''

    const api = useApi(API_BASE_URL)

    const formDataToSend = new FormData()
    formDataToSend.append('designation', formData.value.designation)
    
    if (formData.value.seuilStockFaible !== null && formData.value.seuilStockFaible !== '') {
        formDataToSend.append('seuilStockFaible', formData.value.seuilStockFaible)
    }
    
    if (formData.value.lienImageConsommable instanceof File) {
        formDataToSend.append('lienImageConsommable', formData.value.lienImageConsommable)
    }

    try {
        let response
        if (isEdit.value) {
            response = await api.patch(`consommables/${props.initialData.id}/`, formDataToSend, {
                headers: { 'Content-Type': 'multipart/form-data' }
            })
            successMessage.value = 'Consumable updated successfully'
            emit('updated', response)
        } else {
            // Pour déboguer FormData, il faut itérer dessus
            for (let [key, value] of formDataToSend.entries()) {
                console.log(`${key}:`, value);
            }
            
            // Ne PAS définir manuellement 'multipart/form-data', axios le fait automatiquement avec le bon boundary
            response = await api.post('consommables/', formDataToSend)
            successMessage.value = 'Consumable created successfully'
            emit('created', response)
        }
        
        setTimeout(() => {
            emit('close')
        }, 500)
    } catch (error) {
        console.error('Error saving the consumable:', error)
        errorMessage.value = error.message || 'An error occurred while saving the consumable'
    } finally {
        loading.value = false
    }
}
</script>
