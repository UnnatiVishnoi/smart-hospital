<template>
  <v-container fluid class="sh-page pa-0">
    <!-- Page header -->
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Equipment</div>
        <h1 class="sh-title">{{ equipement.designation || 'Equipment Details' }}</h1>
        <p class="sh-subtitle">
          <span v-if="equipement.reference" class="sh-ref sh-numeric">{{ equipement.reference }}</span>
          <span v-if="equipement.lieu?.nomLieu">{{ equipement.reference ? ' · ' : '' }}{{ equipement.lieu.nomLieu }}</span>
          <span v-if="equipement.dernier_statut?.statut"> · {{ getStatusLabel(equipement.dernier_statut.statut) }}</span>
        </p>
      </div>

      <div class="d-flex align-center flex-wrap gap-2">
        <v-btn
          v-if="showEditButton"
          variant="outlined"
          size="small"
          prepend-icon="mdi-pencil-outline"
          @click="editCurrentEquip"
        >
          {{ editButtonText }}
        </v-btn>
        <v-btn
          v-if="!equipement.archive && store.getters.hasPermission('eq:archive')"
          variant="outlined"
          color="warning"
          size="small"
          prepend-icon="mdi-archive-arrow-down-outline"
          @click="showArchiveDialog = true"
        >
          Archive
        </v-btn>
        <v-btn
          v-if="store.getters.hasPermission('di:create')"
          color="warning"
          size="small"
          prepend-icon="mdi-alert-circle-outline"
          @click="signalFailure"
        >
          Create Intervention Request (DI)
        </v-btn>
        <v-btn
          v-if="store.getters.hasPermission('eq:maintenance.calendar')"
          color="primary"
          size="small"
          prepend-icon="mdi-calendar-clock"
          @click="openMaintenanceCalendar"
        >
          View Maintenance Calendar
        </v-btn>
      </div>
    </div>

    <FormAlert
      v-if="errorMessage"
      :message="errorMessage"
      type="error"
      dismissible
      class="mb-3"
      @close="errorMessage = ''"
    />
    <FormAlert
      v-if="successMessage"
      :message="successMessage"
      type="success"
      dismissible
      class="mb-3"
      @close="successMessage = ''"
    />

    <!-- Loading skeleton -->
    <div v-if="isLoading && !equipement.id" class="d-flex flex-column gap-3">
      <div class="sh-skeleton" style="height: 230px" />
      <div class="sh-skeleton" style="height: 120px" />
      <div class="sh-skeleton" style="height: 200px" />
    </div>

    <template v-else-if="equipement.id">
      <!-- Overview card -->
      <v-card class="mb-3">
        <div class="sh-section-head">
          <div>
            <div class="sh-section-title">Overview</div>
            <div class="sh-section-sub">Identity, installation and acquisition details</div>
          </div>
          <span
            class="sh-badge"
            :class="statusBadge(equipement.dernier_statut?.statut)"
          >
            <span class="sh-dot" style="background: currentColor" />
            {{ statusLabel }}
          </span>
        </div>
        <v-divider />
        <v-card-text class="pa-4">
          <v-row dense>
            <v-col cols="12" md="3">
              <div class="sh-hero-image">
                <v-img
                  v-if="equipement.lienImage"
                  :src="`${BASE_URL}/media/${equipement.lienImage}`"
                  aspect-ratio="4/3"
                  cover
                  alt="Equipment image"
                />
                <div v-else class="sh-hero-placeholder">
                  <v-icon size="32">mdi-image-off-outline</v-icon>
                  <span>No image recorded</span>
                </div>
              </div>
            </v-col>

            <v-col cols="12" md="9">
              <div class="sh-hero-title">{{ equipement.designation || 'Not recorded' }}</div>
              <div class="d-flex align-center flex-wrap gap-2 mt-2">
                <span class="sh-code sh-numeric">{{ equipement.reference || 'Not recorded' }}</span>
                <span v-if="equipement.famille?.nom" class="sh-badge sh-badge--neutral">
                  {{ equipement.famille.nom }}
                </span>
                <span v-if="equipement.dernier_statut?.dateChangement" class="sh-muted text-caption">
                  Status since {{ formatValue(equipement.dernier_statut.dateChangement) }}
                </span>
              </div>

              <v-divider class="my-3" />

              <div class="sh-meta-grid">
                <div class="sh-meta">
                  <div class="sh-meta-label">Department / Location</div>
                  <div class="sh-meta-value">{{ displayValue(equipement.lieu?.nomLieu) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Manufacturer</div>
                  <div class="sh-meta-value">{{ displayValue(equipement.fabricant?.nom) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Model</div>
                  <div class="sh-meta-value">{{ displayValue(equipement.modele?.nom) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Supplier</div>
                  <div class="sh-meta-value">{{ displayValue(equipement.fournisseur?.nom) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Purchase Price</div>
                  <div class="sh-meta-value sh-numeric">{{ formatPrice(equipement.prixAchat) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Commissioning Date</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(equipement.dateMiseEnService) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Created On</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(equipement.dateCreation) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Serial Number</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(equipement.numSerie) }}</div>
                </div>
              </div>
            </v-col>
          </v-row>
        </v-card-text>
      </v-card>

      <!-- Key figures -->
      <v-row dense class="mb-3">
        <v-col v-for="stat in overviewStats" :key="stat.label" cols="6" md="3">
          <v-card class="sh-stat">
            <div class="sh-stat-label"><v-icon size="15">{{ stat.icon }}</v-icon>{{ stat.label }}</div>
            <div class="sh-stat-value sh-numeric">{{ stat.value }}</div>
            <div class="sh-stat-foot">{{ stat.foot }}</div>
          </v-card>
        </v-col>
      </v-row>

      <v-row dense>
        <!-- Main column -->
        <v-col cols="12" xl="8">
          <!-- Technical specifications -->
          <v-card class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Technical Specifications</div>
                <div class="sh-section-sub">Model, classification and installation metadata</div>
              </div>
            </div>
            <v-divider />
            <v-card-text class="pa-4">
              <div class="sh-meta-grid">
                <div v-for="(value, key) in technicalSpecs" :key="key" class="sh-meta">
                  <div class="sh-meta-label">{{ formatLabel(key) }}</div>
                  <div class="sh-meta-value">{{ formatValue(value) }}</div>
                </div>
              </div>
            </v-card-text>
          </v-card>

          <!-- Status history -->
          <EquipmentStatusTimeline
            v-if="store.getters.hasPermission('eq:historique.view')"
            :equipement-id="route.params.id"
            class="mb-3"
          />

          <!-- Corrective maintenance KPIs -->
          <KPIEquipementComponent
            v-if="store.getters.hasPermission('eq:kpi.view')"
            :equipement-id="route.params.id"
            class="mb-3"
          />

          <!-- Maintenance history -->
          <v-card class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Maintenance History</div>
                <div class="sh-section-sub">Work orders linked to this equipment</div>
              </div>
              <span class="sh-count sh-numeric">{{ (equipement.bons_travail || []).length }}</span>
            </div>
            <v-divider />
            <v-data-table
              v-if="equipement.bons_travail && equipement.bons_travail.length > 0"
              :items="equipement.bons_travail"
              :headers="maintenanceHeaders"
              density="compact"
              hide-default-footer
              :items-per-page="-1"
            >
              <template #item.date_assignation="{ item }">
                <span class="sh-numeric">{{ formatDate(item.date_assignation) }}</span>
              </template>
              <template #item.statut="{ item }">
                <span class="sh-badge" :class="interventionBadge(item.statut)">
                  <span class="sh-dot" style="background: currentColor" />
                  {{ INTERVENTION_STATUS[item.statut] || item.statut || 'Not recorded' }}
                </span>
              </template>
              <template #item.action="{ item }">
                <v-btn
                  icon="mdi-eye-outline"
                  size="small"
                  variant="text"
                  color="primary"
                  title="View work order"
                  @click="viewIntervention(item)"
                />
              </template>
            </v-data-table>
            <div v-else class="sh-empty">
              <div class="sh-empty-icon"><v-icon size="22">mdi-wrench-outline</v-icon></div>
              <div class="sh-section-title">No maintenance history</div>
              <div class="text-body-2">No interventions recorded for this equipment.</div>
            </div>
          </v-card>

          <!-- Preventive maintenance / counters -->
          <v-card v-if="store.getters.hasPermission('cp:viewList')" class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Preventive Maintenance</div>
                <div class="sh-section-sub">Counters and current readings</div>
              </div>
              <v-btn
                v-if="store.getters.hasPermission('cp:create')"
                size="small"
                color="primary"
                variant="outlined"
                prepend-icon="mdi-plus"
                @click="openAddCounterDialog"
              >
                Add Preventive Maintenance
              </v-btn>
            </div>
            <v-divider />
            <v-data-table
              v-if="filteredCounters && filteredCounters.length > 0"
              :items="filteredCounters"
              :headers="counterHeaders"
              density="compact"
              hide-default-footer
              :items-per-page="-1"
            >
              <template #item.valeurCourante="{ item }">
                <span class="sh-numeric">
                  {{ item.type === 'Calendaire' ? formatCalendarDate(item.valeurCourante) : item.valeurCourante }}
                </span>
              </template>
              <template #item.type="{ item }">
                {{ item.type === 'Calendaire' ? 'Calendar' : item.type }}
              </template>
              <template #item.action="{ item }">
                <v-btn
                  icon="mdi-eye-outline"
                  size="small"
                  variant="text"
                  color="primary"
                  title="View counter"
                  @click="viewCounter(item)"
                />
              </template>
            </v-data-table>
            <div v-else class="sh-empty">
              <div class="sh-empty-icon"><v-icon size="22">mdi-counter</v-icon></div>
              <div class="text-body-2">No preventive maintenance recorded</div>
            </div>
          </v-card>

          <!-- Consumables -->
          <v-card>
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Consumables</div>
                <div class="sh-section-sub">Parts and supplies associated with this equipment</div>
              </div>
              <span class="sh-count sh-numeric">{{ (equipement.consommables || []).length }}</span>
            </div>
            <v-divider />
            <v-data-table
              v-if="equipement.consommables && equipement.consommables.length > 0"
              :items="equipement.consommables"
              :headers="consumableHeaders"
              density="compact"
              hide-default-footer
              :items-per-page="-1"
            >
              <template #item.reference="{ item }">
                {{ item.reference || 'Not specified' }}
              </template>
              <template #item.fabricant="{ item }">
                {{ item.fabricant || 'Not specified' }}
              </template>
              <template #item.designation="{ item }">
                {{ item.designation || 'Unnamed' }}
              </template>
            </v-data-table>
            <div v-else class="sh-empty">
              <div class="sh-empty-icon"><v-icon size="22">mdi-package-variant-closed</v-icon></div>
              <div class="text-body-2">No consumables associated</div>
            </div>
          </v-card>
        </v-col>

        <!-- Side column -->
        <v-col cols="12" xl="4">
          <!-- Calibration -->
          <v-card class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Calibration</div>
                <div class="sh-section-sub">Metrology record and certificate</div>
              </div>
              <span
                v-if="calibration && calibration.status"
                class="sh-badge"
                :class="calibrationBadge(calibration.status)"
              >
                {{ calibrationLabel(calibration.status) }}
              </span>
            </div>
            <v-divider />
            <v-card-text class="pa-4">
              <div v-if="calibrationLoading" class="d-flex flex-column gap-3">
                <div class="sh-skeleton" style="height: 14px; width: 70%" />
                <div class="sh-skeleton" style="height: 14px; width: 50%" />
                <div class="sh-skeleton" style="height: 14px; width: 60%" />
              </div>
              <div v-else-if="!calibration || calibration.status === 'unknown'" class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon"><v-icon size="20">mdi-certificate-outline</v-icon></div>
                <div class="text-body-2">Calibration information not recorded</div>
              </div>
              <div v-else class="sh-meta-grid sh-meta-grid--one">
                <div class="sh-meta">
                  <div class="sh-meta-label">Last Calibration</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(calibration.last_calibration_date) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Next Calibration</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(calibration.next_calibration_date) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Certificate</div>
                  <div class="sh-meta-value">{{ displayValue(calibration.certificate) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Updated On</div>
                  <div class="sh-meta-value sh-numeric">{{ displayValue(calibration.updated_at) }}</div>
                </div>
                <div v-if="calibration.notes" class="sh-meta">
                  <div class="sh-meta-label">Notes</div>
                  <div class="sh-meta-value">{{ calibration.notes }}</div>
                </div>
              </div>
            </v-card-text>
          </v-card>

          <!-- QR code -->
          <v-card class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">QR Code</div>
                <div class="sh-section-sub">Scan to open this equipment profile</div>
              </div>
            </div>
            <v-divider />
            <v-card-text class="pa-4">
              <div v-if="hasViewListPermission" class="d-flex flex-column align-center gap-3">
                <div class="sh-qr-frame">
                  <img :src="qrImageUrl" alt="Equipment QR code" width="108" height="108" />
                </div>
                <div class="text-center">
                  <div class="sh-meta-value">{{ equipement.designation || 'Not recorded' }}</div>
                  <div class="text-caption sh-muted sh-numeric">{{ equipement.reference || 'No reference' }}</div>
                </div>
                <v-btn
                  variant="outlined"
                  size="small"
                  color="primary"
                  prepend-icon="mdi-printer-outline"
                  :href="qrLabelUrl"
                  target="_blank"
                  rel="noopener"
                  block
                >
                  Download printable label
                </v-btn>
              </div>
              <div v-else class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon"><v-icon size="20">mdi-qrcode</v-icon></div>
                <div class="text-body-2">QR code not available</div>
              </div>
            </v-card-text>
          </v-card>

          <!-- Attached documents -->
          <v-card class="mb-3">
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Attached Documents</div>
                <div class="sh-section-sub">Maintenance plans and equipment files</div>
              </div>
              <v-btn
                v-if="store.getters.hasPermission('eq:document.add')"
                size="small"
                color="primary"
                variant="outlined"
                prepend-icon="mdi-plus"
                @click="handleModalOpening"
              >
                Add
              </v-btn>
            </div>
            <v-divider />
            <v-card-text class="pa-4">
              <div class="sh-subsection-head">Maintenance Plan Documents</div>
              <DocumentList
                v-if="technicalDocuments.length > 0"
                :documents="technicalDocuments"
                :show-type="true"
                :show-delete="false"
                @download-success="handleDownloadSuccess"
                @download-error="handleDownloadError"
                @delete-success="handleDeleteSuccess"
                @delete-error="handleDeleteError"
              />
              <div v-else class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon"><v-icon size="18">mdi-file-document-outline</v-icon></div>
                <span>No technical documents recorded</span>
              </div>

              <v-divider class="my-3" />
              <div class="sh-subsection-head">Equipment Documents</div>
              <DocumentList
                v-if="equipmentDocuments.length > 0"
                :documents="equipmentDocuments"
                :show-type="true"
                :show-delete="store.getters.hasPermission('eq:document.delete')"
                @download-success="handleDownloadSuccess"
                @download-error="handleDownloadError"
                @delete-success="handleDeleteSuccess"
                @delete-error="handleDeleteError"
              />
              <div v-else class="sh-empty sh-empty--compact">
                <div class="sh-empty-icon"><v-icon size="18">mdi-file-document-outline</v-icon></div>
                <span>No documents associated with this equipment</span>
              </div>
            </v-card-text>
          </v-card>

          <!-- Cost summary -->
          <v-card>
            <div class="sh-section-head">
              <div>
                <div class="sh-section-title">Cost Summary</div>
                <div class="sh-section-sub">Recorded acquisition and linked activity</div>
              </div>
            </div>
            <v-divider />
            <v-card-text class="pa-4">
              <div class="sh-meta-grid sh-meta-grid--one">
                <div class="sh-meta">
                  <div class="sh-meta-label">Purchase Price</div>
                  <div class="sh-meta-value sh-numeric sh-price">{{ formatPrice(equipement.prixAchat) }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Work Orders</div>
                  <div class="sh-meta-value sh-numeric">{{ (equipement.bons_travail || []).length }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Linked Consumables</div>
                  <div class="sh-meta-value sh-numeric">{{ (equipement.consommables || []).length }}</div>
                </div>
                <div class="sh-meta">
                  <div class="sh-meta-label">Attachments</div>
                  <div class="sh-meta-value sh-numeric">{{ technicalDocuments.length + equipmentDocuments.length }}</div>
                </div>
              </div>
              <p class="text-caption sh-muted mt-3 mb-0">
                Figures reflect recorded data only; maintenance costs are not estimated.
              </p>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>
    </template>
  </v-container>

  <ConfirmationModal v-model="showArchiveDialog"
    title="Confirm Archiving"
    message="Are you sure you want to archive this equipment?
          It will no longer be visible in the equipment list."
    confirmText="Archive"
    @confirm="archiveEquipment"
    @cancel="showArchiveDialog = false"
  />

  <!-- Dialog pour ajouter un document -->
  <v-dialog v-model="showAddDocumentDialog" max-width="900px" @click:outside="closeDocumentDialog">
    <v-card>
      <div class="sh-dialog-head">
        <span class="sh-section-title">Add Document</span>
      </div>
      <v-divider />
      <v-card-text class="pa-4">
        <DocumentForm v-model="newDocuments" :type-documents="typesDocuments" />
      </v-card-text>
      <v-card-actions class="justify-end pa-4">
        <v-btn variant="text" @click="closeDocumentDialog">Cancel</v-btn>
        <v-btn color="primary" :loading="addingDocument" @click="submitDocument">Add</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>

  <!-- Dialog pour ajouter une maintenance préventive -->
  <v-dialog v-model="showCounterDialog" max-width="600px" @click:outside="closeCounterDialog">
    <v-card>
      <div class="sh-dialog-head">
        <span class="sh-section-title">Add Preventive Maintenance</span>
      </div>
      <v-divider />
      <v-card-text class="pa-4">
        <CounterInlineForm
          v-if="currentCounter"
          v-model="currentCounter"
          :is-edit-mode="false"
          @save="saveCounter"
          @cancel="closeCounterDialog"
        />
      </v-card-text>
    </v-card>
  </v-dialog>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { useStore } from 'vuex';
import { useRouter, useRoute } from 'vue-router';
import FormAlert from '@/components/common/FormAlert.vue';
import CounterInlineForm from '@/components/Forms/CounterInlineForm.vue';
import DocumentForm from '@/components/Forms/DocumentForm.vue';
import DocumentList from '@/components/DocumentList.vue';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';
import KPIEquipementComponent      from '@/components/KPIEquipementComponent.vue';
import EquipmentStatusTimeline     from '@/components/EquipmentStatusTimeline.vue';
import { useApi } from '@/composables/useApi';
import { getStatusLabel, formatCalendarDate } from '@/utils/helpers';
import { API_BASE_URL, BASE_URL, INTERVENTION_STATUS, TABLE_HEADERS } from '@/utils/constants';

const router = useRouter();
const route = useRoute();
const api = useApi(API_BASE_URL);
const calibrationApi = useApi(API_BASE_URL);
const store = useStore();

const equipement = computed(() => api.data.value || {});
const isLoading = computed(() => api.loading.value);
const errorMessage = ref('');
const successMessage = ref('');
const showEditButton = ref(store.getters.hasPermission('eq:edit'));
const editButtonText = ref('Edit Equipment');

const hasViewListPermission = computed(() => store.getters.hasPermission('eq:viewList'));
const qrImageUrl = computed(() => `/api/smart-hospital/qr/${route.params.id}/image/`);
const qrLabelUrl = computed(() => `/api/smart-hospital/qr/${route.params.id}/label/`);

// Calibration record (existing SmartHospital endpoint)
const calibration = ref(null);
const calibrationLoading = ref(false);

const fetchCalibration = async () => {
  if (!hasViewListPermission.value || !route.params.id) return;
  calibrationLoading.value = true;
  try {
    calibration.value = await calibrationApi.get(`smart-hospital/calibration/${route.params.id}/`);
  } catch {
    calibration.value = null;
  } finally {
    calibrationLoading.value = false;
  }
};

// Archive
const showArchiveDialog = ref(false);
const archiving = ref(false);

const archiveEquipment = async () => {
  archiving.value = true;
  try {
    await api.patch(`equipements/${route.params.id}/set-archive/`, { archive: true });
    successMessage.value = 'Equipment archived successfully';
    showArchiveDialog.value = false;
    setTimeout(() => {
      router.push({ name: 'EquipmentList' });
    }, 1000);
  } catch (error) {
    console.error("Error archiving equipment:", error);
    errorMessage.value = "Error archiving equipment";
    showArchiveDialog.value = false;
  } finally {
    archiving.value = false;
  }
};

// Document
const EMPTY_DOC = { nomDocument: '', typeDocument_id: null, file: null };
const typesDocuments = ref([]);
const showAddDocumentDialog = ref(false);
const addingDocument = ref(false);
const newDocuments = ref([{ ...EMPTY_DOC }]);

const fetchTypesDocuments = async () => {
  if (typesDocuments.value.length > 0) return;
  try {
    const docApi = useApi(API_BASE_URL);
    typesDocuments.value = (await docApi.get('types-documents/')) ?? [];
  } catch (e) {
    console.error('Error loading document types:', e);
  }
};

const openModal = () => {
  showAddDocumentDialog.value = true;
};

const handleModalOpening = async () => {
  await fetchTypesDocuments();
  openModal();
};

const closeDocumentDialog = () => {
  showAddDocumentDialog.value = false;
  newDocuments.value = [{ ...EMPTY_DOC }];
};

const submitDocument = async () => {
  const doc = newDocuments.value[0];
  if (!doc?.file || !doc?.typeDocument_id) return;

  addingDocument.value = true;
  try {
    const fd = new FormData();
    fd.append('file', doc.file);
    fd.append('typeDocument_id', doc.typeDocument_id);
    if (doc.nomDocument) fd.append('nomDocument', doc.nomDocument);

    const docApi = useApi(API_BASE_URL);
    await docApi.post(`equipements/${route.params.id}/add_document/`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });

    successMessage.value = 'Document added successfully';
    closeDocumentDialog();
    await fetchEquipmentData();
    setTimeout(() => successMessage.value = '', 3000);
  } catch (error) {
    console.error('Error adding document:', error);
    errorMessage.value = "Error adding document";
  } finally {
    addingDocument.value = false;
  }
};

// Dialog compteur
const showCounterDialog = ref(false);
const currentCounter = ref(null);
const fileredCounters = ref([]);

const filteredCounters = computed(() => {
  if (!equipement.value.compteurs) return [];
  return equipement.value.compteurs;
});

const getEmptyCounter = () => ({
  nomCompteur: '',
  unite: 'heures',
  valeurCourante: 0,
  estPrincipal: false,
  type: 'Numérique'
});

// Documents des plans de maintenance (techniques)
const technicalDocuments = computed(() => {
  const docs = equipement.value.documents || [];
  return docs.map(doc => ({
    id: doc.id,
    titre: doc.titre,
    path: doc.path,
    type_nom: doc.type_nom || null
  }));
});

// Documents directement associés à l'équipement
const equipmentDocuments = computed(() => {
  const docs = equipement.value.documents_equipement || [];
  return docs.map(doc => ({
    id: doc.id,
    titre: doc.titre,
    path: doc.path,
    type_nom: doc.type_nom || null
  }));
});

const equipmentDetails = computed(() => {
  if (!equipement.value) return {};
  const { id,
    reference, designation, dateMiseEnService, prixAchat
  } = equipement.value;

  const type = equipement.value.type_display || '';
  const lieu = equipement.value.lieu?.nomLieu || '';
  const modele = equipement.value.modele?.nom || '';
  const fournisseur = equipement.value.fournisseur?.nom || '';
  const fabricant = equipement.value.fabricant?.nom || '';
  const statut = equipement.value.dernier_statut?.statut || '';

  return {
    id,
    reference, designation, type, dateMiseEnService, prixAchat,
    lieu, modele, fournisseur, fabricant, statut
  };
});

const statusBadge = (code) => ({
  EN_FONCTIONNEMENT: 'sh-badge--success',
  DEGRADE: 'sh-badge--warning',
  A_LARRET: 'sh-badge--danger',
  HORS_SERVICE: 'sh-badge--neutral',
}[code] || 'sh-badge--neutral');

const statusLabel = computed(() => {
  const code = equipement.value.dernier_statut?.statut;
  return code ? getStatusLabel(code) : 'Not recorded';
});

const interventionBadge = (code) => ({
  EN_ATTENTE: 'sh-badge--warning',
  EN_COURS: 'sh-badge--info',
  TERMINE: 'sh-badge--success',
  EN_RETARD: 'sh-badge--danger',
  CLOTURE: 'sh-badge--neutral',
}[code] || 'sh-badge--neutral');

const calibrationBadge = (status) => ({
  overdue: 'sh-badge--danger',
  due_soon: 'sh-badge--warning',
  valid: 'sh-badge--success',
  certificate_on_file: 'sh-badge--info',
}[status] || 'sh-badge--neutral');

const calibrationLabel = (status) => ({
  overdue: 'Overdue',
  due_soon: 'Due soon',
  valid: 'Valid',
  certificate_on_file: 'Certificate on file',
  unknown: 'Unknown',
}[status] || status);

const displayValue = (value) => {
  if (value === null || value === undefined || value === '') return 'Not recorded';
  return formatValue(value);
};

const formatPrice = (value) => {
  if (value === null || value === undefined || value === '') return 'Not recorded';
  const num = Number(value);
  return Number.isFinite(num)
    ? num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    : String(value);
};

const overviewStats = computed(() => [
  {
    label: 'Work Orders',
    value: (equipement.value.bons_travail || []).length,
    foot: 'Maintenance interventions',
    icon: 'mdi-wrench-outline',
  },
  {
    label: 'Counters',
    value: filteredCounters.value.length,
    foot: 'Preventive tracking',
    icon: 'mdi-counter',
  },
  {
    label: 'Documents',
    value: technicalDocuments.value.length + equipmentDocuments.value.length,
    foot: 'Attached files',
    icon: 'mdi-file-document-outline',
  },
  {
    label: 'Purchase Price',
    value: formatPrice(equipement.value.prixAchat),
    foot: 'Recorded acquisition value',
    icon: 'mdi-currency-usd',
  },
]);

const technicalSpecs = computed(() => {
  const e = equipement.value || {};
  const specs = {
    numSerie: e.numSerie,
    type: e.type_display,
    famille: e.famille?.nom,
    modele: e.modele?.nom,
    fabricant: e.fabricant?.nom,
    fournisseur: e.fournisseur?.nom,
    createurEquipement: e.createurEquipement,
  };
  if (e.x !== null && e.x !== undefined || e.y !== null && e.y !== undefined) {
    specs.coordonnees = `X: ${e.x ?? '—'}, Y: ${e.y ?? '—'}`;
  }
  return specs;
});

const withAlignedActions = (headers) =>
  headers.map(h => ({
    ...h,
    align: h.value === 'action' ? 'end' : 'start',
  }));

const maintenanceHeaders = computed(() =>
  withAlignedActions(TABLE_HEADERS.INTERVENTIONS_EQUIPMENT).map(h => ({
    ...h,
    title: ({
      id: 'Work Order #',
      nom: 'Description',
      date_assignation: 'Assigned',
      statut: 'Status',
      action: '',
    })[h.value] || h.title,
  })),
);

const counterHeaders = computed(() =>
  withAlignedActions(TABLE_HEADERS.COUNTER).map(h => ({
    ...h,
    title: h.value === 'id' ? 'ID' : h.title,
  })),
);

const consumableHeaders = computed(() =>
  withAlignedActions(TABLE_HEADERS.CONSUMABLES),
);

const fetchEquipmentData = async () => {
  errorMessage.value = '';
  try {
    await api.get(`equipement/${route.params.id}/affichage/?seuils_lite=true`);
  } catch (error) {
    console.error("Error retrieving equipment data:", error);
    errorMessage.value = "Error loading equipment";
  }
};

const formatLabel = (key) => {
  const labels = {
    reference: 'GMAO Code',
    designation: 'Description',
    type: "Equipment Type",
    dateMiseEnService: 'Commissioning Date',
    prixAchat: "Purchase Price",
    lieu: 'Location',
    modele: 'Model',
    fournisseur: 'Supplier',
    fabricant: 'Manufacturer',
    statut: 'Status',
    numSerie: 'Serial Number',
    famille: 'Family',
    createurEquipement: 'Created By',
    coordonnees: 'Coordinates',
  };
  return labels[key] || key;
};

const isoDateTimeRegex = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?$/;

const formatDate = (isoString) => {
  const d = new Date(isoString);
  if (isNaN(d.getTime())) return isoString;

  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  }).replace(' ', ' at ');
};

const formatValue = (value) => {
  if (value === null || value === undefined) return 'Not recorded';

  if (typeof value === 'boolean') {
    return value ? 'Yes' : 'No';
  }

  if (typeof value === 'number') {
    return value.toLocaleString('en-US');
  }

  if (typeof value === 'string') {
    const trimmed = value.trim();

    if (isoDateTimeRegex.test(trimmed)) {
      const ts = Date.parse(trimmed);
      if (!isNaN(ts)) {
        return formatDate(trimmed);
      }
      return trimmed;
    }

    const isoDateOnly = /^\d{4}-\d{2}-\d{2}$/;
    if (isoDateOnly.test(trimmed)) {
      const ts = Date.parse(trimmed);
      if (!isNaN(ts)) {
        return new Intl.DateTimeFormat('en-US', { year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(ts));
      }
      return trimmed;
    }

    return trimmed === '' ? 'Not recorded' : trimmed;
  }

  return String(value) || 'Not recorded';
};


const viewIntervention = (intervention) => {
  if (intervention && intervention.id) {
    if(route.query.from === 'dashboard') {
      router.push({
        name: 'InterventionDetail',
        params: { id: intervention.id },
        query: { from: route.query.from }
      });
      return;
    }

    router.push({
      name: 'InterventionDetail',
      params: { id: intervention.id },
      query: { from: 'equipment', equipmentId: equipement.value.id }
    });
  }
};

const signalFailure = () => {
  if (equipement.value.reference) {
    router.push({
      name: 'CreateFailure',
      params: { equipementId: equipement.value.id }
    });
  }
};

const openMaintenanceCalendar = () => {
  const equipmentId = equipmentDetails.value?.id;
  if (!equipmentId) return;

  router.push({
    name: 'Calendar',
    query: {
      from: 'equipment',
      mode: 'maintenance',
      equipmentId: equipmentId
    }
  });
};

const viewCounter = (counter) => {
  router.push({
    name: 'CounterDetail',
    params: { id: counter.id },
    query: { from: 'equipment', equipmentId: equipmentDetails.value.id }
  });
};

const openAddCounterDialog = () => {
  currentCounter.value = getEmptyCounter();
  showCounterDialog.value = true;
};

const closeCounterDialog = () => {
  showCounterDialog.value = false;
  currentCounter.value = null;
};

const saveCounter = async () => {
  try {
    const fd = new FormData();

    const counterData = {
      nom: currentCounter.value.nomCompteur,
      unite: currentCounter.value.unite,
      valeurCourante: currentCounter.value.valeurCourante ?? 0,
      estPrincipal: currentCounter.value.estPrincipal,
      equipement: route.params.id,
      type: currentCounter.value.type
    };

    fd.append('compteur', JSON.stringify(counterData));

    const counterApi = useApi(API_BASE_URL);
    await counterApi.post('compteurs/', fd, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });

    successMessage.value = 'Counter created successfully';
    closeCounterDialog();
    await fetchEquipmentData();

    setTimeout(() => successMessage.value = '', 3000);
  } catch (error) {
    console.error('Error creating counter:', error);
    errorMessage.value = 'Error creating counter';
  }
};

const handleDownloadSuccess = (message) => {
  successMessage.value = message;
  setTimeout(() => successMessage.value = '', 3000);
};

const handleDownloadError = (message) => {
  errorMessage.value = message;
  setTimeout(() => errorMessage.value = '', 3000);
};

const handleDeleteSuccess = async () => {
  successMessage.value = 'Document deleted successfully';
  await fetchEquipmentData();
  setTimeout(() => successMessage.value = '', 3000);
};

const handleDeleteError = (message) => {
  errorMessage.value = message;
  setTimeout(() => errorMessage.value = '', 3000);
};

let successTimer = null;
watch(() => successMessage.value, (val) => {
  if (successTimer) clearTimeout(successTimer);
  if (val) successTimer = setTimeout(() => { successMessage.value = ''; }, 4000);
});

onMounted(() => {
  fetchEquipmentData();
  fetchCalibration();
});

const editCurrentEquip = () => {
  router.push({
    name: 'EditEquipment',
    params: { id: equipmentDetails.value.id },
    query: { from: 'equipment', equipmentId: equipmentDetails.value.id }
  });
};
</script>

<style scoped>
.sh-ref {
  font-weight: 600;
  color: var(--sh-text);
}
.sh-muted {
  color: var(--sh-text-subtle);
}
.sh-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 14px 18px 12px;
}
.sh-section-sub {
  font-size: 0.75rem;
  color: var(--sh-text-subtle);
  margin-top: 2px;
}
.sh-count {
  font-size: 0.72rem;
  color: var(--sh-text-muted);
  background: var(--sh-surface-subtle);
  border: 1px solid var(--sh-border);
  padding: 2px 8px;
  border-radius: 6px;
}
.sh-hero-image {
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  overflow: hidden;
  background: var(--sh-surface-subtle);
}
.sh-hero-placeholder {
  aspect-ratio: 4/3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: var(--sh-text-subtle);
  font-size: 0.78rem;
}
.sh-hero-title {
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--sh-text);
}
.sh-code {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--sh-primary-dark);
  background: var(--sh-primary-soft);
  padding: 3px 8px;
  border-radius: 6px;
}
.sh-meta-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 14px 20px;
}
.sh-meta-grid--one {
  grid-template-columns: 1fr;
  gap: 12px;
}
.sh-meta-label {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--sh-text-subtle);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 3px;
}
.sh-meta-value {
  font-size: 0.875rem;
  color: var(--sh-text);
  font-weight: 500;
  word-break: break-word;
}
.sh-price {
  font-size: 1.15rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}
.sh-subsection-head {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--sh-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 8px;
}
.sh-qr-frame {
  background: #fff;
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  padding: 10px;
  display: inline-flex;
}
.sh-qr-frame img {
  display: block;
}
.sh-empty--compact {
  padding: 20px 12px;
  font-size: 0.8rem;
}
.sh-empty--compact .sh-empty-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
}
.sh-dialog-head {
  padding: 16px 20px 12px;
}
</style>
