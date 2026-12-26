<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <div class="d-flex align-center flex-wrap ga-3">
          <h1 class="sh-title">Intervention Request {{ formatDINumber(defaillance?.id) }}</h1>
          <span
            v-if="defaillance?.statut"
            class="sh-badge"
            :class="`sh-badge--${failureStatusTone(defaillance.statut)}`"
          >
            <span class="sh-dot" style="background: currentColor" />
            {{ FAILURE_STATUS[defaillance.statut] || defaillance.statut }}
          </span>
          <span v-if="defaillance?.archive" class="sh-badge sh-badge--neutral">Archived</span>
        </div>
        <p class="sh-subtitle">{{ defaillance?.nom || 'Intervention request details and workflow' }}</p>
      </div>
      <div class="d-flex flex-wrap align-center ga-2">
        <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="goBack">Back</v-btn>
        <v-btn
          v-if="canEditFailure"
          variant="outlined"
          prepend-icon="mdi-pencil-outline"
          @click="editCurrentFailure"
        >
          Edit
        </v-btn>
        <v-btn
          v-if="canEditFailure"
          variant="outlined"
          color="error"
          prepend-icon="mdi-delete-outline"
          @click="showDeleteModal = true"
        >
          Delete
        </v-btn>
      </div>
    </div>

    <FormAlert
      v-if="errorMessage"
      :message="errorMessage"
      type="error"
      dismissible
      class="mb-4"
      @close="errorMessage = ''"
    />
    <FormAlert
      v-if="successMessage"
      :message="successMessage"
      type="success"
      dismissible
      class="mb-4"
      @close="successMessage = ''"
    />

    <div v-if="loading" class="sh-skeleton" style="height: 320px" aria-label="Loading request details" />

    <v-row v-else-if="defaillance" dense>
      <!-- Main column -->
      <v-col cols="12" lg="8">
        <v-card class="mb-4">
          <div class="sh-section-head">
            <span class="sh-section-title">Overview</span>
            <span class="sh-section-caption">Request summary</span>
          </div>
          <v-card-text class="pa-5">
            <div class="sh-meta-grid">
              <div class="sh-meta-item">
                <div class="sh-meta-label">Reference</div>
                <div class="sh-meta-value sh-numeric">{{ formatDINumber(defaillance.id) }}</div>
              </div>
              <div class="sh-meta-item">
                <div class="sh-meta-label">Status</div>
                <div class="sh-meta-value">
                  <span class="sh-badge" :class="`sh-badge--${failureStatusTone(defaillance.statut)}`">
                    <span class="sh-dot" style="background: currentColor" />
                    {{ FAILURE_STATUS[defaillance.statut] || defaillance.statut || 'Not specified' }}
                  </span>
                </div>
              </div>
              <div class="sh-meta-item">
                <div class="sh-meta-label">Assumed Equipment Status</div>
                <div class="sh-meta-value">
                  <span
                    v-if="defaillance.statut_suppose"
                    class="sh-badge"
                    :class="`sh-badge--${equipmentStatusTone(defaillance.statut_suppose)}`"
                  >
                    <span class="sh-dot" style="background: currentColor" />
                    {{ EQUIPMENT_STATUS[defaillance.statut_suppose] || defaillance.statut_suppose }}
                  </span>
                  <span v-else class="sh-muted">Not specified</span>
                </div>
              </div>
              <div class="sh-meta-item">
                <div class="sh-meta-label">Created By</div>
                <div class="sh-meta-value">
                  {{ formatUserDisplay(defaillance.utilisateur) || 'Not specified' }}
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>

        <v-card class="mb-4">
          <div class="sh-section-head">
            <span class="sh-section-title">Description</span>
          </div>
          <v-card-text class="pa-5">
            <div class="sh-meta-label">Comment</div>
            <div class="sh-prose">{{ defaillance.commentaire || 'No comment provided' }}</div>
          </v-card-text>
        </v-card>

        <v-card class="mb-4">
          <div class="sh-section-head">
            <span class="sh-section-title">Timeline</span>
          </div>
          <v-card-text class="pa-5">
            <div class="sh-timeline">
              <div class="sh-timeline-item">
                <span class="sh-timeline-dot sh-timeline-dot--info" />
                <div>
                  <div class="sh-meta-label">Request created</div>
                  <div class="sh-meta-value sh-numeric">{{ formatDate(defaillance.date_creation) }}</div>
                </div>
              </div>
              <div class="sh-timeline-item">
                <span class="sh-timeline-dot" :class="`sh-timeline-dot--${failureStatusTone(defaillance.statut)}`" />
                <div>
                  <div class="sh-meta-label">Last status change</div>
                  <div class="sh-meta-value sh-numeric">{{ formatDate(defaillance.date_changementStatut) }}</div>
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>

        <v-card>
          <div class="sh-section-head">
            <span class="sh-section-title">Equipment</span>
            <v-btn
              v-if="defaillance.equipement?.id"
              size="small"
              variant="text"
              color="primary"
              prepend-icon="mdi-open-in-new"
              @click="openEquipment"
            >
              Open details
            </v-btn>
          </div>
          <v-card-text class="pa-5">
            <div class="sh-meta-grid">
              <div v-for="(value, key) in formattedEquipmentLabel" :key="key" class="sh-meta-item">
                <div class="sh-meta-label">{{ key }}</div>
                <div v-if="key !== 'Status'" class="sh-meta-value">{{ value }}</div>
                <div v-else class="sh-meta-value">
                  <span
                    v-if="defaillance.equipement?.dernier_statut?.statut"
                    class="sh-badge"
                    :class="`sh-badge--${equipmentStatusTone(value)}`"
                  >
                    <span class="sh-dot" style="background: currentColor" />
                    {{ getStatusLabel(value) }}
                  </span>
                  <span v-else class="sh-muted">{{ value }}</span>
                </div>
              </div>
            </div>
          </v-card-text>
        </v-card>
      </v-col>

      <!-- Side column -->
      <v-col cols="12" lg="4">
        <v-card class="mb-4">
          <div class="sh-section-head">
            <span class="sh-section-title">Workflow Actions</span>
          </div>
          <v-card-text class="pa-4">
            <div class="d-flex flex-column ga-2">
              <v-btn
                v-if="store.getters.hasPermission('di:accept')"
                color="success"
                variant="flat"
                prepend-icon="mdi-check"
                :disabled="!canAccept"
                @click="openAcceptModal"
              >
                Accept Request
              </v-btn>
              <v-btn
                v-if="store.getters.hasPermission('di:refuse')"
                color="error"
                variant="outlined"
                prepend-icon="mdi-close"
                :disabled="!canClose"
                @click="openRejectModal"
              >
                Reject Request
              </v-btn>
              <v-btn
                v-if="store.getters.hasPermission('di:transform')"
                color="primary"
                variant="flat"
                prepend-icon="mdi-wrench"
                :disabled="!canCreateIntervention"
                @click="openCreateInterventionModal"
              >
                Convert to Work Order
              </v-btn>
              <v-divider v-if="!defaillance?.archive && store.getters.hasPermission('di:archive')" class="my-1" />
              <v-btn
                v-if="!defaillance?.archive && store.getters.hasPermission('di:archive')"
                variant="outlined"
                color="warning"
                prepend-icon="mdi-archive-arrow-down"
                @click="showArchiveDialog = true"
              >
                Archive Request
              </v-btn>
              <p v-if="!canAccept && !canClose && !canCreateIntervention" class="sh-muted text-caption ma-0">
                No status actions are available for the current state of this request.
              </p>
            </div>
          </v-card-text>
        </v-card>

        <v-card>
          <div class="sh-section-head">
            <span class="sh-section-title">Documents</span>
            <v-btn
              v-if="canEditFailure"
              size="small"
              variant="text"
              color="primary"
              prepend-icon="mdi-plus"
              @click="handleAddDocument"
            >
              Add
            </v-btn>
          </div>
          <v-card-text class="pa-4">
            <DocumentList
              v-if="(defaillance.documentsDI || []).length > 0"
              :documents="defaillance.documentsDI || []"
              :show-type="true"
              :show-delete="canEditFailure"
              @delete-success="handleDeleteSuccess"
              @delete-error="handleDeleteError"
              @download-error="handleDownloadError"
              @download-success="handleDownloadSuccess"
            />
            <div v-else class="sh-empty sh-empty--compact">
              <div class="sh-empty-icon">
                <v-icon icon="mdi-file-document-outline" size="20" />
              </div>
              <span class="text-body-2">No documents associated</span>
            </div>
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>

    <ConfirmationModal
      v-model="showAcceptModal"
      type="success"
      title="Accept Request"
      message="Are you sure you want to accept this intervention request? This will change the status of the request."
      confirm-text="Accept"
      cancel-text="Cancel"
      confirm-icon="mdi-check"
      :loading="acceptLoading"
      @confirm="handleChangeStatusFailure('ACCEPTEE')"
      @cancel="showAcceptModal = false"
    />

    <ConfirmationModal
      v-model="showRejectModal"
      type="error"
      title="Reject Request"
      message="Are you sure you want to reject this intervention request? This will change the status of the request."
      confirm-text="Reject"
      cancel-text="Cancel"
      confirm-icon="mdi-close"
      :loading="rejectLoading"
      @confirm="handleChangeStatusFailure('REFUSEE')"
      @cancel="showRejectModal = false"
    />

    <v-dialog v-model="showCreateInterventionModal" max-width="560">
      <v-card>
        <div class="sh-dialog-head">
          <div class="sh-eyebrow">Maintenance</div>
          <div class="sh-section-title">Convert Request to Work Order</div>
          <p class="sh-dialog-subtitle">Confirm the diagnostic and the resulting equipment status.</p>
        </div>
        <v-divider />
        <v-card-text class="pa-5">
          <p class="sh-muted text-body-2 mb-4">
            Converting this intervention request creates a work order and updates the request status.
          </p>
          <FormTextarea
            v-model="transformFormData.diagnostic"
            field-name="diagnostic"
            label="Diagnostic"
            placeholder="Enter a diagnostic"
            rows="3"
            class="mb-4"
          />
          <FormSelect
            v-model="transformFormData.statut_equipement"
            field-name="statut_equipement"
            label="New Equipment Status"
            :items="statutOptions"
            item-title="title"
            item-value="value"
            placeholder="Confirm or change the equipment status"
          />
        </v-card-text>
        <v-divider />
        <v-card-actions class="pa-4 justify-end ga-2">
          <v-btn variant="text" @click="showCreateInterventionModal = false">Cancel</v-btn>
          <v-btn
            color="primary"
            prepend-icon="mdi-check"
            :loading="createInterventionLoading"
            :disabled="!canSubmitCreateIntervention"
            @click="handleCreateIntervention()"
          >
            Convert
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>

    <ConfirmationModal
      v-model="showArchiveDialog"
      type="warning"
      title="Archive Request"
      message="Are you sure you want to archive this intervention request? It will no longer be visible in the main list."
      confirm-text="Archive"
      confirm-icon="mdi-archive-arrow-down"
      :loading="archiving"
      @confirm="archiveFailure"
      @cancel="showArchiveDialog = false"
    />

    <ConfirmationModal
      v-model="showDeleteModal"
      type="error"
      title="Delete Request"
      message="Are you sure you want to delete this intervention request? This action cannot be undone."
      confirm-text="Delete"
      confirm-icon="mdi-delete"
      @confirm="handleDelete"
      @cancel="showDeleteModal = false"
    />
  </v-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { FormAlert, FormSelect, FormTextarea } from '@/components/common';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';
