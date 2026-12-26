<template>
  <div class="sh-page">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Administration</div>
        <h1 class="sh-title">Data Export</h1>
        <p class="sh-subtitle">Select a dataset, file format, and fields to generate a report.</p>
      </div>
    </div>

    <v-card class="pa-6">
      <v-alert
        v-if="errorMessage"
        type="error"
        variant="tonal"
        closable
        class="mb-6"
        @click:close="errorMessage = null"
      >
        {{ errorMessage }}
      </v-alert>

      <v-form @submit.prevent="handleExport" ref="exportForm">
        <div class="sh-section-title mb-4">Export configuration</div>
        <v-row>
          <!-- Type d'export -->
          <v-col cols="12" md="6">
            <FormSelect
              v-model="form.exportType"
              field-name="exportType"
              :items="availableExportTypes"
              item-title="label"
              item-value="value"
              label="Data Type to Export"
              @update:modelValue="onExportTypeChange"
            />
          </v-col>

          <!-- Format de fichier -->
          <v-col cols="12" md="6">
            <FormSelect
              v-model="form.fileType"
              field-name="fileType"
              :items="fileTypes"
              item-title="title"
              item-value="value"
              label="File Format"
            />
          </v-col>

          <!-- Inclure les données archivées -->
          <v-col cols="12" md="6">
            <FormSelect
              v-model="form.includeArchived"
              field-name="includeArchived"
              :items="filteredArchiveOptions"
              item-title="label"
              item-value="value"
              label="Archived Data"
              :disabled="isArchiveOptionDisabled"
            />
          </v-col>

          <!-- Filtres conditionnels -->
          <v-col cols="12" md="6" v-if="requiresEquipementId">
            <FormSelect
              v-model="form.equipementId"
              field-name="equipementId"
              :items="equipementList"
              item-title="designation"
              item-value="id"
              :label="equipementIdLabel"
              :loading="isFiltersLoading"
            />
          </v-col>

          <v-col cols="12" md="6" v-if="requiresMagasinId">
            <FormSelect
              v-model="form.magasinId"
              field-name="magasinId"
              :items="magasinList"
              item-title="nom"
              item-value="id"
              :label="magasinIdLabel"
              :loading="isFiltersLoading"
            />
          </v-col>

          <v-col cols="12" md="6" v-if="requiresUtilisateurId">
            <FormSelect
              v-model="form.utilisateurId"
              field-name="utilisateurId"
              :items="utilisateurList"
              item-title="displayName"
              item-value="id"
              :label="utilisateurIdLabel"
              :loading="isFiltersLoading"
            />
          </v-col>

          <v-col cols="12" md="6" v-if="requiresConsoId">
            <FormSelect
              v-model="form.consoId"
              field-name="consoId"
              :items="consoList"
              item-title="designation"
              item-value="id"
              :label="consoIdLabel"
              :loading="isFiltersLoading"
            />
          </v-col>

          <!-- Période d'export (placée à la fin et alignée) -->
          <v-col cols="12" v-if="requiresDateFilter">
            <v-row>
              <v-col cols="12" md="6">
                <v-text-field
                  v-model="form.startDate"
                  label="Start Date (Optional)"
                  type="date"
                  variant="outlined"
                  color="primary"
                  density="comfortable"
                  clearable
                ></v-text-field>
              </v-col>

              <v-col cols="12" md="6">
                <v-text-field
                  v-model="form.endDate"
                  label="End Date (Optional)"
                  type="date"
                  variant="outlined"
                  color="primary"
                  density="comfortable"
                  clearable
                ></v-text-field>
              </v-col>
            </v-row>
          </v-col>

          <!-- Columns -->
          <v-col cols="12">
            <v-card class="mb-4">
              <v-card-title class="py-3">
                <span class="sh-section-title">Specific Fields</span>
                <v-spacer />
                <span v-if="form.exportType && availableFields.length" class="sh-badge sh-badge--info sh-numeric">
                  {{ form.columns.length }} / {{ availableFields.length }} selected
                </span>
              </v-card-title>
              <v-divider></v-divider>
              
              <div class="pa-4">
                <div v-if="!form.exportType" class="sh-empty">
                  <div class="sh-empty-icon"><v-icon icon="mdi-table-arrow-down" size="24" /></div>
                  <div class="sh-section-title">Select a data type</div>
                  <p class="sh-subtitle">Choose a data type above to view the available fields.</p>
                </div>

                <div v-else-if="isFieldsLoading" class="d-flex justify-center py-4">
                  <v-progress-circular indeterminate color="primary"></v-progress-circular>
                </div>

                <template v-else>
                  <div v-if="availableFields.length > 0">
                    <div class="mb-4 d-flex align-center flex-wrap ga-2">
                      <v-btn
                        size="small"
                        variant="tonal"
                        color="primary"
                        @click="form.columns = availableFields.map(f => f.value)"
                      >
                        Select All
                      </v-btn>
                      <v-btn
                        size="small"
                        variant="outlined"
                        @click="form.columns = []"
                      >
                        Deselect All
                      </v-btn>
                    </div>
                    
                    <v-row dense>
                      <v-col
                        cols="12" sm="6" md="4" lg="3"
                        v-for="field in availableFields"
                        :key="field.value"
                      >
                        <v-checkbox
                          v-model="form.columns"
                          :label="field.label"
                          :value="field.value"
                          hide-details
                          density="compact"
                          color="primary"
                        ></v-checkbox>
                      </v-col>
                    </v-row>
                  </div>
                  
                  <div v-else class="sh-empty">
                    <div class="sh-empty-icon"><v-icon icon="mdi-format-list-checks" size="24" /></div>
                    <p class="sh-subtitle">No specific fields found for this export type.</p>
                  </div>
                </template>
              </div>
            </v-card>
          </v-col>
        </v-row>

        <div class="d-flex justify-end mt-4 pt-4 border-t-sh">
          <v-btn color="primary" size="large" type="submit" prepend-icon="mdi-download">
            Export Data
          </v-btn>
        </div>
      </v-form>
    </v-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'
