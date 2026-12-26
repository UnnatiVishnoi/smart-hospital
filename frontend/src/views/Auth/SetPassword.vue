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
          <div class="sh-auth-brand-heading">One last step to secure your account.</div>
          <p class="sh-auth-brand-text">
            Create a strong password to protect access to biomedical assets and patient-care workflows.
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

        <div class="sh-eyebrow">Account setup</div>
        <h1 class="sh-title">Set your password</h1>
        <p class="sh-subtitle mb-6">Choose a password with at least 8 characters.</p>

        <v-alert type="info" variant="tonal" density="compact" class="mb-5">
          Welcome <strong>{{ username }}</strong>, please set your password.
        </v-alert>

        <v-form @submit.prevent="setPassword">
          <div class="sh-auth-field">
            <label class="sh-auth-label" for="set-new-password">New password</label>
            <v-text-field
              id="set-new-password"
              v-model="nouveau_motDePasse"
              placeholder="At least 8 characters"
              type="password"
              variant="outlined"
              density="comfortable"
              color="primary"
              hide-details="auto"
              autocomplete="new-password"
              required
            />
          </div>

          <div class="sh-auth-field">
            <label class="sh-auth-label" for="set-confirm-password">Confirm password</label>
            <v-text-field
              id="set-confirm-password"
              v-model="confirmation"
              placeholder="Repeat your password"
              type="password"
              variant="outlined"
              density="comfortable"
              color="primary"
              hide-details="auto"
              autocomplete="new-password"
              required
            />
          </div>

          <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">
            {{ error }}
          </v-alert>

          <v-btn type="submit" color="primary" block size="large" :loading="loading" class="mt-2">
            Confirm
          </v-btn>
        </v-form>

        <div class="sh-auth-footer">
          <router-link to="/login" class="sh-auth-link">Back to sign in</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL } from '@/utils/constants'

export default {
  name: 'SetPassword',
  
  data() {
    return {
      logo: require('@/assets/images/SmartHospitalLogo.svg'),
      username: this.$route.query.username || '',
      nouveau_motDePasse: '',
      confirmation: '',
      error: '',
      loading: false,
      api: useApi(API_BASE_URL)
    }
  },

  methods: {
    async setPassword() {
      this.error = ''

      if (!this.nouveau_motDePasse) {
        this.error = 'Password is required'
        return
      }

      if (this.nouveau_motDePasse !== this.confirmation) {
        this.error = 'Passwords do not match'
        return
      }

      if (this.nouveau_motDePasse.length < 8) {
        this.error = 'Password must be at least 8 characters long'
        return
      }

      this.loading = true

      try {
        const response = await this.api.post('utilisateurs/definir_mot_de_passe/', {
          nomUtilisateur: this.username,
          nouveau_motDePasse: this.nouveau_motDePasse,
          nouveau_motDePasse_confirmation: this.confirmation
        })

        // Stocker l'utilisateur et rediriger
        this.$store.commit('setUser', response.utilisateur)
        this.$store.commit('setToken', response.token)
        this.$router.push('/')

      } catch (err) {
        if (err.response?.detail) {
          this.error = err.response.detail
        } else {
          this.error = 'Error setting password'
        }
      } finally {
        this.loading = false
      }
    }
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
  max-width: 920px;
  display: grid;
  grid-template-columns: 0.9fr 1.1fr;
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

.sh-auth-card { padding: 44px 48px; display: flex; flex-direction: column; justify-content: center; }
.sh-auth-mobile-brand { display: none; }
.sh-auth-field { margin-bottom: 18px; }
.sh-auth-label {
  display: block; font-size: 0.8rem; font-weight: 600;
  color: var(--sh-text); margin-bottom: 6px;
}
.sh-auth-footer {
  margin-top: 24px; padding-top: 20px;
  border-top: 1px solid var(--sh-border);
  text-align: center;
}
.sh-auth-link { color: var(--sh-primary); font-weight: 600; text-decoration: none; }
.sh-auth-link:hover { text-decoration: underline; color: var(--sh-primary-dark); }

@media (max-width: 959px) {
  .sh-auth-shell { max-width: 480px; grid-template-columns: 1fr; }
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
