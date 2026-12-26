<template>
  <v-app>
    <template v-if="!isPublicPage && userHasMenu && !isNoticePage">
      <Sidebar v-if="!isMobile" />
      <TopBar />
    </template>

    <v-main class="sh-main">
      <Breadcrumb v-if="!isPublicPage && !isNoticePage" />
      <router-view />
    </v-main>

    <v-btn
      v-if="!isPublicPage"
      :style="{ position: 'fixed', bottom: '20px', right: '20px', zIndex: 1200 }"
      color="primary"
      icon="mdi-help"
      size="small"
      elevation="4"
      aria-label="Open user guides"
      @click="goToNotices"
    />
  </v-app>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useStore } from 'vuex'
import { useRoute, useRouter } from 'vue-router'

import Sidebar from '@/components/SideBar.vue'
import TopBar from '@/components/TopBar.vue'
import Breadcrumb from '@/components/Breadcrumb.vue'

const store = useStore()
const route = useRoute()
const router = useRouter()

const isMobile = ref(false)
const checkIfMobile = () => { isMobile.value = window.innerWidth < 960 }

const userHasMenu = computed(() =>
  store.getters.hasPermission('menu:view') || store.getters.hasPermission('menu:dataManagement')
)
const isPublicPage = computed(() => route.meta?.public === true)
const isNoticePage = computed(() => route.name === 'Notice')
const goToNotices = () => router.push('/Notice')

onMounted(() => {
  store.dispatch('initAuth')
  checkIfMobile()
  window.addEventListener('resize', checkIfMobile)
})
onBeforeUnmount(() => window.removeEventListener('resize', checkIfMobile))
</script>

<style>
.sh-main { padding: 20px 28px 48px !important; background: var(--sh-canvas); min-height: 100vh; }
@media (max-width: 959px) {
  .sh-main { padding: 12px 14px 40px !important; }
}
</style>
