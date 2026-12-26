<template>
  <div class="sh-auth-page">
    <div class="sh-auth-shell">
      <!-- Brand panel -->
      <aside class="sh-auth-brand">
        <div class="sh-auth-brand-top">
          <img :src="logo" alt="SmartHospital" class="sh-auth-logo" />
          <div class="sh-auth-brand-name">SmartHospital</div>
          <div class="sh-auth-brand-tag">BIOMEDICAL PLATFORM</div>
        </div>

        <div class="sh-auth-brand-copy">
          <div class="sh-auth-brand-heading">Join your hospital's biomedical workspace.</div>
          <p class="sh-auth-brand-text">
            Request an operator account to manage equipment, consumables, and maintenance activity.
          </p>
        </div>

        <div class="sh-auth-brand-foot">
          <span class="sh-dot" style="background: #5eead4;" />
          Secure clinical operations portal
        </div>
      </aside>

      <!-- Form panel -->
      <div class="sh-auth-card">
        <div class="sh-auth-mobile-brand">
          <img :src="logo" alt="SmartHospital" class="sh-auth-logo-sm" />
          <div>
            <div class="sh-auth-mobile-name">SmartHospital</div>
            <div class="sh-auth-mobile-tag">BIOMEDICAL PLATFORM</div>
          </div>
        </div>

        <div class="sh-eyebrow">New account</div>
        <h1 class="sh-title">Create an account</h1>
        <p class="sh-subtitle mb-5">Set up your profile to get started.</p>

        <div class="sh-auth-note mb-5">
          <v-icon icon="mdi-shield-account-outline" size="18" class="mr-2" />
          <span>
            New self-registered accounts are assigned the Operator role.
            Contact your GMAO Manager for other roles.
          </span>
        </div>

        <v-form @submit.prevent="register">
          <v-row dense>
            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-username">Username</label>
              <v-text-field
                id="reg-username"
                v-model="form.nomUtilisateur"
                placeholder="jdoe"
                type="text"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="username"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-email">Email</label>
              <v-text-field
                id="reg-email"
                v-model="form.email"
                placeholder="name@hospital.org"
                type="email"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="email"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-firstname">First name</label>
              <v-text-field
                id="reg-firstname"
                v-model="form.prenom"
                placeholder="Jane"
                type="text"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="given-name"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-lastname">Last name</label>
              <v-text-field
                id="reg-lastname"
                v-model="form.nomFamille"
                placeholder="Doe"
                type="text"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="family-name"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-password">Password</label>
              <v-text-field
                id="reg-password"
                v-model="form.motDePasse"
                placeholder="At least 8 characters"
                type="password"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="new-password"
              />
            </v-col>

            <v-col cols="12" sm="6">
              <label class="sh-auth-label" for="reg-confirm">Confirm password</label>
              <v-text-field
                id="reg-confirm"
                v-model="form.motDePasse_confirmation"
                placeholder="Repeat your password"
                type="password"
                variant="outlined"
                density="comfortable"
                color="primary"
                hide-details="auto"
                required
                autocomplete="new-password"
              />
            </v-col>
          </v-row>

          <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mt-4 mb-4">
            {{ error }}
          </v-alert>

          <v-btn type="submit" color="primary" block size="large" :loading="loading" class="mt-4">
            Register
          </v-btn>
        </v-form>

        <div class="sh-auth-footer">
          <span>Already have an account?</span>
          <router-link to="/login" class="sh-auth-link">Sign in</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

const logo = require('@/assets/images/SmartHospitalLogo.svg')

const router = useRouter()
const store = useStore()
const api = useApi(API_BASE_URL)

const loading = ref(false)
const error = ref('')
const form = reactive({
  nomUtilisateur: '',
  prenom: '',
  nomFamille: '',
  email: '',
  motDePasse: '',
  motDePasse_confirmation: ''
})

function extractErrorMessage(err) {
  const data = err?.response?.data
  if (!data) return 'Unable to contact the server. Please try again.'
  if (typeof data.detail === 'string') return data.detail
  const parts = []
  for (const [key, value] of Object.entries(data)) {
    if (key === 'detail' || key === 'non_field_errors') continue
    const msg = Array.isArray(value) ? value[0] : String(value)
    parts.push(`${key}: ${msg}`)
  }
  if (parts.length) return parts.join(' • ')
  return 'Registration failed. Please check the information entered.'
}