import DocumentList from '@/components/DocumentList.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL, FAILURE_STATUS, EQUIPMENT_STATUS } from '@/utils/constants';
import { useStore } from 'vuex';
import { getStatusLabel } from '@/utils/helpers';

const store = useStore();
const router = useRouter();
const route = useRoute();
const failureApi = useApi(API_BASE_URL);
const documentApi = useApi(API_BASE_URL);
const equipmentApi = useApi(API_BASE_URL);
const patchApi = useApi(API_BASE_URL);

const currentUser = computed(() => store.getters.currentUser);

const defaillance = ref(null);
const loading = ref(false);
const errorMessage = ref('');
const successMessage = ref('');
const showAcceptModal = ref(false);
const acceptLoading = ref(false);
const showRejectModal = ref(false);
const rejectLoading = ref(false);
const showCreateInterventionModal = ref(false);
const createInterventionLoading = ref(false);
const showArchiveDialog = ref(false);
const showDeleteModal = ref(false);
const archiving = ref(false);

const transformFormData = ref({
  diagnostic: '',
  statut_equipement: null
});

const formatDINumber = (id) => (id != null ? `DI-${String(id).padStart(4, '0')}` : 'DI-????');

const failureStatusTone = (code) => (
  { EN_ATTENTE: 'warning', ACCEPTEE: 'success', REFUSEE: 'danger', TRANSFORMEE: 'info' }[code] || 'neutral'
);

