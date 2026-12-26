<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Maintenance</div>
        <div class="d-flex align-center flex-wrap ga-3">
          <h1 class="sh-title">Work Order {{ formatBTNumber(intervention?.id) }}</h1>
          <span
            v-if="intervention?.statut"
            class="sh-badge"
            :class="`sh-badge--${interventionStatusTone(intervention.statut)}`"
          >
            <span class="sh-dot" style="background: currentColor" />
            {{ INTERVENTION_STATUS[intervention.statut] || intervention.statut }}
          </span>
          <span v-if="intervention?.archive" class="sh-badge sh-badge--neutral">Archived</span>
        </div>
        <p class="sh-subtitle">
          {{ intervention?.nom || 'Work order details and execution timeline' }}
          <span v-if="equipement"> · {{ equipement.designation }}</span>
        </p>
      </div>
      <div class="d-flex flex-wrap align-center ga-2">
        <v-btn variant="outlined" prepend-icon="mdi-arrow-left" @click="goBack">Back</v-btn>
        <v-btn
          v-if="canUserEditBT"
          variant="outlined"
          prepend-icon="mdi-pencil-outline"
          @click="goToEditIntervention"
        >
          Edit
        </v-btn>
        <v-btn
          v-if="!intervention?.archive && store.getters.hasPermission('bt:archive')"
          variant="outlined"
          color="warning"
          prepend-icon="mdi-archive-arrow-down"
          @click="showArchiveDialog = true"
        >
          Archive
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

    <div v-if="loading" class="sh-skeleton" style="height: 360px" aria-label="Loading work order details" />

    <template v-else-if="intervention">
      <!-- Workflow action bar -->
      <v-card class="mb-4">
        <div class="sh-section-head">
          <span class="sh-section-title">Workflow Actions</span>
          <span class="sh-section-caption"> advance or review this work order </span>
        </div>
        <v-card-text class="pa-4">
          <div class="d-flex flex-wrap ga-2">
            <v-btn
              v-if="canStartIntervention"
              color="info"
              variant="flat"
              prepend-icon="mdi-play"
              :disabled="!canStart"
              @click="openStartModal"
            >
              Start Intervention
            </v-btn>
            <v-btn
              v-if="canFinishIntervention"
              color="info"
              variant="flat"
              prepend-icon="mdi-check"
              :disabled="!canFinish"
              @click="openFinishModal"
            >
              Finish Intervention
            </v-btn>
            <v-btn
              v-if="store.getters.hasPermission('bt:acceptClosure')"
              color="success"
              variant="flat"
              prepend-icon="mdi-check-circle-outline"
              :disabled="!canClose"
              @click="openCloseModal"
            >
              Close Work Order
            </v-btn>
            <v-btn
              v-if="store.getters.hasPermission('bt:refuseClosure')"
              color="error"
              variant="outlined"
              prepend-icon="mdi-close-circle-outline"
              :disabled="!canRefuseClose"
              @click="openRefuseCloseModal"
            >
              Refuse Work Order Closure
            </v-btn>
            <span v-if="!canStart && !canFinish && !canClose && !canRefuseClose" class="sh-muted text-body-2">
              No status actions available for the current state of this work order.
            </span>
          </div>
        </v-card-text>
      </v-card>

      <v-row dense>
        <!-- Main column -->
        <v-col cols="12" lg="8">
          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Overview</span>
            </div>
            <v-card-text class="pa-5">
              <div class="sh-meta-grid">
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Reference</div>
                  <div class="sh-meta-value sh-numeric">{{ formatBTNumber(intervention.id) }}</div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Type</div>
                  <div class="sh-meta-value">
                    <span class="sh-badge sh-badge--neutral">
                      {{ INTERVENTION_TYPE[intervention.type] || intervention.type || 'Not specified' }}
                    </span>
                  </div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Status</div>
                  <div class="sh-meta-value">
                    <span class="sh-badge" :class="`sh-badge--${interventionStatusTone(intervention.statut)}`">
                      <span class="sh-dot" style="background: currentColor" />
                      {{ INTERVENTION_STATUS[intervention.statut] || intervention.statut || 'Not specified' }}
                    </span>
                  </div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Estimated Duration</div>
                  <div class="sh-meta-value sh-numeric">{{ formatDuration(intervention.duree_previsionnelle) }}</div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Assignment Date</div>
                  <div class="sh-meta-value sh-numeric">{{ formatDateTime(intervention.date_assignation) }}</div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Scheduled Start Date</div>
                  <div class="sh-meta-value sh-numeric">{{ formatDateTime(intervention.date_prevue) }}</div>
                </div>
              </div>
            </v-card-text>
          </v-card>

          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Diagnosis &amp; Notes</span>
            </div>
            <v-card-text class="pa-5">
              <div class="sh-meta-label">Diagnosis</div>
              <div class="sh-prose">{{ intervention.diagnostic || 'Not specified' }}</div>
              <v-divider class="my-4" />
              <div class="sh-meta-label">Comment</div>
              <div class="sh-prose">{{ intervention.commentaire || 'No comment' }}</div>
              <template v-if="intervention.commentaire_refus_cloture">
                <v-divider class="my-4" />
                <div class="sh-meta-label">Closure Rejection Comment</div>
                <div class="sh-prose">{{ intervention.commentaire_refus_cloture }}</div>
              </template>
            </v-card-text>
          </v-card>

          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Timeline</span>
            </div>
            <v-card-text class="pa-5">
              <div class="sh-timeline">
                <div v-for="step in timelineSteps" :key="step.label" class="sh-timeline-item">
                  <span class="sh-timeline-dot" :class="`sh-timeline-dot--${step.tone}`" />
                  <div>
                    <div class="sh-meta-label">{{ step.label }}</div>
                    <div class="sh-meta-value sh-numeric">{{ step.value }}</div>
                  </div>
                </div>
              </div>
            </v-card-text>
          </v-card>

          <v-card>
            <div class="sh-section-head">
              <span class="sh-section-title">Assignment</span>
            </div>
            <v-card-text class="pa-5">
              <div class="sh-meta-grid">
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Supervisor</div>
                  <div class="sh-meta-value">
                    {{ (intervention.responsable && formatUserDisplay(intervention.responsable)) || 'Not specified' }}
                  </div>
                </div>
                <div class="sh-meta-item">
                  <div class="sh-meta-label">Assigned Technicians</div>
                  <div v-if="Array.isArray(intervention.utilisateur_assigne) && intervention.utilisateur_assigne.length" class="d-flex flex-wrap ga-2 mt-1">
                    <span v-for="u in intervention.utilisateur_assigne" :key="u.id" class="sh-tech-chip">
                      {{ formatUserDisplay(u) || 'Not specified' }}
                    </span>
                  </div>
                  <div v-else class="sh-meta-value sh-muted">Not specified</div>
                </div>
              </div>
            </v-card-text>
          </v-card>
        </v-col>

        <!-- Side column -->
        <v-col cols="12" lg="4">
          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Equipment</span>
              <v-btn
                size="small"
                variant="text"
                color="primary"
                prepend-icon="mdi-open-in-new"
                :disabled="!equipementId"
                @click="openEquipement"
              >
                Open
              </v-btn>
            </div>
            <v-card-text class="pa-4">
              <div v-if="!equipement" class="sh-muted text-body-2">No equipment associated</div>
              <div v-else class="d-flex flex-column ga-3">
                <div v-for="(value, key) in formattedEquipement" :key="key">
                  <div class="sh-meta-label">{{ key }}</div>
                  <div v-if="key !== 'Status'" class="sh-meta-value">{{ value }}</div>
                  <div v-else class="sh-meta-value">
                    <span
                      v-if="equipement.dernier_statut?.statut"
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

          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Intervention Request</span>
              <v-btn
                size="small"
                variant="text"
                color="primary"
                prepend-icon="mdi-open-in-new"
                :disabled="!demandeId"
                @click="openFailure"
              >
                Open
              </v-btn>
            </div>
            <v-card-text class="pa-4">
              <div v-for="(value, key) in formattedDemande" :key="key" class="mb-3">
                <div class="sh-meta-label">{{ key }}</div>
                <div class="sh-meta-value text-pre">{{ value }}</div>
              </div>
              <div v-if="!Object.keys(formattedDemande).length" class="sh-muted text-body-2">
                No linked intervention request
              </div>
            </v-card-text>
          </v-card>

          <v-card class="mb-4">
            <div class="sh-section-head">
              <span class="sh-section-title">Documents</span>
              <v-btn
                v-if="canUserEditBT"
                size="small"
                variant="text"
                color="primary"
                prepend-icon="mdi-plus"
                @click="addDocument"
              >
                Add
              </v-btn>
            </div>
            <v-card-text class="pa-4">
              <div class="sh-meta-label mb-2">Work Order Documents</div>
              <DocumentList
                v-if="(intervention.documentsBT || intervention.liste_documents_intervention || []).length > 0"
                :documents="intervention.documentsBT || intervention.liste_documents_intervention || []"
                :show-type="true"
                :show-delete="canUserEditBT"
                @delete-success="handleDeleteSuccess"
                @delete-error="handleDeleteError"
                @download-error="handleDownloadError"
                @download-success="handleDownloadSuccess"
              />
              <div v-else class="sh-empty sh-empty--compact">
                <span class="text-body-2">No documents associated with the work order</span>
              </div>

              <v-divider class="my-4" />
              <div class="sh-meta-label mb-2">Intervention Request Documents</div>
              <DocumentList
                v-if="(intervention.documentsDI || []).length > 0"
                :documents="intervention.documentsDI || []"
                :show-type="true"
                :show-delete="canUserEditBT"
                @delete-success="handleDeleteSuccess"
                @delete-error="handleDeleteError"
                @download-error="handleDownloadError"
                @download-success="handleDownloadSuccess"
              />
              <div v-else class="sh-empty sh-empty--compact">
                <span class="text-body-2">No documents associated with the intervention request</span>
              </div>
            </v-card-text>
          </v-card>

          <v-card>
            <div class="sh-section-head">
              <span class="sh-section-title">Consumables</span>
            </div>
            <v-card-text class="pa-4">
              <v-data-table
                v-if="Array.isArray(intervention.consommables) && intervention.consommables.length"
                :headers="consommableHeaders"
                :items="intervention.consommables"
                hide-default-footer
                :items-per-page="-1"
                class="sh-data-table"
              >
                <template #item.image="{ item }">
                  <div class="d-flex justify-center">
                    <v-img
                      v-if="item.image"
                      :src="`${BASE_URL}/media/${String(item.image).replace(/^\/+/, '')}`"
                      max-width="48"
                      max-height="48"
                      cover
                    />
                    <span v-else class="sh-muted">—</span>
                  </div>
                </template>
                <template #item.designation="{ item }">
                  {{ item.designation || 'Not specified' }}
                </template>
                <template #item.quantite="{ item }">
                  <span class="sh-numeric">{{ Number.isFinite(item.quantite) ? item.quantite : item.quantite ?? 0 }}</span>
                </template>
              </v-data-table>
              <div v-else class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon">
                  <v-icon icon="mdi-package-variant-outline" size="20" />
                </div>
                <span class="text-body-2">No consumables associated</span>
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </template>

    <ConfirmationModal
      v-model="showArchiveDialog"
      type="warning"
      title="Archive Work Order"
      message="Are you sure you want to archive this work order? It will no longer be visible in the main list."
      confirm-text="Archive"
      confirm-icon="mdi-archive-arrow-down"
      :loading="archiving"
      @confirm="archiveIntervention"
      @cancel="showArchiveDialog = false"
    />

    <ConfirmationModal
      v-model="showStart"
      type="info"
      title="Start Intervention"
      message="Are you sure you want to start this intervention?"
      confirm-text="Start"
      confirm-icon="mdi-play"
      :loading="actionLoading"
      @confirm="startIntervention"
      @cancel="showStart = false"
    />
    <ConfirmationModal
      v-model="showFinish"
      type="info"
      title="Finish Intervention"
      message="Are you sure you want to finish this intervention?"
      confirm-text="Finish"
      confirm-icon="mdi-check"
      :loading="actionLoading"
      @confirm="finishIntervention"
      @cancel="showFinish = false"
    />
    <ConfirmationModal
      v-model="showClose"
      type="success"
      title="Close Work Order"
      message="Are you sure you want to close this work order?"
      confirm-text="Close"
      confirm-icon="mdi-check-circle-outline"
      :loading="actionLoading"
      @confirm="closeBonTravail"
      @cancel="showClose = false"
    />

    <v-dialog v-model="showRefuseClose" max-width="560">
      <v-card>
        <div class="sh-dialog-head">
          <div class="sh-eyebrow">Maintenance</div>
          <div class="sh-section-title">Reject Closure</div>
          <p class="sh-dialog-subtitle">Explain why the work order closure is being refused.</p>
        </div>
        <v-divider />
        <BaseForm
          v-model="refuseCloseFormData"
          title=""
          :validation-schema="refuseCloseValidationSchema"
          :loading="actionLoading"
          :error-message="errorMessage"
          :success-message="successMessage"
          submit-button-text="Reject"
          submit-button-color="error"
          cancel-button-text="Cancel"
          :custom-cancel-action="() => (showRefuseClose = false)"
          :handleSubmit="refuseCloseBonTravail"
          @clear-error="errorMessage = ''"
          @clear-success="successMessage = ''"
          elevation="0"
          container-class="pa-0"
          content-class="pa-5"
        >
          <template #default>
            <FormTextarea
              v-model="refuseCloseFormData.commentaire_refus_cloture"
              field-name="commentaire_refus_cloture"
              label="Rejection Comment"
              rows="4"
            />
          </template>
        </BaseForm>
      </v-card>
    </v-dialog>
  </v-container>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useStore } from 'vuex';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';
