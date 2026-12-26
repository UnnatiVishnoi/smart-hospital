<template>
	<BaseForm
		v-model="formData"
		:title="title"
		title-class="sh-section-title"
		:loading="loading"
		:validation-schema="validationSchema"
		:error-message="errorMessage"
		:success-message="successMessage"
		:submit-button-text="submitButtonText"
		:submit-button-color="submitButtonColor"
		:handleSubmit="save"
		:custom-cancel-action="close"
		actions-container-class="d-flex justify-end gap-2 mt-2"
		submit-button-class="mt-2"
		cancel-button-class="mt-2 mr-3"
	>
		<template #default>
			<!-- Profile photo -->
			<div class="sh-form-section">
				<div class="sh-section-title mb-3">Profile Photo</div>
				<ProfilPicForm
					ref="profilPicFormRef"
					v-model="formData.photoProfil"
					:existing-photo-path="existingPhotoPath"
					@delete-existing="onDeleteExistingPhoto"
				/>
			</div>

			<!-- Information -->
			<div class="sh-form-section">
				<div class="sh-section-title mb-3">Information</div>
				<v-row dense>
					<v-col cols="12" md="6">
						<FormField
							v-model="formData.nomUtilisateur"
							field-name="nomUtilisateur"
							label="Username"
							placeholder="jdupont, marie.martin..."
						/>
					</v-col>

					<v-col cols="12" md="6">
						<FormField
							v-model="formData.email"
							field-name="email"
							label="Email"
							type="email"
							placeholder="user@example.com"
						/>
					</v-col>

					<v-col cols="12" md="6">
						<FormField
							v-model="formData.prenom"
							field-name="prenom"
							label="First name"
							placeholder="Marie, John..."
						/>
					</v-col>

					<v-col cols="12" md="6">
						<FormField
							v-model="formData.nomFamille"
							field-name="nomFamille"
							label="Last name"
							placeholder="Dupont, Smith..."
						/>
					</v-col>

					<v-col cols="12" md="6">
						<FormSelect
							v-model="formData.role"
							field-name="role"
							label="Role"
							:items="roleOptions"
							item-title="label"
							item-value="value"
							placeholder="Select a role"
							:disabled="isEditingSelf"
							:hint="isEditingSelf ? 'You cannot change your own role' : ''"
							:persistent-hint="isEditingSelf"
						/>
					</v-col>

					<v-col cols="12" md="6" class="d-flex align-center">
						<FormCheckbox
							v-model="formData.actif"
							field-name="actif"
							label="Active account"
							:disabled="isEditingSelf"
							:hint="isEditingSelf ? 'You cannot deactivate your own account' : ''"
							:persistent-hint="isEditingSelf"
						/>
					</v-col>
				</v-row>
			</div>

			<!-- Password (edit mode only) -->
			<div v-if="isEdit" class="sh-form-section">
				<div class="sh-section-title mb-2">Change Password</div>
				<p class="text-body-2 text-medium-emphasis mb-4">
					Only fill in the fields below if you want to change the password.
					If the user has never had a password, leave the "Current password" field empty.
				</p>
				<v-row dense>
    <v-col v-if="isEditingSelf" cols="12" md="4">
        <FormField
            v-model="passwordForm.ancien"
            field-name="ancien"
            label="Current password"
            type="password"
            placeholder="••••••••"
        />
    </v-col>
    <v-col cols="12" :md="isEditingSelf ? 4 : 6">
        <FormField
            v-model="passwordForm.nouveau"
            field-name="nouveau"
            label="New password"
            type="password"
            placeholder="••••••••"
            :rules="nouveauMotDePasseRules"
        />
    </v-col>
    <v-col cols="12" :md="isEditingSelf ? 4 : 6">
        <FormField
            v-model="passwordForm.confirmation"
            field-name="confirmation"
            label="Confirm password"
            type="password"
            placeholder="••••••••"
            :rules="confirmationMotDePasseRules"
        />
    </v-col>


				</v-row>
			</div>
		</template>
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
import { computed, ref, watch } from 'vue';
import BaseForm from '@/components/common/BaseForm.vue';
import FormField from '@/components/Forms/inputType/FormField.vue';
import FormSelect from '@/components/Forms/inputType/FormSelect.vue';
import FormCheckbox from '@/components/Forms/inputType/FormCheckbox.vue';
import ProfilPicForm from '@/components/Forms/ProfilPicForm.vue';
import { useApi } from '@/composables/useApi';
import { API_BASE_URL } from '@/utils/constants';
import { getUserCreateErrorMessage } from '@/utils/drfErrors';

