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
            <div class="sh-section-title mb-3">Location Details</div>
            <v-row dense>
                <v-col cols="12" md="6">
                    <FormField
                        v-model="formData.nomLieu"
                        field-name="nomLieu"
                        label="Location name"
                        placeholder="Enter the location name"
                    />
                </v-col>

                <v-col cols="12" md="6">
                    <FormSelect
                        v-model="typeLieuSelection"
                        field-name="typeLieu"
                        label="Location type"
                        :items="LOCATION_TYPE_OPTIONS"
                        @update:model-value="onTypeLieuChange"
                    />
                </v-col>

                <v-col cols="12" v-if="typeLieuSelection === 'Autre'">
                    <FormField
                        v-model="formData.typeLieu"
                        field-name="typeLieuAutre"
                        label="Specify location type"
                        placeholder="Enter the location type"
                    />
                </v-col>

                <v-col cols="12" v-if="showLienPlan">
                    <FormField
                        v-model="formData.lienPlan"
                        field-name="lienPlan"
                        label="Link to floor plan (optional)"
                        placeholder="https://..."
                    />
                </v-col>
            </v-row>
        </div>

        <div v-if="showParentSelection" class="sh-form-section">
            <div class="sh-section-title mb-3">Parent Location <span class="sh-section-optional">(optional)</span></div>

            <!-- TreeView mode -->
            <template v-if="useTreeView">
                <div class="sh-tree-box">
                    <p v-if="!locations || locations.length === 0" class="sh-subtitle text-center" style="margin: 0;">
                        No locations available
                    </p>
                    <VTreeview 
                        v-else 
                        :items="locations" 
                        item-value="id" 
                        item-title="nomLieu"
                        v-model:opened="openNodes"
                        activatable
                        hoverable
                        rounded
                        density="compact"
                    >
                        <template #prepend="{ item }">
                            <v-checkbox
                                :model-value="isSelected(item)"
                                @update:model-value="() => onSelect(item)"
                                density="compact"
                                hide-details
                                color="primary"
                            ></v-checkbox>
                        </template>
                    </VTreeview>

                    <v-chip 
                        v-if="selectedParent" 
                        color="primary" 
                        class="mt-2" 
                        closable 
                        @click:close="selectedParent = null; formData.lieuParent = null"
                    >
                        <v-icon start>mdi-map-marker</v-icon>
                        Parent location: {{ selectedParent.nomLieu }}
                    </v-chip>
                    
                    <v-alert v-if="!selectedParent" type="info" variant="tonal" density="compact" class="mt-2">
                        <v-icon start>mdi-information</v-icon>
                        No parent location selected - This location will be at the root
                    </v-alert>
                </div>
            </template>

            <!-- Simple select mode -->
            <template v-else>
                <FormSelect
                    v-model="formData.lieuParent"
                    field-name="lieuParent"
                    label="Parent location (optional)"
                    :items="locations"
                    item-title="nomLieu"
                    item-value="id"
                    clearable
                    @change="console.log('Parent location selected:', formData.lieuParent)"
                />
            </template>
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
.sh-tree-box {
  padding: 14px;
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  background: var(--sh-surface);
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
import { ref, computed, watch } from 'vue'
import { VTreeview } from 'vuetify/labs/components'
import { BaseForm, FormField, FormSelect } from '@/components/common'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL, LOCATION_TYPE_LABELS, LOCATION_TYPE_OPTIONS } from '@/utils/constants'