const equipmentStatusTone = (code) => (
  { EN_FONCTIONNEMENT: 'success', A_LARRET: 'danger', DEGRADE: 'warning', HORS_SERVICE: 'neutral' }[code] || 'neutral'
);

const formatUserDisplay = (user) => {
  if (!user) return '';
  return `${user.prenom || ''} ${user.nomFamille || ''}`.trim() || user.nomUtilisateur || '';
};

const statutOptions = Object.entries(EQUIPMENT_STATUS).map(([key, value]) => ({
  title: value,
  value: key
}));

const canSubmitCreateIntervention = computed(() => {
  const diagnostic = (transformFormData.value.diagnostic || '').trim();
  const statut = transformFormData.value.statut_equipement;
  return diagnostic.length >= 2 && diagnostic.length <= 2000 && !!statut;
});

const formatDate = (dateString) => {
  if (!dateString) return 'Not specified';
  return new Date(dateString).toLocaleString('en-US', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

const canClose = computed(() => FAILURE_STATUS[defaillance.value?.statut] === FAILURE_STATUS.EN_ATTENTE || FAILURE_STATUS[defaillance.value?.statut] === FAILURE_STATUS.ACCEPTEE);
const canCreateIntervention = computed(() => FAILURE_STATUS[defaillance.value?.statut] === FAILURE_STATUS.EN_ATTENTE || FAILURE_STATUS[defaillance.value?.statut] === FAILURE_STATUS.ACCEPTEE);
const canAccept = computed(() => FAILURE_STATUS[defaillance.value?.statut] === FAILURE_STATUS.EN_ATTENTE);

const canEditFailure = computed(() => {
  if (!currentUser.value || !defaillance.value) return false;
  const canEdit = store.getters.hasPermission('di:editCreated');
  const isCreator = defaillance.value.utilisateur?.id === currentUser.value.id;
  const canEditAllDis = store.getters.hasPermission('di:editAll');
  return (canEdit && isCreator) || canEditAllDis;
});

const formattedEquipmentLabel = computed(() => {
  if (!defaillance.value?.equipement) return {};
  const eq = defaillance.value.equipement;
  return {
    'GMAO Code': eq.reference || 'Not specified',
    'Description': eq.designation || 'Not specified',
    'Location': eq.lieu || 'Not specified',
    'Status': eq.dernier_statut?.statut || 'Not specified'
  };
});

const fetchData = async () => {
  loading.value = true;
  errorMessage.value = '';

  try {
    const response = await failureApi.get(`demandes-intervention/${route.params.id}/`);
    const defaillanceData = response;

    if (defaillanceData.equipement && typeof defaillanceData.equipement === 'object') {
      defaillanceData.equipement.dernier_statut = defaillanceData.equipement.dernier_statut || {};
    } else if (typeof defaillanceData.equipement === 'string') {
      const equipementResponse = await equipmentApi.get(`equipement/${defaillanceData.equipement}/affichage/`);
      defaillanceData.equipement = equipementResponse;
      defaillanceData.equipement.dernier_statut = defaillanceData.equipement.dernier_statut || {};
    } else {
      defaillanceData.equipement = { dernier_statut: {} };
    }

    defaillance.value = defaillanceData;
  } catch (error) {
    console.error('Error retrieving data:', error);
    errorMessage.value = 'Error loading data';
  } finally {
    loading.value = false;
  }
};

const archiveFailure = async () => {
  archiving.value = true;
  try {
    await patchApi.patch(`demandes-intervention/${route.params.id}/set-archive/`, { archive: true });
    successMessage.value = 'Request archived successfully';
    showArchiveDialog.value = false;
    setTimeout(() => {
      router.push({ name: 'FailureList' });
    }, 1000);
  } catch (error) {
    console.error("Error archiving request:", error);
    errorMessage.value = "Error archiving request";
    showArchiveDialog.value = false;
  } finally {
    archiving.value = false;
  }
};

const handleDelete = async () => {
  showDeleteModal.value = false;
  try {
    await patchApi.delete(`demandes-intervention/${route.params.id}/`);
    successMessage.value = 'Failure deleted successfully';
    setTimeout(() => router.push({ name: 'FailureList' }), 1500);
  } catch (error) {
    errorMessage.value = 'Error deleting';
  }
};

const handleChangeStatusFailure = async (newStatus) => {
  rejectLoading.value = true;
  acceptLoading.value = true;
  try {
    await patchApi.patch(`demandes-intervention/${route.params.id}/updateStatus/`, {
      statut: newStatus
    });
    successMessage.value = 'Intervention request ' + FAILURE_STATUS[newStatus].toLowerCase() + ' successfully';
    showRejectModal.value = false;
    showAcceptModal.value = false;
    await fetchData();
  } catch (error) {
    switch (newStatus) {
      case 'ACCEPTEE':
        errorMessage.value = 'Error accepting the request';
        break;
      case 'REFUSEE':
        errorMessage.value = 'Error rejecting the request';
        break;
      default:
        errorMessage.value = 'Error changing the request status';
    }
  } finally {
    rejectLoading.value = false;
    acceptLoading.value = false;
  }
};

const handleCreateIntervention = async () => {
  createInterventionLoading.value = true;
  try {
    const response = await patchApi.post(`demandes-intervention/${route.params.id}/transform_to_bon_travail/`,
      {
        responsable: store.getters.currentUser.id,
        statut_equipement: transformFormData.value.statut_equipement,
        diagnostic: transformFormData.value.diagnostic
      }
    );
    successMessage.value = 'Intervention request converted successfully';
    showCreateInterventionModal.value = false;

    setTimeout(() => {
      router.push({ name: 'InterventionDetail', params: { id: response.id } });
    }, 1500);
  } catch (error) {
    errorMessage.value = 'Error converting the request';
  } finally {
    createInterventionLoading.value = false;
  }
};

const openAcceptModal = () => {
  showAcceptModal.value = true;
};
const openRejectModal = () => {
  showRejectModal.value = true;
};
const openCreateInterventionModal = () => {
  transformFormData.value = {
    diagnostic: '',
    statut_equipement: defaillance.value?.statut_suppose || defaillance.value?.equipement?.dernier_statut?.statut || null
  };
  showCreateInterventionModal.value = true;
};

const openEquipment = () => {
  if (defaillance.value?.equipement?.id) {
    if (route.query?.from) {
      router.push({
        name: 'EquipmentDetail',
        params: { id: defaillance.value.equipement.id },
        query: { from: "failure-" + route.query.from, failureID: defaillance.value.id }
      });
      return;
    }

    router.push({
      name: 'EquipmentDetail',
      params: { id: defaillance.value.equipement.id },
      query: { from: 'failure', failureID: defaillance.value.id }
    });
  }
};

const handleAddDocument = () => {
  if (route.query?.from) {
    router.push({
      name: 'AddDocumentFailure',
      params: { id: route.params.id },
      query: { from: route.query.from }
    });
    return;
  }
  router.push({
    name: 'AddDocumentFailure',
    params: { id: route.params.id }
  });
};

const handleDownloadError = (message) => {
  errorMessage.value = message || 'Error downloading';
};

const handleDownloadSuccess = () => {
  successMessage.value = 'Document downloaded';
};

const handleDeleteSuccess = async () => {
  successMessage.value = 'Document deleted';
  await fetchData();
};

const handleDeleteError = (message) => {
  errorMessage.value = message || 'Error deleting document';
};

const editCurrentFailure = () => {
  router.push({
    name: 'EditFailure',
    params: { id: route.params.id },
  });
};

const goBack = () => {
  if (route.query?.from) {
    router.go(-1);
    return;
  }
  router.push({ name: 'FailureList' });
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.sh-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 15px 20px;
  border-bottom: 1px solid var(--sh-border);
  background: var(--sh-surface-subtle);
}

.sh-section-caption,
.sh-muted {
  font-size: 0.78rem;
  color: var(--sh-text-muted);
}

.sh-meta-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 20px 24px;
}

.sh-meta-label {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--sh-text-muted);
  margin-bottom: 6px;
}