import DocumentList from '@/components/DocumentList.vue';
import { BaseForm, FormAlert, FormTextarea } from '@/components/common';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL, BASE_URL, INTERVENTION_STATUS, INTERVENTION_TYPE } from '@/utils/constants';
import { formatDateTime, formatDuration, getStatusLabel } from '@/utils/helpers';

const router = useRouter();
const route = useRoute();
const store = useStore();

const api = useApi(API_BASE_URL);

const currentUser = computed(() => store.getters.currentUser);

const intervention = ref(null);

const formatBTNumber = (id) => (id != null ? `BT-${String(id).padStart(4, '0')}` : 'BT-????');

const interventionStatusTone = (code) => (
  {
    EN_ATTENTE: 'warning',
    EN_COURS: 'info',
    TERMINE: 'success',
    EN_RETARD: 'danger',
    CLOTURE: 'neutral',
  }[code] || 'neutral'
);

const equipmentStatusTone = (code) => (
  { EN_FONCTIONNEMENT: 'success', A_LARRET: 'danger', DEGRADE: 'warning', HORS_SERVICE: 'neutral' }[code] || 'neutral'
);

const timelineSteps = computed(() => {
  const bt = intervention.value;
  if (!bt) return [];
  return [
    { label: 'Assigned', value: formatDateTime(bt.date_assignation), tone: 'info' },
    { label: 'Scheduled start', value: formatDateTime(bt.date_prevue), tone: 'neutral' },
    { label: 'Started', value: formatDateTime(bt.date_debut), tone: 'info' },
    { label: 'Finished', value: formatDateTime(bt.date_fin), tone: 'warning' },
    { label: 'Closed', value: formatDateTime(bt.date_cloture), tone: 'success' },
  ];
});