import http from '@/composables/http'
import { FormSelect, FormField } from '@/components/Forms/inputType'

const api = useApi()
const store = useStore()

const availableFields = ref([])
const isFieldsLoading = ref(false)
const isFiltersLoading = ref(false)
const errorMessage = ref(null)

const equipementList = ref([])
const magasinList = ref([])
const utilisateurList = ref([])
const consoList = ref([])

onMounted(async () => {
  isFiltersLoading.value = true
  try {
    const [eqRes, magRes, userRes, consoRes] = await Promise.all([
      api.get('equipements/'),
      api.get('magasins/'),
      api.get('utilisateurs/'),
      api.get('consommables/')
    ])
    equipementList.value = eqRes?.results || eqRes || []
    magasinList.value = magRes?.results || magRes || []
    const rawUsers = userRes?.results || userRes || []
    utilisateurList.value = rawUsers.map(u => ({
      ...u,
      displayName: `${u.nomUtilisateur} (${u.prenom} ${u.nomFamille})`
    }))
    consoList.value = consoRes?.results || consoRes || []
  } catch (error) {
    console.error('Error fetching dependencies:', error)
  } finally {
    isFiltersLoading.value = false
  }
})

const form = reactive({
  exportType: null,
  fileType: 'csv',
  includeArchived: 'no',
  columns: [],
  equipementId: '',
  magasinId: '',
  utilisateurId: '',
  consoId: '',
  startDate: '',
  endDate: '',
})

const fileTypes = [
  { title: 'CSV', value: 'csv' },
  { title: 'Excel (XLSX)', value: 'xlsx' },
]

const archivedOptions = [
  { label: 'Active Data Only', value: 'no' },
  { label: 'Archived Data Only', value: 'yes' },
  { label: 'Include All', value: 'both' },
]

const filteredArchiveOptions = computed(() => {
  if (availableFields.value?.some(f => f.value === 'archive')) {
    return archivedOptions
  }
  return archivedOptions.filter(option => option.value !== 'both' && option.value !== 'yes')
})

const isArchiveOptionDisabled = computed(() => {
  return !availableFields.value?.some(f => f.value === 'archive')
})

const exportTypes = [
  { label: 'Equipment', value: 'equipement', permission: 'export:eq' },
  { label: 'Equipment Statuses', value: 'statut_equipement', permission: 'export:eqstatus' },
  { label: 'Work Orders', value: 'bt', permission: 'export:bt' },
  { label: 'Intervention Requests', value: 'di', permission: 'export:di' },
  { label: 'Consumables', value: 'conso', permission: 'export:cons' },
  { label: 'Consumable Purchase History', value: 'historique_achat_conso', permission: 'export:histcons' },
  { label: 'Warehouse Stock', value: 'stock', permission: 'export:stockmag' },
  { label: 'Warehouses', value: 'magasins', permission: 'export:mag' },
  { label: 'Warehouse Issue History', value: 'historique_sortie_magasin', permission: 'export:histmag' },
  { label: 'System Logs', value: 'logs', permission: 'export:logs' },
  { label: 'Suppliers', value: 'fournisseur', permission: 'export:sup' },
  { label: 'Manufacturers', value: 'fabricant', permission: 'export:man' },
  { label: 'Equipment Models', value: 'modele_equipement', permission: 'export:eqmod' },
  { label: 'Locations', value: 'lieu', permission: 'export:lieu' },
  { label: 'Numeric Counters', value: 'compteur', permission: 'export:cp' },
  { label: 'Counter Thresholds', value: 'seuils_compteur', permission: 'export:seuils' },
  { label: 'Frequencies', value: 'periodicites', permission: 'export:periodicites' },
  { label: 'Users', value: 'users', permission: 'export:user' },
]

