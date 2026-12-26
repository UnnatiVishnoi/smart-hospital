<template>
	<div class="sh-documents">
		<div v-if="documents.length === 0" class="sh-empty sh-doc-empty">
			<div class="sh-empty-icon"><v-icon icon="mdi-file-document-outline" size="24" /></div>
			<div class="sh-section-title">No documents attached</div>
			<p class="sh-subtitle">Add a document to associate files with this record.</p>
		</div>

		<div
			v-for="(doc, index) in documents"
			:key="index"
			class="sh-doc-row mb-3"
		>
			<div class="d-flex align-center justify-space-between mb-3">
				<span class="sh-section-title">Document {{ index + 1 }}</span>
				<v-btn
					icon="mdi-delete-outline"
					size="small"
					variant="text"
					color="error"
					@click="openDeleteModal(index)"
				/>
			</div>

			<v-row dense>
				<v-col cols="12" md="4">
					<FormField
						:model-value="doc.nomDocument"
						@update:modelValue="(value) => updateDocument(index, { nomDocument: value })"
						:field-name="`document_nom_${index}`"
						label="Name"
						placeholder="Document name"
						clearable
					/>
				</v-col>
				
				<v-col cols="12" md="4">
					<FormSelect
						:model-value="doc.typeDocument_id"
						@update:modelValue="(value) => updateDocument(index, { typeDocument_id: value })"
						:field-name="`document_type_${index}`"
						label="Type"
						:items="typeDocuments"
						item-title="nomTypeDocument"
						item-value="id"
						placeholder="Select a type"
						:rules="[v => !!v || 'Type is required']"
					/>
				</v-col>

				<v-col cols="12" md="4">
					<FormFileInput
						:model-value="doc.file"
						@update:modelValue="(value) => updateDocument(index, { file: value })"
						:name="`document_file_${index}`"
						label="File"
					/>
					<div v-if="doc.existingFileName" class="mt-2">
						<span class="sh-badge sh-badge--neutral">Current: {{ doc.existingFileName }}</span>
					</div>
				</v-col>
			</v-row>
		</div>

		<div class="d-flex justify-start">
			<v-btn variant="tonal" color="primary" size="small" prepend-icon="mdi-plus" @click="addDocument">
				Add document
			</v-btn>
		</div>

		<!-- Delete confirmation dialog -->
		<ConfirmationModal
			v-model="showDeleteModal"
			type="error"
			title="Delete document"
			message="Are you sure you want to delete this document?\n\nThis action is irreversible."
			confirm-text="Delete"
			cancel-text="Cancel"
			confirm-icon="mdi-delete"
			:loading="deletingDoc"
			@confirm="confirmDelete"
			@cancel="cancelDelete"
		/>
	</div>
</template>

<style scoped>
.sh-doc-row {
  padding: 16px 18px;
  border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm);
  background: var(--sh-surface-subtle);
}
.sh-doc-empty {
  border: 1px dashed var(--sh-border-strong);
  border-radius: var(--sh-radius-sm);
  margin-bottom: 16px;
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
import { computed, provide, ref } from 'vue';
import { FormField, FormSelect, FormFileInput } from '@/components/common';
import ConfirmationModal from '@/components/common/ConfirmationModal.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';

const props = defineProps({
	modelValue: {
		type: Array,
		default: () => []
	},
	typeDocuments: {
		type: Array,
		default: () => []
	}
});

const emit = defineEmits(['update:modelValue']);

const EMPTY_ROW = { 
	document_id: null, 
	nomDocument: '', 
	typeDocument_id: null, 
	file: null,
	existingFileName: null
};

const documents = computed(() => (Array.isArray(props.modelValue) ? props.modelValue : []));

// Fonction isFieldRequired personnalisée pour gérer les fichiers existants
const isFieldRequired = (fieldName) => {
	// Extraire l'index du nom du champ
	const match = fieldName.match(/document_(\w+)_(\d+)/);
	if (!match) return false;
	
	const [, fieldType, indexStr] = match;
	const index = parseInt(indexStr);
	
	// Type est toujours requis
	if (fieldType === 'type') return true;
	
	// Fichier requis seulement si pas de fichier existant
	if (fieldType === 'file') {
		return !documents.value[index]?.existingFileName;
	}
	
	return false;
};

// Fournir isFieldRequired aux composants enfants
provide('isFieldRequired', isFieldRequired);

const updateDocument = (index, patch) => {
	const current = Array.isArray(props.modelValue) ? props.modelValue : [];
	if (index < 0 || index >= current.length) return;
	const next = current.map((doc, i) => (i === index ? { ...doc, ...patch } : doc));
	emit('update:modelValue', next);
};

const addDocument = () => {
	const current = Array.isArray(props.modelValue) ? props.modelValue : [];
	emit('update:modelValue', [...current, { ...EMPTY_ROW }]);
};

const showDeleteModal = ref(false);
const deletingDoc = ref(false);
const indexToDelete = ref(null);

const openDeleteModal = (index) => {
	const current = Array.isArray(props.modelValue) ? props.modelValue : [];
	if (index < 0 || index >= current.length) return;
	const doc = current[index];
	
	// Si c'est un document existant (avec ID), on ouvre la modale
	if (doc?.document_id && Number.isInteger(Number(doc.document_id)) && Number(doc.document_id) > 0) {
		indexToDelete.value = index;
		showDeleteModal.value = true;
	} else {
		// Sinon, on supprime directement la ligne vide
		const next = current.filter((_, i) => i !== index);
		emit('update:modelValue', next);
	}
};

const cancelDelete = () => {
	showDeleteModal.value = false;
	indexToDelete.value = null;
};

const confirmDelete = async () => {
	if (indexToDelete.value === null) return;
	
	const current = Array.isArray(props.modelValue) ? props.modelValue : [];
	if (indexToDelete.value < 0 || indexToDelete.value >= current.length) {
		showDeleteModal.value = false;
		indexToDelete.value = null;
		return;
	}
	const doc = current[indexToDelete.value];
	
	// Si le document a un ID (document existant), on le supprime du backend
	if (doc?.document_id && Number.isInteger(Number(doc.document_id)) && Number(doc.document_id) > 0) {
		deletingDoc.value = true;
		try {
			const api = useApi(API_BASE_URL);
			await api.remove(`documents/${doc.document_id}/`);
		} catch (error) {
			console.error('Error deleting the document:', error);
		} finally {
			deletingDoc.value = false;
		}
	}
	
	const next = current.filter((_, i) => i !== indexToDelete.value);
	emit('update:modelValue', next);
	
	showDeleteModal.value = false;
	indexToDelete.value = null;
};
</script>