const goBack = () => {
  if (route.query?.from) {
    router.go(-1);
    return;
  }
  router.push({ name: 'InterventionList' });
};
const loading = ref(false);
const actionLoading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const MESSAGE_TIMEOUT_MS = 3000;

const actionMode = ref("download");
const showDemandeDetails = ref(false);
const showDocumentsDetails = ref(false);
const showConsommablesDetails = ref(false);
const showAffectation = ref(false);
const showEquipementDetails = ref(false);

const showArchiveDialog = ref(false);
const archiving = ref(false);

const showStart = ref(false);
const showFinish = ref(false);
const showClose = ref(false);
const showRefuseClose = ref(false);
const refuseCloseFormData = ref({
  commentaire_refus_cloture: "",
});

const refuseCloseValidationSchema = {
  commentaire_refus_cloture: ["required", { name: "maxLength", params: [500] }],
};

const documentHeaders = [
  { title: "Document Name", value: "titre" },
  { title: "Type", value: "type_nom" },
  { title: "Actions", value: "actions", sortable: false },
];

const consommableHeaders = [
  { title: "Image", value: "image", sortable: false, align: "center" },
  { title: "Description", value: "designation" },
  { title: "Quantity", value: "quantite", align: "center" },
];

const demandeId = computed(() => intervention.value?.demande_intervention?.id);