const props = defineProps({
	title: {
		type: String,
		default: 'User'
	},
	submitButtonText: {
		type: String,
		default: 'Save'
	},
	submitButtonColor: {
		type: String,
		default: 'primary'
	},
	isEdit: {
		type: Boolean,
		default: false
	},
	userId: {
		type: [String, Number],
		default: null
	},
	initialData: {
		type: Object,
		default: () => ({})
	},
	roles: {
		type: Array,
		default: () => []
	},
	currentUserId: {
		type: [String, Number],
		default: null
	}
});

const emit = defineEmits(['created', 'updated', 'close', 'user-sync']);

const api = useApi(API_BASE_URL);

const profilPicFormRef = ref(null);
const loading = ref(false);
const isChangingPassword = ref(false);
const errorMessage = ref('');
const successMessage = ref('');

const formData = ref({
	nomUtilisateur: '',
	prenom: '',
	nomFamille: '',
	email: '',
	actif: true,
	role: null,
	photoProfil: null
});

const passwordForm = ref({
	ancien: '',
	nouveau: '',
	confirmation: ''
});

const originalFormData = ref(null);
const existingPhotoPath = ref('');
const originalPhotoPath = ref('');
const removeExistingPhoto = ref(false);

// Options de rôles formatées
const roleOptions = computed(() =>
	(props.roles || []).map((r) => ({
		label: r.nomRole,
		value: r.id,
	}))
);

// Détecte si l'utilisateur modifie son propre compte
const isEditingSelf = computed(() => {
	if (!props.isEdit || !props.userId || !props.currentUserId) return false;
	return String(props.userId) === String(props.currentUserId);
});

// Schéma de validation
const validationSchema = {
	nomUtilisateur: ['required', { name: 'minLength', params: [2] }],
	prenom: ['required', { name: 'minLength', params: [2] }],
	nomFamille: ['required', { name: 'minLength', params: [2] }],
	email: ['required', 'email'],
	role: ['required']
};

// Règles de validation pour les champs mot de passe (hors schéma)
const nouveauMotDePasseRules = [
	(v) => !v || v.length >= 8 || 'Minimum 8 characters',
];

const confirmationMotDePasseRules = [
	(v) => !passwordForm.value.nouveau || v === passwordForm.value.nouveau || 'Passwords do not match',
];

// Initialisation des données
watch(() => props.initialData, (newData) => {
	if (newData && Object.keys(newData).length > 0) {
		formData.value = {
			nomUtilisateur: newData.nomUtilisateur || '',
			prenom: newData.prenom || '',
			nomFamille: newData.nomFamille || '',
			email: newData.email || '',
			actif: newData.actif !== undefined ? !!newData.actif : true,
			role: newData.role_id || newData.role || null,
			photoProfil: null
		};
		existingPhotoPath.value = newData.photoProfil || '';
		originalPhotoPath.value = newData.photoProfil || '';
		removeExistingPhoto.value = false;
		
		if (props.isEdit) {
			originalFormData.value = JSON.parse(JSON.stringify(formData.value));
		}
	}
}, { immediate: true, deep: true });

// Gestion suppression photo existante
const onDeleteExistingPhoto = () => {
	removeExistingPhoto.value = true;
	existingPhotoPath.value = '';
};

// Fermer le formulaire
const close = () => {
	emit('close');
};

// Détection des changements (mode édition)
const hasChanges = () => {
	if (!props.isEdit || !originalFormData.value) return true;

	const normalizeString = (v) => (typeof v === 'string' ? v.trim() : v);

	const fieldsChanged = ['nomUtilisateur', 'prenom', 'nomFamille', 'email'].some(
		(key) => normalizeString(formData.value?.[key]) !== normalizeString(originalFormData.value?.[key])
	);

	const activeChanged = !!formData.value.actif !== !!originalFormData.value.actif;
	const roleChanged = String(formData.value.role ?? '') !== String(originalFormData.value.role ?? '');

	const photoChanged = (formData.value.photoProfil instanceof File) ||
		(removeExistingPhoto.value && !!originalPhotoPath.value);

	return fieldsChanged || activeChanged || roleChanged || photoChanged;
};