async function register() {
  error.value = ''

  if (form.motDePasse !== form.motDePasse_confirmation) {
    error.value = 'Passwords do not match'
    return
  }
  if (form.motDePasse.length < 8) {
    error.value = 'Password must contain at least 8 characters'
    return
  }

  loading.value = true
  try {
    const response = await api.post('utilisateurs/register/', { ...form })
    store.commit('setUser', response.utilisateur)
    store.commit('setToken', response.token)
    localStorage.setItem('token', response.token)
    router.push('/')
  } catch (err) {
    error.value = extractErrorMessage(err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.sh-auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px 20px;
  background:
    radial-gradient(circle at 12% 18%, rgba(13, 148, 136, 0.10), transparent 36%),
    radial-gradient(circle at 88% 82%, rgba(6, 182, 212, 0.10), transparent 40%),
    var(--sh-canvas);
}

.sh-auth-shell {
  width: 100%;
  max-width: 1000px;
  display: grid;
  grid-template-columns: 0.85fr 1.15fr;
  background: var(--sh-surface);
  border: 1px solid var(--sh-border);
  border-radius: 16px;
  box-shadow: var(--sh-shadow-md);
  overflow: hidden;
}

.sh-auth-brand {
  background: linear-gradient(155deg, var(--sh-navy) 0%, var(--sh-navy-soft) 55%, #0d5c63 100%);
  color: #e2e8f0;
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
}

.sh-auth-brand::after {
  content: '';
  position: absolute;
  width: 260px;
  height: 260px;
  right: -110px;
  bottom: -110px;
  border-radius: 50%;
  border: 1px solid rgba(94, 234, 212, 0.18);
  box-shadow: 0 0 0 36px rgba(94, 234, 212, 0.04);
  pointer-events: none;
}

.sh-auth-brand-top { position: relative; z-index: 1; }
.sh-auth-logo { width: 52px; height: 52px; display: block; margin-bottom: 18px; }
.sh-auth-brand-name { font-size: 1.25rem; font-weight: 700; letter-spacing: -0.02em; color: #fff; }
.sh-auth-brand-tag {
  font-size: 0.62rem; font-weight: 700; letter-spacing: 0.14em;
  color: #5eead4; margin-top: 6px;
}

.sh-auth-brand-copy { position: relative; z-index: 1; margin: 32px 0; }
.sh-auth-brand-heading {
  font-size: 1.45rem; font-weight: 700; line-height: 1.3;
  letter-spacing: -0.02em; color: #f8fafc; margin-bottom: 12px;
}
.sh-auth-brand-text { font-size: 0.875rem; line-height: 1.6; color: rgba(203, 213, 225, 0.82); margin: 0; }
.sh-auth-brand-foot {
  position: relative; z-index: 1;
  display: flex; align-items: center; gap: 8px;
  font-size: 0.75rem; color: rgba(203, 213, 225, 0.7);
}

.sh-auth-card { padding: 40px 44px; display: flex; flex-direction: column; justify-content: center; }
.sh-auth-mobile-brand { display: none; }
.sh-auth-note {
  display: flex; align-items: flex-start;
  padding: 12px 14px;
  border-radius: var(--sh-radius-sm);
  background: var(--sh-primary-soft);
  border: 1px solid rgba(13, 148, 136, 0.18);
  color: var(--sh-text-muted);
  font-size: 0.8rem;
  line-height: 1.5;
}
.sh-auth-note :deep(.v-icon) { color: var(--sh-primary); flex: none; margin-top: 1px; }
.sh-auth-label {
  display: block; font-size: 0.8rem; font-weight: 600;
  color: var(--sh-text); margin-bottom: 6px;
}
.sh-auth-footer {
  margin-top: 24px; padding-top: 20px;
  border-top: 1px solid var(--sh-border);
  display: flex; align-items: center; justify-content: center; gap: 6px;
  font-size: 0.85rem; color: var(--sh-text-muted);
}
.sh-auth-link { color: var(--sh-primary); font-weight: 600; text-decoration: none; }
.sh-auth-link:hover { text-decoration: underline; color: var(--sh-primary-dark); }

@media (max-width: 959px) {
  .sh-auth-shell { max-width: 540px; grid-template-columns: 1fr; }
  .sh-auth-brand { display: none; }
  .sh-auth-card { padding: 32px 28px; }
  .sh-auth-mobile-brand {
    display: flex; align-items: center; gap: 12px;
    margin-bottom: 26px; padding-bottom: 20px;
    border-bottom: 1px solid var(--sh-border);
  }
  .sh-auth-logo-sm { width: 38px; height: 38px; }
  .sh-auth-mobile-name { font-size: 1rem; font-weight: 700; letter-spacing: -0.02em; color: var(--sh-text); }
  .sh-auth-mobile-tag { font-size: 0.58rem; font-weight: 700; letter-spacing: 0.12em; color: var(--sh-primary); margin-top: 3px; }
}
</style>