const equipement = computed(
  () => intervention.value?.demande_intervention?.equipement || null
);
const equipementId = computed(() => equipement.value?.id);

const formattedDemande = computed(() => {
  const demande = intervention.value?.demande_intervention;
  if (!demande) return {};
  return {
    'Request name': demande.nom || 'Not specified',
    'Comment': demande.commentaire || 'No comment',
    'Requester': formatUserDisplay(demande.utilisateur) || 'Not specified',
    'Creation date': formatDateTime(demande.date_creation) || 'Not specified',
  };
});

const formattedEquipement = computed(() => {
  const e = equipement.value;
  if (!e) return {};
  return {
    "GMAO Code": e.reference || "Not specified",
    Designation: e.designation || "Not specified",
    Location: e.lieu || "Not specified",
    Status: e.dernier_statut?.statut || "Not specified",
  };
});

const canClose = computed(
  () =>
    !intervention.value?.date_cloture &&
    intervention.value?.statut !== "CLOTURE" &&
    store.getters.hasPermission("bt:acceptClosure")
);
const canStart = computed(
  () =>
    ["EN_ATTENTE", "EN_RETARD"].includes(intervention.value?.statut) &&
    store.getters.hasPermission("bt:start")
);
const canFinish = computed(
  () => intervention.value?.statut === "EN_COURS" && store.getters.hasPermission("bt:end")
);
const canRefuseClose = computed(
  () =>
    intervention.value?.statut === "TERMINE" &&
    store.getters.hasPermission("bt:refuseClosure")
);

