<template>
  <div class="py-2">
    <!-- Intro -->
    <div class="text-body-2 mb-4">
      As an operator, your main responsibility is to report failures observed on equipment and track how they are handled. You do not have access to inventory or account management.
    </div>

    <!-- Onglets -->
    <v-tabs v-model="tab" class="mb-4" show-arrows="always">
      <v-tab value="connexion">Sign In</v-tab>
      <v-tab value="dashboard">Dashboard</v-tab>
      <v-tab value="di">Intervention Requests</v-tab>
      <v-tab value="equipements">Equipment</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="connexion">
        <ConnexionTab :hasMenu="false" role="operateur" />
      </v-window-item>

      <v-window-item value="dashboard">
        <DashboardTab role="Opérateur prod"/>
      </v-window-item>

      <v-window-item value="di">
        <DIGeneralTab role="Opérateur prod"/>
      </v-window-item>

      <v-window-item value="equipements">
        <EquipementsTab role="Opérateur prod" />
      </v-window-item>

      
    </v-window>
  </div>
</template>

<script setup>
import { ref } from "vue";

import DashboardTab from "./Dashboard/DashboardTab.vue";
import DIGeneralTab from "./DI/DIGeneralTab.vue";
import EquipementsTab from "./Equipments/EquipementsTab.vue";
import ConnexionTab from "./Auth/ConnexionTab.vue";

const tab = ref("dashboard");
</script>
