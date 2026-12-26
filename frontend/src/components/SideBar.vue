<template>
  <v-navigation-drawer app permanent :width="isMini ? 76 : 264" class="sh-sidebar" @mouseenter="isHovered = true"
    @mouseleave="isHovered = false">
    <!-- Brand -->
    <div class="sh-brand" @click="$router.push({ name: 'Dashboard' })">
      <img :src="logo" alt="SmartHospital" class="sh-brand-logo" />
      <div v-if="!isMini" class="sh-brand-copy">
        <div class="sh-brand-name">SmartHospital</div>
        <div class="sh-brand-tag">BIOMEDICAL PLATFORM</div>
      </div>
    </div>

    <div class="sh-sidebar-rule" />

    <!-- Sectioned navigation -->
    <div class="sh-nav-scroll">
      <div v-for="section in sections" :key="section.title" class="sh-nav-section">
        <div v-if="!isMini" class="sh-nav-section-title">{{ section.title }}</div>
        <div v-else class="sh-nav-section-mini-rule" />

        <v-list-item v-for="item in section.items" :key="item.name"
          :to="{ name: item.name }"
          :title="!isMini ? item.title : undefined"
          class="sh-nav-item"
          :class="{ 'sh-nav-item--active': isActive(item.name) }">
          <template #prepend>
            <v-icon :icon="item.icon" size="20" class="sh-nav-icon" />
          </template>
          <template v-if="!isMini" #append>
            <span v-if="item.chip" class="sh-nav-chip">{{ item.chip }}</span>
          </template>
        </v-list-item>
      </div>
    </div>

    <!-- Footer -->
    <template #append>
      <div class="sh-sidebar-rule" />
      <div class="sh-sidebar-footer">
        <v-btn variant="text" block class="sh-collapse-btn" @click="toggleMini">
          <v-icon :icon="isMini ? 'mdi-chevron-right' : 'mdi-chevron-left'" size="18" />
          <span v-if="!isMini" class="ml-2">Collapse</span>
        </v-btn>

        <div class="sh-sidebar-user" @click="goToMyUserDetail">
          <v-avatar size="34" class="sh-user-avatar">
            <v-img v-if="userPhotoUrl" :src="userPhotoUrl" cover />
            <span v-else class="sh-user-initials">{{ userInitials }}</span>
          </v-avatar>
          <div v-if="!isMini" class="sh-user-copy">
            <div class="sh-user-name">{{ user.name }}</div>
            <div class="sh-user-role">{{ user.role }}</div>
          </div>
        </div>

        <v-btn variant="text" block class="sh-logout-btn" @click="showLogoutConfirm = true">
          <v-icon icon="mdi-logout" size="18" />
          <span v-if="!isMini" class="ml-2">Sign out</span>
        </v-btn>
      </div>
    </template>
  </v-navigation-drawer>

  <ConfirmationModal v-model="showLogoutConfirm" type="warning" title="Sign out"
    message="Are you sure you want to sign out?" confirm-text="Sign out" cancel-text="Cancel"
    confirm-icon="mdi-logout" @confirm="confirmLogout" />

  <!-- Credits dialog (upstream GIMAO attribution preserved) -->
  <v-dialog v-model="showAuthorsDialog" max-width="620" scrollable>
    <v-card class="sh-authors-card">
      <div class="sh-authors-header">
        <img :src="logo" alt="SmartHospital" class="sh-authors-logo" />
        <div class="text-h6 font-weight-bold text-white mt-3">SmartHospital</div>
        <div class="text-caption text-white-70">AI-Powered Biomedical Equipment Management</div>
      </div>
      <v-card-text class="pa-6">
        <div class="text-overline text-medium-emphasis text-center">Original GIMAO contributors</div>
        <v-divider class="my-4" />
        <v-row dense>
          <v-col v-for="(author, index) in authors" :key="index" cols="12" sm="6">
            <div class="d-flex align-center gap-3 py-1">
              <v-avatar :color="authorColor(index)" size="34">
                <span class="text-white text-caption font-weight-bold">{{ authorInitials(author.nom) }}</span>
              </v-avatar>
              <div>
                <div class="text-body-2 font-weight-medium">{{ author.nom }}</div>
                <div class="text-caption text-medium-emphasis">{{ author.affiliation }}</div>
              </div>
            </div>
          </v-col>
        </v-row>
        <div class="text-center mt-4">
          <a :href="sourceCodeUrl" target="_blank" rel="noopener" class="text-caption">Upstream project repository</a>
        </div>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>

<script>
import ConfirmationModal from '@/components/common/ConfirmationModal.vue'
import { BASE_URL, MEDIA_BASE_URL } from '@/utils/constants'
import { visibleNavigationSections } from '@/utils/navigation'
import api from '@/composables/http'

