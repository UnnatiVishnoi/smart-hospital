<template>
  <div class="py-2">
    <!-- Intro -->
    <div class="text-body-2 mb-4">
      As a storekeeper, you manage the company's spare parts and consumables inventory.
    </div>

    <!-- Onglets -->
    <v-tabs v-model="tab" class="mb-4" show-arrows="always">
      <v-tab value="connexion">Sign In</v-tab>
      <v-tab value="dashboard">Dashboard</v-tab>
      <v-tab value="stock">Consumables</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="connexion">
        <ConnexionTab :hasMenu="true" role="magasinier" />
      </v-window-item>

      <v-window-item value="dashboard">
        <v-container class="doc-page">
          <div class="text-body-2 mt-2">
            After signing in, your dashboard is displayed automatically.
            It centralizes information related to inventory and consumables management.
            <br /><br />

            <ZoomImage v-if="dashboardMagasinierImg" :src="dashboardMagasinierImg" alt="Storekeeper Dashboard" />
          </div>
        </v-container>
      </v-window-item>

      <v-window-item value="stock">
        <StockGeneralTab role="Magasinier" />
      </v-window-item>

    </v-window>
  </div>
</template>

<script setup>
import { ref } from "vue";

import ConnexionTab from "./Auth/ConnexionTab.vue";
import StockGeneralTab from "./Stock/StockGeneralTab.vue";
import ZoomImage from "./common/ZoomImage.vue";

const tab = ref("dashboard");

const getImg = (name) => {
  try { return require(`@/assets/images/notices/magasinier/${name}`) } catch { return null }
}

const dashboardMagasinierImg = getImg('dashboard-magasinier.png')
</script>
