<template>
  <div>
    <!-- Top application bar -->
    <v-app-bar app :color="isDarkTheme ? 'surface' : 'white'" elevation="0" class="sh-topbar">
      <v-app-bar-nav-icon class="d-flex d-md-none" @click="drawer = !drawer" />
      <div class="sh-topbar-brand d-flex d-md-none align-center gap-2">
        <img :src="logo" alt="SmartHospital" width="28" height="28" />
        <span class="font-weight-bold">SmartHospital</span>
      </div>

      <v-spacer />

      <!-- Global search trigger -->
      <v-btn variant="outlined" size="small" class="sh-search-trigger mr-2 d-none d-sm-flex"
        @click="searchOpen = true">
        <v-icon icon="mdi-magnify" size="16" class="mr-2" />
        <span class="sh-search-placeholder">Search equipment, pages…</span>
        <kbd class="sh-kbd ml-4">⌘K</kbd>
      </v-btn>
      <v-btn icon variant="text" size="small" class="d-flex d-sm-none" @click="searchOpen = true">
        <v-icon icon="mdi-magnify" />
      </v-btn>

      <!-- Notifications -->
      <v-menu location="bottom end" :close-on-content-click="false" offset="8">
        <template #activator="{ props }">
          <v-btn icon variant="text" size="small" v-bind="props" class="mr-1" title="Notifications" @click="loadNotifications">
            <v-badge v-if="notifications.length" :content="notifications.length" color="error" dot>
              <v-icon icon="mdi-bell-outline" />
            </v-badge>
            <v-icon v-else icon="mdi-bell-outline" />
          </v-btn>
        </template>
        <v-card width="340" class="sh-notif-card">
          <div class="d-flex align-center justify-space-between pa-4 pb-2">
            <span class="sh-section-title">Notifications</span>
            <span class="text-caption text-medium-emphasis">{{ notifications.length }} alert(s)</span>
          </div>
          <v-divider />
          <v-list v-if="notifications.length" density="compact" class="py-1">
            <v-list-item v-for="(n, i) in notifications" :key="i" :to="n.to" @click="drawer = false">
              <template #prepend>
                <v-icon :icon="n.icon" :color="n.color" size="18" />
              </template>
              <v-list-item-title class="text-body-2 font-weight-medium">{{ n.title }}</v-list-item-title>
              <v-list-item-subtitle class="text-caption">{{ n.subtitle }}</v-list-item-subtitle>
            </v-list-item>
          </v-list>
          <div v-else class="sh-empty py-6">
            <v-icon icon="mdi-bell-off-outline" size="26" color="success" />
            <div class="text-body-2">No active alerts</div>
          </div>
        </v-card>
      </v-menu>

      <!-- Theme toggle -->
      <v-btn icon variant="text" size="small" :title="themeToggleLabel" @click="toggleTheme">
        <v-icon :icon="themeToggleIcon" />
      </v-btn>

      <!-- User menu -->
      <v-menu location="bottom end" offset="8">
        <template #activator="{ props }">
          <v-btn v-bind="props" variant="text" class="sh-user-menu ml-1 pa-1" style="min-width: auto">
            <v-avatar size="32" color="primary">
              <v-img v-if="userPhotoUrl" :src="userPhotoUrl" cover />
              <span v-else class="text-white text-caption font-weight-bold">{{ userInitials }}</span>
            </v-avatar>
            <div class="text-left ml-2 d-none d-lg-block">
              <div class="text-caption font-weight-semibold" style="line-height:1.2">{{ user.name }}</div>
              <div class="text-caption text-medium-emphasis" style="font-size:0.68rem">{{ user.role }}</div>
            </div>
            <v-icon icon="mdi-chevron-down" size="16" class="ml-1 d-none d-lg-block" />
          </v-btn>
        </template>
        <v-card width="220" class="py-1">
          <v-list density="compact">
            <v-list-item :to="{ name: 'UserDetail', params: { id: user.id } }" prepend-icon="mdi-account-outline"
              title="My Profile" v-if="user.id" />
            <v-list-item :to="{ name: 'Settings' }" prepend-icon="mdi-cog-outline" title="Settings" />
            <v-divider class="my-1" />
            <v-list-item prepend-icon="mdi-logout" title="Sign out" @click="logout" />
          </v-list>
        </v-card>
      </v-menu>
    </v-app-bar>

    <!-- Mobile navigation drawer -->
    <v-navigation-drawer v-model="drawer" temporary app width="280" class="sh-mobile-drawer">
      <div class="sh-mobile-brand">
        <img :src="logo" alt="SmartHospital" width="36" height="36" />
        <div>
          <div class="font-weight-bold">SmartHospital</div>
          <div class="text-caption text-medium-emphasis">Biomedical Platform</div>
        </div>
      </div>
      <v-divider />
      <div class="pa-3">
        <div v-for="section in sections" :key="section.title" class="mb-4">
          <div class="sh-nav-section-title px-2 mb-1">{{ section.title }}</div>
          <v-list-item v-for="item in section.items" :key="item.name" :to="{ name: item.name }"
            @click="drawer = false" class="sh-nav-item" :class="{ 'sh-nav-item--active': isActive(item.name) }">
            <template #prepend><v-icon :icon="item.icon" size="20" class="mr-2" /></template>
            <v-list-item-title>{{ item.title }}</v-list-item-title>
          </v-list-item>
        </div>
      </div>
    </v-navigation-drawer>

    <!-- Global command palette -->
    <v-dialog v-model="searchOpen" max-width="620" transition="dialog-top-transition">
      <v-card class="sh-command-card">
        <div class="d-flex align-center px-4 py-3">
          <v-icon icon="mdi-magnify" color="primary" class="mr-3" />
          <input v-model="searchQuery" class="sh-command-input" placeholder="Search pages or equipment…"
            autofocus @keydown.esc="searchOpen = false" />
          <v-btn icon="mdi-close" size="small" variant="text" @click="searchOpen = false" />
        </div>
        <v-divider />
        <div class="sh-command-body">
          <div v-if="searchQuery.trim().length < 2" class="pa-4">
            <div class="sh-eyebrow mb-2">Quick navigation</div>
            <v-list density="compact" class="pa-0">
              <v-list-item v-for="item in quickItems" :key="item.name" :to="{ name: item.name }"
                @click="closeSearch" :prepend-icon="item.icon" :title="item.title" />
            </v-list>
          </div>
          <template v-else>
            <div v-if="matchedPages.length" class="pa-3 pb-1">
              <div class="sh-eyebrow mb-1">Pages</div>
              <v-list density="compact" class="pa-0">
                <v-list-item v-for="item in matchedPages" :key="item.name" :to="{ name: item.name }"
                  @click="closeSearch" :prepend-icon="item.icon" :title="item.title" />
              </v-list>
            </div>
            <div class="pa-3 pt-1">
              <div class="sh-eyebrow mb-1">Equipment</div>
              <v-progress-linear v-if="searching" indeterminate color="primary" height="2" />
              <v-list v-if="equipmentResults.length" density="compact" class="pa-0">
                <v-list-item v-for="eq in equipmentResults" :key="eq.id"
                  :to="{ name: 'EquipmentDetail', params: { id: eq.id } }" @click="closeSearch"
                  prepend-icon="mdi-medical-bag" :title="eq.designation"
                  :subtitle="[eq.reference, eq.lieu?.nomLieu].filter(Boolean).join(' · ')" />
              </v-list>
              <div v-else-if="!searching" class="text-caption text-medium-emphasis pa-2">No matching equipment</div>
            </div>
          </template>
        </div>
      </v-card>
    </v-dialog>
  </div>