// Méthodes pour cacher les boutons si l'utilisateur n'a pas les droits
const canStartIntervention = computed(() => {
  const isAssigned = isUserAssignedToIntervention.value;
  const isCreator = intervention.value?.utilisateur_createur?.id === currentUser.value?.id;
  const isResponsable = intervention.value?.responsable?.id === currentUser.value?.id;
  return isAssigned || isCreator || isResponsable;
});

const canFinishIntervention = computed(() => {
  const isAssigned = isUserAssignedToIntervention.value;
  const isCreator = intervention.value?.utilisateur_createur?.id === currentUser.value.id;
  const isResponsable = intervention.value?.responsable?.id === currentUser.value?.id;
  return isAssigned || isCreator || isResponsable;
});

const canUserEditBT = computed(() => {
  const isAssigned = isUserAssignedToIntervention.value;
  const isCreator = intervention.value?.utilisateur_createur?.id === currentUser.value.id;
  const canEditAssignedBT = store.getters.hasPermission("bt:editAssigned");
  const canEditAllBT = store.getters.hasPermission("bt:editAll");
  return (isAssigned && canEditAssignedBT) || canEditAllBT || isCreator;
});

const isUserAssignedToIntervention = computed(() => {
  if (!intervention.value || !currentUser.value) return false;
  return intervention.value.utilisateur_assigne
    .map((u) => u.id)
    .includes(currentUser.value.id);
});