.sh-meta-value {
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--sh-text);
  line-height: 1.5;
}

.sh-prose {
  font-size: 0.9rem;
  line-height: 1.65;
  color: var(--sh-text);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  margin-top: 6px;
}

.sh-timeline {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.sh-timeline-item {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding-bottom: 20px;
}

.sh-timeline-item:last-child {
  padding-bottom: 0;
}

.sh-timeline-item:not(:last-child)::before {
  content: '';
  position: absolute;
  left: 5px;
  top: 14px;
  bottom: 0;
  width: 1px;
  background: var(--sh-border);
}

.sh-timeline-dot {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  flex: none;
  margin-top: 5px;
  background: var(--sh-text-subtle);
  box-shadow: 0 0 0 3px var(--sh-surface);
}

.sh-timeline-dot--success { background: var(--sh-success); }
.sh-timeline-dot--warning { background: var(--sh-warning); }
.sh-timeline-dot--danger  { background: var(--sh-danger); }
.sh-timeline-dot--info    { background: var(--sh-cyan); }

.sh-dialog-head {
  padding: 20px 24px 16px;
}

.sh-dialog-subtitle {
  font-size: 0.85rem;
  color: var(--sh-text-muted);
  margin: 6px 0 0;
}

.sh-empty--compact {
  padding: 24px 12px;
  gap: 4px;
}
</style>