</template>

<script>
import vuetify from '@/plugins/vuetify'
import { toggleTheme } from '@/utils/theme'
import { BASE_URL, MEDIA_BASE_URL } from '@/utils/constants'
import { flatNavigation } from '@/utils/navigation'
import { useApi } from '@/composables/useApi'

export default {
  name: 'TopBar',
  setup() {
    const api = useApi()
    return { api }
  },
  data() {
    return {
      drawer: false,
      logo: require('@/assets/images/SmartHospitalLogo.svg'),
      searchOpen: false,
      searchQuery: '',
      searching: false,
      equipmentResults: [],
      notifications: [],
    }
  },
  computed: {
    sections() {
      return this.$store.getters.hasPermission
        ? flatNavigation((p) => this.$store.getters.hasPermission(p))
        : []
    },
    quickItems() {
      return this.sections.filter((i) => ['Dashboard', 'EquipmentList', 'InterventionList', 'AiAssistant', 'QrScan', 'PredictiveMaintenance'].includes(i.name))
    },
    matchedPages() {
      const q = this.searchQuery.trim().toLowerCase()
      return q ? this.sections.filter((i) => i.title.toLowerCase().includes(q)) : []
    },
    isDarkTheme() { return vuetify.theme.global.current.value.dark },
    themeToggleIcon() { return this.isDarkTheme ? 'mdi-weather-sunny' : 'mdi-weather-night' },
    themeToggleLabel() { return this.isDarkTheme ? 'Enable light mode' : 'Enable dark mode' },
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
  watch: {
    searchQuery(val) {
      if (val.trim().length < 2) { this.equipmentResults = []; return }
      clearTimeout(this._searchTimer)
      this._searchTimer = setTimeout(() => this.searchEquipment(), 250)
    },
  },
  mounted() {
    this._onKey = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault()
        this.searchOpen = true
      }
    }
    window.addEventListener('keydown', this._onKey)
    this.loadNotifications()
  },
  beforeUnmount() {
    window.removeEventListener('keydown', this._onKey)
    clearTimeout(this._searchTimer)
  },
  methods: {
    isActive(name) { return this.$route.name === name },
    closeSearch() { this.searchOpen = false; this.searchQuery = ''; this.equipmentResults = [] },
    async searchEquipment() {
      this.searching = true
      try {
        const res = await this.api.get('equipements/', { search: this.searchQuery.trim() })
        this.equipmentResults = (Array.isArray(res) ? res : res.results || []).slice(0, 8)
      } catch { this.equipmentResults = [] }
      finally { this.searching = false }
    },
    async loadNotifications() {
      const items = []
      try {
        if (this.$store.getters.hasPermission('eq:viewList')) {
          const cal = await this.api.get('smart-hospital/calibration/due/')
          for (const c of (cal.results || []).slice(0, 4)) {
            items.push({
              title: `${c.status === 'overdue' ? 'Calibration overdue' : 'Calibration due'}: ${c.designation}`,
              subtitle: c.next_calibration_date || '',
              icon: 'mdi-certificate-outline',
              color: c.status === 'overdue' ? 'error' : 'warning',
              to: `/EquipmentDetail/${c.equipment_id}`,
            })
          }
        }
        if (this.$store.getters.hasPermission('sh:prediction.view')) {
          const pred = await this.api.get('smart-hospital/predictions/overview/')
          for (const h of (pred.high_risk_equipment || []).slice(0, 3)) {
            items.push({
              title: `${h.risk_level} risk: ${h.designation}`,
              subtitle: `Score ${h.risk_score}/100 · ${h.failure_count} failures`,
              icon: 'mdi-alert-octagon-outline',
              color: 'error',
              to: h.profile_url,
            })
          }
        }
      } catch { /* notifications are best-effort */ }
      this.notifications = items.slice(0, 8)
    },
    logout() {
      this.$store.dispatch('logout')
      this.$router.push('/login')
    },
  },
}
</script>