const openStartModal = () => {
  showStart.value = true;
};

const openFinishModal = () => {
  showFinish.value = true;
};

const openCloseModal = () => {
  showClose.value = true;
};

const openRefuseCloseModal = () => {
  refuseCloseFormData.value = { commentaire_refus_cloture: "" };
  showRefuseClose.value = true;
};

const goToEditIntervention = () => {
  const id = intervention.value?.id ?? route.params.id;
  if (!id) return;

  if (route.query.from) {
    router.push({ name: "EditIntervention", params: { id }, query: { from: route.query.from, interventionId: route.params.id } });
    return;
  }

  router.push({ name: "EditIntervention", params: { id } });
};

const archiveIntervention = async () => {
  archiving.value = true;
  try {
    await api.patch(`bons-travail/${route.params.id}/set-archive/`, { archive: true });
    successMessage.value = 'Work order archived successfully';
    showArchiveDialog.value = false;
    setTimeout(() => {
      router.push({ name: 'InterventionList' });
    }, 1000);
  } catch (error) {
    console.error('Error archiving work order:', error);
    errorMessage.value = 'Error archiving work order';
    showArchiveDialog.value = false;
  } finally {
    archiving.value = false;
  }
};

const fetchData = async () => {
  loading.value = true;
  errorMessage.value = "";
  try {
    intervention.value = await api.get(`bons-travail/${route.params.id}`);
  } catch (error) {
    errorMessage.value = "Error loading data";
    setTimeout(() => (errorMessage.value = ""), MESSAGE_TIMEOUT_MS);
  } finally {
    loading.value = false;
  }
};

const toggleActionMode = () => {
  actionMode.value = actionMode.value === "download" ? "delete" : "download";
};

const toggleDemandeDetails = () => {
  showDemandeDetails.value = !showDemandeDetails.value;
};

const toggleDocumentsDetails = () => {
  showDocumentsDetails.value = !showDocumentsDetails.value;
};

const toggleConsommablesDetails = () => {
  showConsommablesDetails.value = !showConsommablesDetails.value;
};

const toggleEquipementDetails = () => {
  showEquipementDetails.value = !showEquipementDetails.value;
};

const formatUserDisplay = (user) => {
  if (!user) return "";
  const prenom = String(user.prenom || "").trim();
  const nomFamille = String(user.nomFamille || "").trim();
  if (prenom || nomFamille) return `${prenom} ${nomFamille}`.trim();
  const nomUtilisateur = String(user.nomUtilisateur || "").trim();
  return nomUtilisateur || "";
};

const openFailure = () => {
  if (demandeId.value) {
    router.push({
      name: "FailureDetail",
      params: { id: demandeId.value },
      query: { from: "intervention", interventionId: route.params.id },
    });
  }
};

const openEquipement = () => {
  if (!equipementId.value) return;

  if (route.query.from) {
    router.push({
      name: "EquipmentDetail",
      params: { id: equipementId.value },
      query: { from: "intervention-" + route.query.from, interventionId: route.params.id },
    });
    return;
  }

  router.push({
    name: "EquipmentDetail",
    params: { id: equipementId.value },
    query: { from: "intervention", interventionId: route.params.id },
  });
};

const addDocument = () => {
  if (!intervention.value?.id) return;
  if (route.query.from) {
    router.push({ name: "AddDocumentIntervention", params: { id: intervention.value.id }, query: { from: route.query.from, interventionId: route.params.id } });
    return;
  }

  router.push({ name: "AddDocumentIntervention", params: { id: intervention.value.id } });
};

const closeBonTravail = async () => {
  if (!intervention.value?.id) return;
  actionLoading.value = true;
  try {
    await api.patch(`bons-travail/${intervention.value.id}/updateStatus/`, {
      statut: "CLOTURE",
      user: currentUser.value?.id,
    });
    successMessage.value = "Work order closed";
    setTimeout(() => (successMessage.value = ""), MESSAGE_TIMEOUT_MS);
    showClose.value = false;
    await fetchData();
  } catch (error) {
    errorMessage.value = "Error closing work order";
    setTimeout(() => (errorMessage.value = ""), MESSAGE_TIMEOUT_MS);
  } finally {
    actionLoading.value = false;
  }
};

