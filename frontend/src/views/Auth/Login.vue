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
          <div class="sh-auth-brand-heading">Connected care starts with reliable equipment.</div>
          <p class="sh-auth-brand-text">
            One workspace for biomedical inventory, maintenance, and stock control across your facility.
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

        <div class="sh-eyebrow">Account access</div>
        <h1 class="sh-title">Sign in</h1>
        <p class="sh-subtitle mb-6">Enter your credentials to access the SmartHospital workspace.</p>

        <v-alert v-if="message" type="warning" variant="tonal" density="compact" class="mb-4">
          {{ message }}
        </v-alert>

        <v-form @submit.prevent="login">
          <div class="sh-auth-field">
            <label class="sh-auth-label" for="login-username">Username</label>
            <v-text-field
              id="login-username"
              v-model="nomUtilisateur"
              placeholder="Enter your username"
              type="text"
              variant="outlined"
              density="comfortable"
              color="primary"
              hide-details="auto"
              required
              autocomplete="username"
            />
          </div>

          <div v-if="showPasswordField" class="sh-auth-field">
            <label class="sh-auth-label" for="login-password">Password</label>
            <v-text-field
              id="login-password"
              ref="passwordFieldRef"
              v-model="motDePasse"
              placeholder="Enter your password"
              type="password"
              variant="outlined"
              density="comfortable"
              color="primary"
              hide-details="auto"
              required
              autocomplete="current-password"
            />
          </div>

          <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-4">
            {{ error }}
          </v-alert>

          <v-btn type="submit" color="primary" block size="large" :loading="loading" class="sh-auth-submit">
            Sign In
          </v-btn>
        </v-form>

        <div class="sh-auth-footer">
          <span>Need an account?</span>
          <router-link to="/register" class="sh-auth-link">
            Register
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useStore } from "vuex";
import { useApi } from "@/composables/useApi";
import { API_BASE_URL } from "@/utils/constants";

const logo = require("@/assets/images/SmartHospitalLogo.svg");

const router = useRouter();
const store = useStore();
const route = useRoute();
const api = useApi(API_BASE_URL);

const showPasswordField = ref(false);

const nomUtilisateur = ref("");
const motDePasse = ref("");
const error = ref("");
const loading = ref(false);
const passwordFieldRef = ref(null);

const message = ref(history.state?.message || null);

const focusPasswordField = async () => {
  await nextTick();
  const input = passwordFieldRef.value?.$el?.querySelector('input');
  input?.focus();
};

const login = async () => {
  error.value = "";
  loading.value = true;
  message.value = null;

  if (showPasswordField.value) {
    await loginWithPassword();
  } else {
    // Vérifier l'existence de l'utilisateur
    await checkUserExistence();
  }
};

const loginWithPassword = async () => {
  try {
    const response = await api.post("utilisateurs/login/", {
      nomUtilisateur: nomUtilisateur.value,
      motDePasse: motDePasse.value,
    });

    // Si besoin de définir le mot de passe
    if (response.besoinDefinirMotDePasse) {
      router.push({
        name: "SetPassword",
        query: { username: nomUtilisateur.value },
      });
      return;
    }

    // Connexion réussie
    store.commit("setUser", response.utilisateur);
    store.commit("setToken", response.token);

    localStorage.setItem("token", response.token);

    router.push("/");
  } catch (err) {
    if (err.response?.detail) {
      error.value = err.response.detail;
    } else {
      error.value = "Incorrect password";
    }
  } finally {
    loading.value = false;
  }
};

const checkUserExistence = async () => {
  try {
    const response = await api.post("utilisateurs/exists/", {
      nomUtilisateur: nomUtilisateur.value,
    });

    if (response.existe) {
      showPasswordField.value = true;
      loading.value = false;
      await focusPasswordField();
    } else {
      if (response.message && response.message.length > 0) {
        error.value = response.message;
        loading.value = false;
      } else {
        router.push({
          name: "SetPassword",
          query: { username: nomUtilisateur.value },
        });
      }
    }
  } catch (err) {
    error.value = "Sign-in error";
    loading.value = false;
  }
};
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
.sh-auth-submit { margin-top: 6px; }
.sh-auth-footer {
  margin-top: 24px; padding-top: 20px;
  border-top: 1px solid var(--sh-border);
  display: flex; align-items: center; justify-content: center; gap: 6px;
  font-size: 0.85rem; color: var(--sh-text-muted);
}
.sh-auth-link {
  color: var(--sh-primary); font-weight: 600; text-decoration: none;
}
.sh-auth-link:hover { text-decoration: underline; color: var(--sh-primary-dark); }

@media (max-width: 959px) {
  .sh-auth-shell { max-width: 480px; grid-template-columns: 1fr; }
  .sh-auth-brand { display: none; }
  .sh-auth-card { padding: 32px 28px; }
  .sh-auth-mobile-brand {
    display: flex; align-items: center; gap: 12px;
    margin-bottom: 28px; padding-bottom: 20px;
    border-bottom: 1px solid var(--sh-border);
  }
  .sh-auth-logo-sm { width: 38px; height: 38px; }
  .sh-auth-mobile-name { font-size: 1rem; font-weight: 700; letter-spacing: -0.02em; color: var(--sh-text); }
  .sh-auth-mobile-tag { font-size: 0.58rem; font-weight: 700; letter-spacing: 0.12em; color: var(--sh-primary); margin-top: 3px; }
}
</style>
