<template>
  <div class="py-2">
    <!-- Intro -->
    <div class="text-body-2 mb-4">
      As a technician, you carry out interventions on equipment. You can report failures, manage your work orders, and view equipment and inventory.
      <br /><br />
      The application distinguishes two technician profiles: the <strong>Production Technician</strong>, who handles the work orders assigned to them, and the <strong>Maintenance Technician</strong>, who also has access to the maintenance calendar and to creating preventive maintenance plans.
    </div>

    <!-- Sélecteur de sous-profil -->
    <v-btn-toggle v-model="subRole" mandatory color="primary" class="mb-4" density="comfortable">
      <v-btn value="Technicien prod">Production Technician</v-btn>
      <v-btn value="Technicien maintenance">Maintenance Technician</v-btn>
    </v-btn-toggle>

    <!-- Onglets -->
    <v-tabs v-model="tab" class="mb-4" show-arrows="always">
      <v-tab value="connexion">Sign In</v-tab>
      <v-tab value="dashboard">Dashboard</v-tab>
      <v-tab value="di">Intervention Requests</v-tab>
      <v-tab value="bt">Work Orders</v-tab>
      <v-tab value="equipements">Equipment</v-tab>
      <v-tab value="stock">Inventory</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="connexion">
        <ConnexionTab :hasMenu="true" role="technicien" />
      </v-window-item>

      <v-window-item value="dashboard">
        <DashboardTab :role="subRole" />
      </v-window-item>

      <v-window-item value="di">
        <DIGeneralTab :role="subRole" />
      </v-window-item>

      <v-window-item value="bt">
        <BTGeneralTab :role="subRole" />
      </v-window-item>

      <v-window-item value="equipements">
        <EquipementsTab :role="subRole" />
      </v-window-item>

      <v-window-item value="stock">
        <StockGeneralTab :role="subRole" />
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
import BTGeneralTab from "./BT/BTGeneralTab.vue";
import StockGeneralTab from "./Stock/StockGeneralTab.vue";

const subRole = ref("Technicien prod");
const tab = ref("dashboard");
</script>