const refuseCloseBonTravail = async () => {
  if (!intervention.value?.id) return;
  actionLoading.value = true;
  try {
    await api.patch(`bons-travail/${intervention.value.id}/updateStatus/`, {
      statut: "EN_ATTENTE",
      commentaire_refus_cloture: refuseCloseFormData.value.commentaire_refus_cloture,
      user: currentUser.value?.id,
    });
    successMessage.value = "Closure rejected";
    setTimeout(() => (successMessage.value = ""), MESSAGE_TIMEOUT_MS);
    showRefuseClose.value = false;
    await fetchData();
  } catch (error) {
    errorMessage.value = "Error rejecting closure";
    setTimeout(() => (errorMessage.value = ""), MESSAGE_TIMEOUT_MS);
  } finally {
    actionLoading.value = false;
  }
};

const startIntervention = async () => {
  if (!intervention.value?.id) return;
  actionLoading.value = true;
  try {
    await api.patch(`bons-travail/${intervention.value.id}/updateStatus/`, {
      statut: "EN_COURS",
      user: currentUser.value?.id,
    });
    successMessage.value = "Intervention started";
    setTimeout(() => (successMessage.value = ""), MESSAGE_TIMEOUT_MS);
    showStart.value = false;
    await fetchData();
  } catch (error) {
    errorMessage.value = "Error starting intervention";
    setTimeout(() => (errorMessage.value = ""), MESSAGE_TIMEOUT_MS);
  } finally {
    actionLoading.value = false;
  }
};

const finishIntervention = async () => {
  if (!intervention.value?.id) return;
  actionLoading.value = true;
  try {
    await api.patch(`bons-travail/${intervention.value.id}/updateStatus/`, {
      statut: "TERMINE",
      user: currentUser.value?.id,
    });
    successMessage.value = "Intervention finished";
    setTimeout(() => (successMessage.value = ""), MESSAGE_TIMEOUT_MS);
    showFinish.value = false;
    await fetchData();
  } catch (error) {
    errorMessage.value = "Error finishing intervention";
    setTimeout(() => (errorMessage.value = ""), MESSAGE_TIMEOUT_MS);
  } finally {
    actionLoading.value = false;
  }
};

const handleDownloadError = (message) => {
  errorMessage.value = message || 'Error downloading file';
  setTimeout(() => (errorMessage.value = ''), MESSAGE_TIMEOUT_MS);
};

const handleDownloadSuccess = () => {
  successMessage.value = 'Document downloaded';
  setTimeout(() => (successMessage.value = ''), MESSAGE_TIMEOUT_MS);
};

const handleDeleteSuccess = async () => {
  successMessage.value = 'Document deleted';
  setTimeout(() => (successMessage.value = ''), MESSAGE_TIMEOUT_MS);
  await fetchData();
};

const handleDeleteError = (message) => {
  errorMessage.value = message || 'Error deleting document';
  setTimeout(() => (errorMessage.value = ''), MESSAGE_TIMEOUT_MS);
};

onMounted(fetchData);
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

.sh-tech-chip {
  font-size: 0.78rem;
  font-weight: 500;
  padding: 4px 10px;
  border-radius: 6px;
  background: var(--sh-surface-subtle);
  border: 1px solid var(--sh-border);
  color: var(--sh-text);
}

.sh-dialog-head {
  padding: 20px 24px 16px;
}

.sh-dialog-subtitle {
  font-size: 0.85rem;
  color: var(--sh-text-muted);
  margin: 6px 0 0;
}

.sh-empty--compact {
  padding: 20px 12px;
  gap: 4px;
}

.text-pre {
  white-space: pre-wrap !important;
  overflow-wrap: anywhere !important;
  word-break: break-word !important;
}
</style>
