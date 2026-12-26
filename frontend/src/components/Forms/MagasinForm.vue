<template>
    <BaseForm
        v-model="formData"
        :title="isEditMode ? 'Edit warehouse' : 'Add warehouse'"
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
            <div class="sh-section-title mb-3">Warehouse Details</div>
            <v-row dense>
                <!-- Name: select from locations or free entry -->
                <v-col cols="12">
                    <v-select
                        v-model="nomSelection"
                        :items="lieuOptions"
                        item-title="label"
                        item-value="value"
                        label="Warehouse name"
                        placeholder="Choose a location or enter a name"
                        variant="outlined"
                        density="comfortable"
                        color="primary"
                        :loading="lieuxLoading"
                    />
                </v-col>

                <!-- Free text field when "Other" is selected -->
                <v-col cols="12" v-if="nomSelection === '__autre__'">
                    <FormField
                        v-model="formData.nom"
                        field-name="nom"
                        label="Custom name"
                        placeholder="Enter the warehouse name"
                    />
                </v-col>

                <v-col cols="12">
                    <FormCheckbox
                        v-model="formData.estMobile"
                        field-name="estMobile"
                        label="Mobile warehouse"
                    />
                </v-col>
            </v-row>
        </div>

        <div class="sh-form-section">
            <div class="sh-section-title mb-3">Address <span class="sh-section-optional">(optional)</span></div>
            <v-row dense>
                <v-col cols="4">
                    <FormField
                        v-model="formData.adresse.numero"
                        field-name="adresse.numero"
                        label="No."
                        placeholder="123"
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
                        placeholder="Paris"
                    />
                </v-col>
                <v-col cols="6">
                    <FormField
                        v-model="formData.adresse.code_postal"
                        field-name="adresse.code_postal"
                        label="Postal code"
                        placeholder="75000"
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
                        placeholder="Building A, Floor 3"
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
.sh-section-optional { font-size: 0.75rem; font-weight: 500; color: var(--sh-text-subtle); }
:deep(.field-label) {
  display: block;
  margin-bottom: 6px;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--sh-text-muted);
}
</style>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { BaseForm, FormField, FormCheckbox } from '@/components/common'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const emit = defineEmits(['created', 'updated', 'close'])

const props = defineProps({
    magasin: {
        type: Object,
        default: null
    }
})

const api = useApi(API_BASE_URL)
const isEditMode = computed(() => !!props.magasin)

// ── Lieux ──────────────────────────────────────────────────────────────────
const lieux = ref([])
const lieuxLoading = ref(false)

const lieuOptions = computed(() => [
    ...lieux.value.map(l => ({ label: l.nomLieu, value: l.nomLieu })),
    { label: 'Other (enter a name)', value: '__autre__' }
])

onMounted(async () => {
    lieuxLoading.value = true
    try {
        const res = await api.get('lieux/')
        lieux.value = Array.isArray(res) ? res : (res.results || [])
    } catch { /* silencieux */ }
    finally { lieuxLoading.value = false }
})

// ── Sélection nom ──────────────────────────────────────────────────────────
const nomSelection = ref('')

watch(nomSelection, (val) => {
    if (val && val !== '__autre__') {
        formData.value.nom = val
    } else if (val !== '__autre__') {
        formData.value.nom = ''
    }
})

// ── Formulaire ─────────────────────────────────────────────────────────────
const formData = ref({
    nom: '',
    estMobile: false,
    adresse: {
        numero: '',
        rue: '',
        ville: '',
        code_postal: '',
        pays: '',
        complement: null
    }
})

const validationSchema = {
    nom: ['required', { name: 'minLength', params: [2] }, { name: 'maxLength', params: [100] }],
    estMobile: [],
    'adresse.numero': [{ name: 'minLength', params: [1] }],
    'adresse.rue': [{ name: 'minLength', params: [2] }],
    'adresse.ville': [{ name: 'minLength', params: [2] }],
    'adresse.code_postal': [{ name: 'pattern', params: [/^[0-9]{4,6}$/], message: 'Postal code must be 4 to 6 digits' }],
    'adresse.pays': [{ name: 'minLength', params: [2] }]
}

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const close = () => emit('close')

// Initialiser en mode édition
watch(() => props.magasin, (newMagasin) => {
    if (newMagasin) {
        formData.value = {
            nom: newMagasin.nom || '',
            estMobile: newMagasin.estMobile || false,
            adresse: {
                numero: newMagasin.adresse?.numero || '',
                rue: newMagasin.adresse?.rue || '',
                ville: newMagasin.adresse?.ville || '',
                code_postal: newMagasin.adresse?.code_postal || '',
                pays: newMagasin.adresse?.pays || '',
                complement: newMagasin.adresse?.complement || null
            }
        }
        // Pré-sélectionner si le nom correspond à un lieu existant
        nomSelection.value = newMagasin.nom || '__autre__'
    }
}, { immediate: true, deep: true })

const save = async () => {
    loading.value = true
    errorMessage.value = ''
    successMessage.value = ''

    try {
        let response
        if (isEditMode.value) {
            response = await api.patch(`magasins/${props.magasin.id}/`, formData.value)
            successMessage.value = 'Warehouse updated successfully'
            emit('updated', response)
        } else {
            response = await api.post('magasins/', formData.value)
            successMessage.value = 'Warehouse created successfully'
            emit('created', { id: response.id, nom: response.nom, estMobile: response.estMobile })
        }
        setTimeout(() => emit('close'), 500)
    } catch (error) {
        errorMessage.value = error.message || 'An error occurred'
    } finally {
        loading.value = false
    }
}
</script>
