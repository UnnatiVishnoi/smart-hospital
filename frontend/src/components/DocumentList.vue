<template>
  <div>
    <v-data-table
      :headers="headers"
      :items="documents"
      density="compact"
      hide-default-footer
      :items-per-page="-1"
      class="sh-doc-table"
    >
      <template #item.name="{ item }">
        <div class="d-flex align-center gap-2">
          <span class="sh-doc-icon"><v-icon size="15">mdi-file-document-outline</v-icon></span>
          <span class="sh-doc-title">{{ item.titre }}</span>
        </div>
      </template>

      <template #item.type="{ item }">
        <span class="sh-badge sh-badge--neutral">{{ item.type_nom || 'Not recorded' }}</span>
      </template>

      <template #item.actions="{ item }">
        <div class="text-no-wrap d-flex align-center justify-end">
          <v-btn
            icon="mdi-download-outline"
            size="small"
            variant="text"
            color="primary"
            :class="{ 'mr-1': showDelete }"
            @click="handleDownload(item)"
            :disabled="downloadingDoc"
            title="Download document"
          />

          <v-btn
            v-if="showDelete"
            icon="mdi-delete-outline"
            size="small"
            variant="text"
            color="error"
            @click="openDeleteModal(item)"
            :disabled="deletingDoc"
            title="Delete document"
          />
        </div>
      </template>

      <template #no-data>
        <div class="sh-empty sh-empty--compact">
          <div class="sh-empty-icon"><v-icon size="20">mdi-file-document-outline</v-icon></div>
          <span>No documents recorded</span>
        </div>
      </template>
    </v-data-table>

    <!-- Modale de confirmation de suppression -->
    <ConfirmationModal
      v-model="showDeleteModal"
      type="error"
      title="Delete document"
      :message="deleteMessage"
      confirm-text="Delete"
      cancel-text="Cancel"
      confirm-icon="mdi-delete"
      :loading="deletingDoc"
      @confirm="confirmDelete"
      @cancel="cancelDelete"
    />
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useApi } from '@/composables/useApi';
import { BASE_URL, MEDIA_BASE_URL, API_BASE_URL, TABLE_HEADERS } from '@/utils/constants';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';

const props = defineProps({
  documents: {
    type: Array,
    default: () => []
  },
  showType: {
    type: Boolean,
    default: false
  },
  showDelete: {
    type: Boolean,
    default: true
  }
});

const emit = defineEmits(['delete-success', 'delete-error', 'download-error', 'download-success']);

const api = useApi(API_BASE_URL);

const downloadingDoc = ref(false);
const deletingDoc = ref(false);
const showDeleteModal = ref(false);
const docToDelete = ref(null);

const deleteMessage = computed(() => {
  const name = docToDelete.value?.titre || 'this document';
  return `Are you sure you want to delete the document "${name}"?\n\nThis action is irreversible.`;
});

const openDeleteModal = (item) => {
  docToDelete.value = item;
  showDeleteModal.value = true;
};

const cancelDelete = () => {
  showDeleteModal.value = false;
  docToDelete.value = null;
};

const confirmDelete = async () => {
  if (!docToDelete.value?.id) {
    emit('delete-error', 'Document ID not found');
    showDeleteModal.value = false;
    docToDelete.value = null;
    return;
  }

  deletingDoc.value = true;
  try {
    await api.remove(`documents/${docToDelete.value.id}/`);
    showDeleteModal.value = false;
    docToDelete.value = null;
    emit('delete-success');
  } catch (error) {
    emit('delete-error', 'Error deleting the document');
  } finally {
    deletingDoc.value = false;
  }
};

const handleDownload = async (item) => {
  downloadingDoc.value = true;
  try {
    const raw = item?.path || item?.lienDocumentIntervention || item?.cheminAcces;
    if (!raw) {
      emit('download-error', 'Document path not found');
      return;
    }

    const path = String(raw).replace(/^\/+/, '').split('/media/').pop();
    const response = await fetch(`${BASE_URL}${MEDIA_BASE_URL}${path}`);

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = path.split('/').pop() || 'document';
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);

    emit('download-success');
  } catch (error) {
    emit('download-error', 'Error downloading the document');
  } finally {
    downloadingDoc.value = false;
  }
};

const headers = computed(() => {
  // Mapper les headers de constants.js au format Vuetify 3
  const baseHeaders = TABLE_HEADERS.DOCUMENTS.map(h => ({
    title: h.title,
    key: h.value === 'nomDocument' ? 'name' : h.value === 'typeDocument' ? 'type' : h.value === 'action' ? 'actions' : h.value,
    align: h.align === 'center' && h.value === 'action' ? 'end' : 'start',
    sortable: h.sortable
  }));

  if (!props.showType) {
    return baseHeaders.filter(h => h.key !== 'type');
  }

  return baseHeaders;
});
</script>

<style scoped>
.sh-doc-table :deep(table) {
  table-layout: fixed;
  width: 100%;
}
.sh-doc-table :deep(.v-data-table__wrapper) {
  overflow-x: hidden !important;
}
.sh-doc-icon {
  width: 26px;
  height: 26px;
  border-radius: 6px;
  display: inline-grid;
  place-items: center;
  flex: none;
  background: var(--sh-primary-soft);
  color: var(--sh-primary);
}
.sh-doc-title {
  font-size: 0.82rem;
  font-weight: 500;
  color: var(--sh-text);
  word-wrap: break-word;
  white-space: normal;
}
.sh-empty--compact {
  padding: 24px 12px;
  font-size: 0.8rem;
}
.sh-empty--compact .sh-empty-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
}
</style>