// Sauvegarde
const save = async () => {
	loading.value = true;
	errorMessage.value = '';
	successMessage.value = '';

	// Vérification des changements en mode édition
const passwordFilled = !!(passwordForm.value.nouveau && passwordForm.value.confirmation)
if (props.isEdit && !hasChanges() && !passwordFilled) {
    loading.value = false;
    errorMessage.value = 'No changes detected.';
    return;
}

	try {
		const payloadHasFile = formData.value.photoProfil instanceof File;
		const payload = payloadHasFile ? new FormData() : {};

		const setField = (key, value) => {
			if (payload instanceof FormData) {
				payload.append(key, value);
			} else {
				payload[key] = value;
			}
		};

		setField('nomUtilisateur', formData.value.nomUtilisateur);
		setField('prenom', formData.value.prenom);
		setField('nomFamille', formData.value.nomFamille);
		setField('email', formData.value.email);
		setField('actif', String(!!formData.value.actif));
		
		// Clé différente selon mode création/édition
		if (props.isEdit) {
			setField('role_id', String(formData.value.role));
		} else {
			setField('role', String(formData.value.role));
		}

		if (payloadHasFile) {
			payload.append('photoProfil', formData.value.photoProfil);
		} else if (props.isEdit && removeExistingPhoto.value) {
			setField('photoProfil', null);
		}

		if (props.isEdit) {
const updatedUser = await api.put(`utilisateurs/${props.userId}/`, payload);
emit('user-sync', updatedUser);
successMessage.value = 'User updated successfully.';

// Mise à jour du mot de passe si les champs sont remplis
if (passwordForm.value.nouveau && passwordForm.value.confirmation) {
    await handlePasswordUpdate()
}

setTimeout(() => {
    emit('updated', updatedUser);
}, 800);
	} else {
			const created = await api.post('utilisateurs/', payload);
			successMessage.value = 'User created successfully.';
			setTimeout(() => {
				emit('created', created);
			}, 800);
		}
	} catch (e) {
		console.error('Error saving user:', e);
		errorMessage.value = props.isEdit
			? "Error updating the user."
			: getUserCreateErrorMessage(e);
	} finally {
		loading.value = false;
	}
};

// Mise à jour du mot de passe
const handlePasswordUpdate = async () => {
	if (!props.userId) {
		errorMessage.value = "Unable to change the password: missing ID.";
		return;
	}

	errorMessage.value = '';
	successMessage.value = '';

	const ancien = passwordForm.value.ancien;
	const nouveau = passwordForm.value.nouveau;
	const confirmation = passwordForm.value.confirmation;

	const anyPasswordFieldFilled = !!(ancien || nouveau || confirmation);
	if (!anyPasswordFieldFilled) {
		errorMessage.value = 'Please enter at least the new password.';
		return;
	}

	if (!nouveau || nouveau.length < 8) {
		errorMessage.value = 'The new password must be at least 8 characters long.';
		return;
	}

	if (!confirmation) {
		errorMessage.value = 'Confirmation of the new password is required.';
		return;
	}

	if (nouveau !== confirmation) {
		errorMessage.value = 'Passwords do not match.';
		return;
	}

	isChangingPassword.value = true;
try {
    if (!isEditingSelf.value) {
        // Le responsable modifie un autre utilisateur — pas besoin de l'ancien mot de passe
        await api.post(`utilisateurs/${props.userId}/changer_mot_de_passe/`, {
            ancien_motDePasse: '',
            nouveau_motDePasse: nouveau,
            nouveau_motDePasse_confirmation: confirmation,
        });
        successMessage.value = 'Password updated successfully.';
    } else if (ancien && ancien.trim() !== '') {
        await api.post(`utilisateurs/${props.userId}/changer_mot_de_passe/`, {
            ancien_motDePasse: ancien,
            nouveau_motDePasse: nouveau,
            nouveau_motDePasse_confirmation: confirmation,
        });
        successMessage.value = 'Password updated successfully.';
    } else {
        if (!formData.value.nomUtilisateur) {
            errorMessage.value = "Missing username: unable to set a password.";
            return;
        }
        await api.post('utilisateurs/definir_mot_de_passe/', {
            nomUtilisateur: formData.value.nomUtilisateur,
            nouveau_motDePasse: nouveau,
            nouveau_motDePasse_confirmation: confirmation,
        });
        successMessage.value = 'Password set successfully.';
    }

		passwordForm.value = { ancien: '', nouveau: '', confirmation: '' };
	} catch (e) {
		const detail = e?.response?.data?.detail;
		if (typeof detail === 'string' && detail.trim() !== '') {
			errorMessage.value = detail;
		} else {
			errorMessage.value = "Error updating the password.";
		}
	} finally {
		isChangingPassword.value = false;
	}
};
</script>