const availableExportTypes = computed(() => {
  return exportTypes.filter(type => store.getters.hasPermission(type.permission))
})

const requiresEquipementId = computed(() => {
  const types = ['statut_equipement', 'bt', 'di', 'compteur', 'seuils_compteur', 'periodicites']
  return types.includes(form.exportType)
})

const requiresDateFilter = computed(() => {
  const types = ['statut_equipement', 'bt', 'di', 'historique_achat_conso', 'historique_sortie_magasin', 'logs', 'periodicites']
  return types.includes(form.exportType)
})

const requiresMagasinId = computed(() => {
  const types = ['stock', 'historique_sortie_magasin']
  return types.includes(form.exportType)
})

const requiresUtilisateurId = computed(() => {
  const types = ['logs']
  return types.includes(form.exportType)
})

const requiresConsoId = computed(() => {
  const types = ['historique_achat_conso']
  return types.includes(form.exportType)
})

const selectedLabel = computed(() => {
  const found = exportTypes.find(t => t.value === form.exportType)
  return found ? found.label : ''
})

const equipementIdLabel = computed(() =>
  `Equipment ID (Optional) - select a ${selectedLabel.value}`
)

const magasinIdLabel = computed(() =>
  `Warehouse ID (Optional) - select a ${selectedLabel.value}`
)

const utilisateurIdLabel = computed(() =>
  `User ID (Optional) - select a ${selectedLabel.value}`
)

const consoIdLabel = computed(() =>
  `Consumable ID (Optional) - select a ${selectedLabel.value}`
)

const onExportTypeChange = async () => {
  // Reset columns when type changes
  form.columns = []
  
  if (!form.exportType) {
    availableFields.value = []
    return
  }

  isFieldsLoading.value = true
  try {
    const response = await api.get('export/fields/', { exportType: form.exportType })
    console.log(response)
    if (response && response.fields) {
      availableFields.value = response.fields
      form.columns = response.fields.map(field => field.value)
    } else {
      availableFields.value = []
      form.columns = []
    }
  } catch (error) {
    console.error('Error fetching fields:', error)
    availableFields.value = []
    form.columns = []
  } finally {
    isFieldsLoading.value = false
  }
}

const handleExport = async () => {
  errorMessage.value = null // reset 
  if (!form.exportType) {
    errorMessage.value = "Please select a data type to export."
    return
  }
  
  const params = {}
  params.exportType = form.exportType
  params.fileType = form.fileType
  params.includeArchived = form.includeArchived
  
  if (form.columns && form.columns.length > 0) {
    params.columns = form.columns.join(',')
  }

  if (requiresEquipementId.value && form.equipementId) {
    params.equipementId = form.equipementId
  }
  if (requiresMagasinId.value && form.magasinId) {
    params.magasinId = form.magasinId
  }
  if (requiresUtilisateurId.value && form.utilisateurId) {
    params.utilisateurId = form.utilisateurId
  }
  if (requiresConsoId.value && form.consoId) {
    params.consoId = form.consoId
  }
  
  if (requiresDateFilter.value) {
    if (form.startDate) params.startDate = form.startDate
    if (form.endDate) params.endDate = form.endDate
  }

  try {
    const response = await http.get('export/', {
      params,
      responseType: 'blob'
    })

    let filename = `${form.exportType}.${form.fileType}`
    const disposition = response.headers['content-disposition']
    if (disposition && disposition.indexOf('attachment') !== -1) {
      const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/
      const matches = filenameRegex.exec(disposition)
      if (matches != null && matches[1]) {
        filename = matches[1].replace(/['"]/g, '')
      }
    }

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
    
  } catch (error) {
    console.error('Export error:', error)
    if (error.response && error.response.data instanceof Blob) {
      try {
        const textData = await error.response.data.text()
        const errJson = JSON.parse(textData)
        if (errJson.error) {
          errorMessage.value = errJson.error
          return
        }
      } catch (e) {
        console.error('Unable to read Blob error', e)
      }
    } else if (error.response && error.response.data && error.response.data.error) {
      errorMessage.value = error.response.data.error
      return
    }
    errorMessage.value = "An error occurred while exporting data."
  }
}
</script>

<style scoped>
.border-t-sh { border-top: 1px solid var(--sh-border); }
</style>
