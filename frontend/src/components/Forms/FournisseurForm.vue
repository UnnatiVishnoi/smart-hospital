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
        :submit-button-text="submitButtonText"
        :custom-cancel-action="true"
        @cancel="close"
        elevation="0"
    >
        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Supplier Information</div>
            <v-row dense>
                <v-col cols="12" md="6">
                    <FormField
                        v-model="formData.nom"
                        field-name="nom"
                        label="Supplier name"
                        placeholder="e.g. Legrand, ABB, Hager..."
                    />
                </v-col>
                <v-col cols="12" md="6">
                    <FormField
                        v-model="formData.email"
                        field-name="email"
                        label="Email"
                        type="email"
                        placeholder="contact@supplier.com"
                    />
                </v-col>
                <v-col cols="12" md="6">
                    <FormField
                        v-model="formData.numTelephone"
                        field-name="numTelephone"
                        label="Phone"
                        placeholder="01 23 45 67 89"
                    />
                </v-col>
                <v-col cols="12" md="6" class="d-flex align-center">
                    <FormCheckbox
                        v-model="formData.serviceApresVente"
                        field-name="serviceApresVente"
                        label="After-sales service"
                    />
                </v-col>
            </v-row>
        </div>

        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Address</div>
            <v-row dense>
                <v-col cols="4">
                    <FormField
                        v-model="formData.adresse.numero"
                        field-name="adresse.numero"
                        label="No."
                        placeholder="45"
                    />
                </v-col>
                <v-col cols="8">
                    <FormField
                        v-model="formData.adresse.rue"
                        field-name="adresse.rue"
                        label="Street"
                        placeholder="123 Main Street"
                    />
                </v-col>
                <v-col cols="6">
                    <FormField
                        v-model="formData.adresse.ville"
                        field-name="adresse.ville"
                        label="City"
                        placeholder="Marseille"
                    />
                </v-col>
                <v-col cols="6">
                    <FormField
                        v-model="formData.adresse.code_postal"
                        field-name="adresse.code_postal"
                        label="Postal code"
                        placeholder="13001"
                    />
                </v-col>
                <v-col cols="12">
                    <FormField
                        v-model="formData.adresse.pays"
                        field-name="adresse.pays"
                        label="Country"
                        placeholder="France"
                    />
                </v-col>
                <v-col cols="12">
                    <FormField
                        v-model="formData.adresse.complement"
                        field-name="adresse.complement"
                        label="Additional info"
                        placeholder="Floor 3, Office 12"
                    />
                </v-col>
            </v-row>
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
import { ref, watch } from 'vue'
import { BaseForm, FormField, FormCheckbox } from '@/components/common'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const props = defineProps({
    title: {
        type: String,
        default: 'Add supplier'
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
    connectedUserId: {
        type: Number,
        default: null
    }
})

const emit = defineEmits(['created', 'updated', 'close'])

const formData = ref({
    nom: '',
    email: null,
    numTelephone: null,
    serviceApresVente: false,
    adresse: {
        numero: '',
        rue: '',
        ville: '',
        code_postal: '',
        pays: '',
        complement: null
    }
})

const originalData = ref(null)

const validationSchema = {
    nom: ['required', { name: 'minLength', params: [2] }],
    email: ['email'],
    numTelephone: ['phone'],
    'adresse.numero': [{ name: 'minLength', params: [1] }],
    'adresse.rue': [{ name: 'minLength', params: [2] }],
    'adresse.ville': [{ name: 'minLength', params: [2] }],
    'adresse.code_postal': [{ name: 'pattern', params: [/^[0-9]{4,6}$/], message: 'Postal code must be 4 to 6 digits' }],
    'adresse.pays': [{ name: 'minLength', params: [2] }]
}

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

// Initialiser les données
watch(() => props.initialData, (newData) => {
    if (newData && Object.keys(newData).length > 0) {
        formData.value = {
            nom: newData.nom || '',
            email: newData.email || null,
            numTelephone: newData.numTelephone || null,
            serviceApresVente: newData.serviceApresVente || false,
            adresse: {
                numero: newData.adresse?.numero || '',
                rue: newData.adresse?.rue || '',
                ville: newData.adresse?.ville || '',
                code_postal: newData.adresse?.code_postal || '',
                pays: newData.adresse?.pays || '',
                complement: newData.adresse?.complement || null
            }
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
    changes.adresse = {}

    // Champs simples
    const simpleFields = ['nom', 'email', 'numTelephone', 'serviceApresVente']
    simpleFields.forEach((field) => {
        if (formData.value[field] !== originalData.value[field]) {
            changes[field] = {
                ancienne: originalData.value[field],
                nouvelle: formData.value[field]
            }
        }
    })

    // Adresse
    const addressFields = ['numero', 'rue', 'ville', 'code_postal', 'pays', 'complement']
    addressFields.forEach((field) => {
        if (formData.value.adresse[field] !== originalData.value.adresse[field]) {
            changes.adresse[field] = {
                ancienne: originalData.value.adresse[field],
                nouvelle: formData.value.adresse[field]
            }
        }
    })

    // Supprimer adresse si vide
    if (Object.keys(changes.adresse).length === 0) {
        delete changes.adresse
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

            const response = await api.put(`fournisseurs/${props.initialData.id}/`, changes)
            console.log('Supplier updated successfully:', response)

            successMessage.value = 'Supplier updated successfully'
            emit('updated', response)
        } else {
            // Mode création
            const response = await api.post('fournisseurs/', formData.value)
            console.log('Supplier created successfully:', response)
            
            const newFournisseur = {
                id: response.id,
                nom: response.nom
            }
            
            successMessage.value = 'Supplier created successfully'
            emit('created', newFournisseur)
        }

        setTimeout(() => {
            emit('close')
        }, 1500)
    } catch (error) {
        console.error('Error saving the supplier:', error)
        errorMessage.value = 'Error saving the supplier'
    } finally {
        loading.value = false
    }
}
</script>