<style scoped>
.sh-topbar { border-bottom: 1px solid var(--sh-border) !important; height: 64px !important; }
.sh-topbar-brand { font-size: 0.95rem; }
.sh-search-trigger {
  height: 34px !important; min-width: 260px !important; justify-content: flex-start !important;
  border-color: var(--sh-border) !important; color: var(--sh-text-muted) !important;
  font-weight: 500 !important; font-size: 0.82rem !important;
}
.sh-search-placeholder { flex: 1; text-align: left; }
.sh-kbd {
  font-family: var(--sh-font); font-size: 0.68rem; padding: 2px 5px;
  border: 1px solid var(--sh-border); border-radius: 4px; color: var(--sh-text-subtle);
}
.sh-user-menu { border-radius: 8px !important; }
.sh-notif-card { border-radius: 12px !important; }
.sh-command-card { border-radius: 12px !important; overflow: hidden; }
.sh-command-input {
  flex: 1; border: none; outline: none; background: transparent;
  color: var(--sh-text); font-family: var(--sh-font); font-size: 0.95rem;
}
.sh-command-body { max-height: 420px; overflow-y: auto; }
.sh-mobile-drawer { background: var(--sh-navy) !important; }
.sh-mobile-brand { display: flex; align-items: center; gap: 12px; padding: 18px; color: #fff; }
.sh-nav-section-title {
  font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.11em; color: rgba(148, 163, 184, 0.8);
}
.sh-nav-item { border-radius: 8px !important; color: #cbd5e1 !important; min-height: 40px !important; }
.sh-nav-item--active { background: rgba(45, 212, 191, 0.14) !important; color: #5eead4 !important; }
</style>