export default {
  name: 'Sidebar',
  components: { ConfirmationModal },
  data() {
    return {
      logo: require('@/assets/images/SmartHospitalLogo.svg'),
      isMini: false,
      isHovered: false,
      showLogoutConfirm: false,
      showAuthorsDialog: false,
      sourceCodeUrl: 'https://github.com/Aminata11052000/GIMAO',
      authors: [
        { nom: 'Iban ARANDIA', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Eneko ARBELBIDE', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Aminata BA', affiliation: 'SIGLIS-UPPA' },
        { nom: 'François BARLIC', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Gabriel BELTZER', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Andoni BERHO', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Maxime BOURCIEZ', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Rafael DUCASSE', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Rafael MASSON', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Alexandre PICOULET-SONDER', affiliation: 'IUT de Bayonne-UPPA' },
        { nom: 'Juan David RODRIGUEZ SINCLAIR', affiliation: 'IUT de Bayonne-UPPA' },
      ],
    }
  },
  computed: {
    sections() {
      return visibleNavigationSections((p) => this.$store.getters.hasPermission(p))
    },
    user() {
      const u = this.$store.getters.currentUser || JSON.parse(localStorage.getItem('user') || 'null') || {}
      return {
        id: u.id,
        name: `${u.prenom || ''} ${u.nomFamille || ''}`.trim() || 'User',
        role: u.role?.nomRole || 'User',
        photoProfil: u.photoProfil || null,
      }
    },
    userPhotoUrl() {
      return this.user.photoProfil ? `${BASE_URL}${MEDIA_BASE_URL}${this.user.photoProfil}` : null
    },
    userInitials() {
      return this.user.name.split(' ').map((w) => w[0]).join('').toUpperCase().slice(0, 2)
    },
  },
  methods: {
    isActive(name) { return this.$route.name === name },
    toggleMini() { this.isMini = !this.isMini },
    goToMyUserDetail() {
      if (this.user.id) this.$router.push({ name: 'UserDetail', params: { id: this.user.id } })
    },
    async confirmLogout() {
      try { await api.post('utilisateurs/logout/') } catch { /* local logout still proceeds */ }
      this.$store.dispatch('logout')
      window.location.href = '/login'
    },
    authorInitials(name) {
      return name.split(' ').map((w) => w[0]).join('').slice(0, 2).toUpperCase()
    },
    authorColor(index) {
      return ['#0d9488', '#0284c7', '#2563eb', '#0f766e', '#0891b2', '#4f46e5', '#14b8a6', '#0369a1', '#059669', '#0e7490', '#1d4ed8'][index % 11]
    },
  },
}
</script>

<style scoped>
.sh-sidebar {
  background: var(--sh-navy) !important;
  border-right: 1px solid rgba(255, 255, 255, 0.07) !important;
  color: #e2e8f0;
  display: flex;
  flex-direction: column;
}
.sh-brand {
  display: flex; align-items: center; gap: 12px; padding: 20px 18px 16px;
  cursor: pointer; min-height: 76px;
}
.sh-brand-logo { width: 38px; height: 38px; flex: none; }
.sh-brand-name { font-size: 1.05rem; font-weight: 700; letter-spacing: -0.02em; color: #fff; line-height: 1.15; }
.sh-brand-tag { font-size: 0.6rem; font-weight: 700; letter-spacing: 0.12em; color: #5eead4; margin-top: 4px; }
.sh-sidebar-rule { height: 1px; background: rgba(255, 255, 255, 0.08); margin: 0 14px; }
.sh-nav-scroll { overflow-y: auto; overflow-x: hidden; flex: 1; padding: 12px 10px; }
.sh-nav-section { margin-bottom: 18px; }
.sh-nav-section-title {
  font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.11em; color: rgba(148, 163, 184, 0.75);
  padding: 0 12px 8px;
}
.sh-nav-section-mini-rule { height: 1px; background: rgba(255, 255, 255, 0.08); margin: 8px 14px; }
.sh-nav-item {
  min-height: 40px !important; margin: 2px 0 !important; padding: 0 12px !important;
  border-radius: 8px !important; color: #cbd5e1 !important;
  transition: background-color 140ms ease, color 140ms ease;
}
.sh-nav-item :deep(.v-list-item-title) { font-size: 0.83rem !important; font-weight: 500; }
.sh-nav-icon { color: #94a3b8 !important; transition: color 140ms ease; }
.sh-nav-item:hover { background: rgba(255, 255, 255, 0.06) !important; color: #fff !important; }
.sh-nav-item:hover .sh-nav-icon { color: #5eead4 !important; }
.sh-nav-item--active {
  background: rgba(45, 212, 191, 0.14) !important;
  color: #5eead4 !important;
  box-shadow: inset 3px 0 0 #2dd4bf;
}
.sh-nav-item--active .sh-nav-icon, .sh-nav-item--active :deep(.v-list-item-title) { color: #5eead4 !important; }
.sh-nav-chip {
  font-size: 0.6rem; font-weight: 700; letter-spacing: 0.06em;
  background: rgba(45, 212, 191, 0.16); color: #5eead4;
  padding: 2px 6px; border-radius: 4px;
}
.sh-sidebar-footer { padding: 10px 12px 14px; }
.sh-collapse-btn, .sh-logout-btn {
  color: rgba(203, 213, 225, 0.8) !important; min-height: 36px !important;
  justify-content: flex-start !important; font-size: 0.8rem !important;
}
.sh-collapse-btn:hover, .sh-logout-btn:hover { color: #fff !important; background: rgba(255, 255, 255, 0.06) !important; }
.sh-sidebar-user {
  display: flex; align-items: center; gap: 10px; padding: 10px 8px;
  border-radius: 8px; cursor: pointer; margin: 4px 0;
}
.sh-sidebar-user:hover { background: rgba(255, 255, 255, 0.06); }
.sh-user-avatar { background: rgba(45, 212, 191, 0.2) !important; }
.sh-user-initials { color: #5eead4; font-weight: 700; font-size: 0.8rem; }
.sh-user-name { font-size: 0.82rem; font-weight: 600; color: #f1f5f9; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 150px; }
.sh-user-role { font-size: 0.7rem; color: #94a3b8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 150px; }
.sh-authors-header {
  background: linear-gradient(135deg, #0b1f3a 0%, #0d9488 100%);
  padding: 28px 24px; text-align: center;
}
.sh-authors-logo { width: 64px; height: 64px; }
.text-white-70 { color: rgba(255, 255, 255, 0.8) !important; }
</style>
