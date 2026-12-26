<template>
    <BaseForm
        v-model="formData"
        :title="title"
        title-class="sh-section-title"
        :validation-schema="validationSchema"
        :loading="loading"
        :error-message="errorMessage"
        :success-message="successMessage"
        :handleSubmit="save"
        :custom-cancel-action="close"
        :submit-button-text="submitButtonText"
        elevation="0"
    >
        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Model Details</div>
            <v-row dense>
                <v-col cols="12" md="6">
                    <FormField
                        v-model="formData.nom"
                        field-name="nom"
                        label="Model name"
                        placeholder="e.g. S7-1200, TeSys D, iC60N..."
                    />
                </v-col>

                <v-col cols="12" md="6">
                    <FormSelect
                        v-model="formData.fabricant"
                        field-name="fabricant"
                        label="Manufacturer"
                        :items="fabricants"
                        item-title="nom"
                        item-value="id"
                        return-object
                        clearable
                    >
                        <template #append-item>
                            <v-divider />
                            <v-list-item class="text-primary" @click="showFabricantModal = true">
                                <v-list-item-title>
                                    <v-icon start size="18">mdi-plus</v-icon>
                                    Add manufacturer
                                </v-list-item-title>
                            </v-list-item>
                        </template>
                    </FormSelect>
                </v-col>
            </v-row>
        </div>
    </BaseForm>

    <!-- Manufacturer dialog -->
    <v-dialog v-model="showFabricantModal" max-width="600" scrollable>
        <v-card>
            <v-card-text class="pa-6">
                <FabricantForm @created="onFabricantCreated" @close="showFabricantModal = false" />
            </v-card-text>
        </v-card>
    </v-dialog>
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
import { ref, watch } from 'vue'
import { BaseForm, FormField, FormSelect } from '@/components/common'
import FabricantForm from '@/components/Forms/FabricantForm.vue'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const props = defineProps({
    title: {
        type: String,
        default: 'Add equipment model'
    },
    submitButtonText: {
        type: String,
        default: 'Create'
    },
    isEdit: {
        type: Boolean,
        default: false
    },
    initialData: {
        type: Object,
        default: () => ({})
    },
    fabricants: {
        type: Array,
        required: true
    },
    connectedUserId: {
        type: Number,
        default: null
    }
})

const emit = defineEmits(['created', 'updated', 'close', 'fabricant-created'])

const formData = ref({
    nom: '',
    fabricant: null
})

const originalData = ref(null)

const validationSchema = {
    nom: ['required', { name: 'minLength', params: [2] }],
    fabricant: ['required']
}

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const showFabricantModal = ref(false)

// Initialiser les données
watch(() => props.initialData, (newData) => {
    if (newData && Object.keys(newData).length > 0) {
        formData.value = {
            nom: newData.nom || '',
            fabricant: newData.fabricant || null
        }
        if (props.isEdit) {
            originalData.value = JSON.parse(JSON.stringify(formData.value))
        }
    }
}, { immediate: true, deep: true })

const close = () => {
    emit('close')
}

const detectChanges = () => {
    if (!props.isEdit || !originalData.value) return null

    const changes = {}

    // Vérifier le nom
    if (formData.value.nom !== originalData.value.nom) {
        changes.nom = {
            "ancienne": originalData.value.nom,
            "nouvelle": formData.value.nom
        }
    }

    // Vérifier le fabricant
    const currentFabricantId = formData.value.fabricant?.id || formData.value.fabricant
    const originalFabricantId = originalData.value.fabricant?.id || originalData.value.fabricant

    if (currentFabricantId !== originalFabricantId) {
        changes.fabricant = {
            "ancienne": originalFabricantId,
            "nouvelle": currentFabricantId
        }
    }

    return changes
}

const save = async () => {
    loading.value = true
    errorMessage.value = ''
    successMessage.value = ''

    const api = useApi(API_BASE_URL)

    try {
        if (props.isEdit) {
            // Mode édition
            const changes = detectChanges()
            
            if (!changes || Object.keys(changes).length === 0) {
                errorMessage.value = 'No changes detected'
                loading.value = false
                return
            }

            if (props.connectedUserId) {
                changes.user = props.connectedUserId
            }

            const response = await api.put(`modele-equipements/${props.initialData.id}/`, changes)
            console.log('Model updated successfully:', response)
            
            successMessage.value = 'Equipment model updated successfully'
            emit('updated', response)
        } else {
            // Mode création
            const payload = {
                nom: formData.value.nom,
                fabricant: formData.value.fabricant?.id || formData.value.fabricant
            }

            console.log('payload : ', payload)

            const response = await api.post('modele-equipements/', payload)
            const modeleCreated = {
                id: response.id,
                nom: formData.value.nom,
                fabricant: formData.value.fabricant?.id || formData.value.fabricant
            }
            console.log('Model submitted:', modeleCreated)
            successMessage.value = 'Model created successfully'
            emit('created', modeleCreated)
        }
        
        setTimeout(() => {
            emit('close')
        }, 1500)
    } catch (error) {
        console.error(error)
        errorMessage.value = error.message || 'An error occurred while saving the model'
    } finally {
        loading.value = false
    }
}

const onFabricantCreated = (newFab) => {
    emit('fabricant-created', newFab)
    formData.value.fabricant = newFab
}
</script>