const props = defineProps({
    title: {
        type: String,
        default: 'Add location'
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
    parentId: {
        type: Number,
        default: null
    },
    locations: {
        type: Array,
        default: () => []
    },
    useTreeView: {
        type: Boolean,
        default: true
    },
    showLienPlan: {
        type: Boolean,
        default: true
    },
    showParentSelection: {
        type: Boolean,
        default: true
    }
})

const emit = defineEmits(['created', 'updated', 'close'])

const formData = ref({
    nomLieu: '',
    typeLieu: '',
    lienPlan: '',
    lieuParent: props.parentId
})

const typeLieuSelection = ref('')

const onTypeLieuChange = (val) => {
    if (val !== 'Autre') {
        formData.value.typeLieu = val
    } else {
        formData.value.typeLieu = ''
    }
}

const validationSchema = {
    nomLieu: ['required', { name: 'minLength', params: [2] }, { name: 'maxLength', params: [50] }],
    typeLieu: ['required', { name: 'minLength', params: [2] }, { name: 'maxLength', params: [50] }],
    lienPlan: []
}

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const selectedParent = ref(null)
const openNodes = ref([])

// Récupère le chemin d'ancêtres (liste d'ids) pour pouvoir ouvrir l'arborescence
// jusqu'au lieu cible.
const getPathToNode = (nodes, targetId, currentPath = []) => {
    if (!nodes) return null
    for (const node of nodes) {
        if (node.id == targetId) {
            return currentPath
        }
        if (node.children && node.children.length > 0) {
            const result = getPathToNode(node.children, targetId, [...currentPath, node.id])
            if (result) return result
        }
    }
    return null
}

// Initialiser les données
watch(() => props.initialData, (newData) => {
    if (newData && Object.keys(newData).length > 0) {
        formData.value = {
            nomLieu: newData.nomLieu || '',
            typeLieu: newData.typeLieu || '',
            lienPlan: newData.lienPlan || '',
            lieuParent: newData.lieuParent || props.parentId
        }
        const type = newData.typeLieu || ''
        typeLieuSelection.value = Object.keys(LOCATION_TYPE_LABELS).includes(type) ? type : (type ? 'Autre' : '')
    }
}, { immediate: true, deep: true })

// Trouver le lieu parent dans la hiérarchie
const findLieuById = (locations, id) => {
    for (const lieu of locations) {
        if (lieu.id === id) return lieu
        if (lieu.children) {
            const found = findLieuById(lieu.children, id)
            if (found) return found
        }
    }
    return null
}

// Initialiser le parent si fourni
watch(() => [props.parentId, props.locations], ([newParentId, newLocations]) => {
    if (newParentId && newLocations && newLocations.length > 0 && props.useTreeView) {
        selectedParent.value = findLieuById(newLocations, newParentId)
        formData.value.lieuParent = newParentId
    }
}, { immediate: true, deep: true })

// Ouvrir automatiquement l'arborescence jusqu'au parent sélectionné.
watch(
    [() => formData.value.lieuParent, () => props.locations, () => props.useTreeView],
    ([lieuParentId, locations, useTreeView]) => {
        if (!useTreeView || !lieuParentId || !locations || locations.length === 0) return

        const path = getPathToNode(locations, lieuParentId)
        if (path) {
            openNodes.value = Array.from(new Set([...(openNodes.value || []), ...path]))
        }
    },
    { immediate: true, deep: true }
)

// Gestion de la sélection dans le TreeView
const isSelected = (item) => {
    return selectedParent.value && selectedParent.value.id === item.id
}

const onSelect = (item) => {
    if (isSelected(item)) {
        selectedParent.value = null
        formData.value.lieuParent = null
    } else {
        selectedParent.value = item
        formData.value.lieuParent = item.id
    }
}

// Synchroniser formData.lieuParent avec selectedParent
watch(() => selectedParent.value, (newParent) => {
    if (props.useTreeView) {
        formData.value.lieuParent = newParent ? newParent.id : null
    }
})

const close = () => {
    emit('close')
}

const save = async () => {
    loading.value = true
    errorMessage.value = ''
    successMessage.value = ''

    const api = useApi(API_BASE_URL)

    const payload = {
        nomLieu: formData.value.nomLieu,
        typeLieu: formData.value.typeLieu,
        lienPlan: formData.value.lienPlan || null,
        lieuParent: formData.value.lieuParent
    }

    console.log(JSON.stringify(payload, null, 2))

    try {
        if (props.isEdit) {
            // Mode édition
            const response = await api.patch(`lieux/${props.initialData.id}/`, payload)
            console.log('Location updated successfully:', response)
            
            successMessage.value = 'Location updated successfully'
            emit('updated', response)
        } else {
            // Mode création
            const response = await api.post('lieux/', payload)
            console.log('Location created successfully:', response)
            
            const newLieu = {
                id: response.id,
                nomLieu: response.nomLieu,
                typeLieu: response.typeLieu,
                lienPlan: response.lienPlan,
                lieuParent: response.lieuParent
            }
            
            successMessage.value = 'Location created successfully'
            emit('created', newLieu)
        }
        
        setTimeout(() => {
            emit('close')
        }, 1500)
    } catch (error) {
        console.error('Error saving the location:', error)
        errorMessage.value = error.message || 'An error occurred while saving the location'
    } finally {
        loading.value = false
    }
}
</script>
