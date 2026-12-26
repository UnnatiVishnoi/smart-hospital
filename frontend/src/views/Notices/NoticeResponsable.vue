<template>
  <div class="py-2">
    <!-- Intro -->
    <div class="text-body-2 mb-4">
      As a GMAO Manager, you have full access to the application: managing intervention requests, scheduling work orders, overseeing equipment and inventory, administering users, and configuring other settings.
    </div>

    <!-- Onglets -->
    <v-tabs v-model="tab" class="mb-4" show-arrows="always">
      <v-tab value="connexion">Sign In</v-tab>
      <v-tab value="dashboard">Dashboard</v-tab>
      <v-tab value="di">Intervention Requests</v-tab>
      <v-tab value="bt">Work Orders</v-tab>
      <v-tab value="equipements">Equipment</v-tab>
      <v-tab value="stock">Inventory</v-tab>
      <v-tab value="roles">Role Management</v-tab>
      <v-tab value="donnees">Secondary Data</v-tab>
    </v-tabs>

    <v-window v-model="tab">
      <v-window-item value="connexion">
        <ConnexionTab :hasMenu="true" role="responsable" />
      </v-window-item>

      <v-window-item value="dashboard">
        <DashboardTab role="Responsable GMAO" />
      </v-window-item>

      <v-window-item value="di">
        <DIGeneralTab role="Responsable GMAO" />
      </v-window-item>

      <v-window-item value="bt">
        <BTGeneralTab role="Responsable GMAO" />
      </v-window-item>

      <v-window-item value="equipements">
        <EquipementsTab role="Responsable GMAO" />
      </v-window-item>

      <v-window-item value="stock">
        <StockGeneralTab role="Responsable GMAO" />
      </v-window-item>

      <v-window-item value="roles">
        <RolesManagementTab />
      </v-window-item>

      <v-window-item value="donnees">
        <SecondaryDataTab />
      </v-window-item>

    </v-window>
  </div>
</template>

<script setup>
import { ref } from "vue";

import ConnexionTab from "./Auth/ConnexionTab.vue";
import DashboardTab from "./Dashboard/DashboardTab.vue";
import DIGeneralTab from "./DI/DIGeneralTab.vue";
import EquipementsTab from "./Equipments/EquipementsTab.vue";
import BTGeneralTab from "./BT/BTGeneralTab.vue";
import StockGeneralTab from "./Stock/StockGeneralTab.vue";
import RolesManagementTab from "./Admin/RolesManagementTab.vue";
import SecondaryDataTab from "./Admin/SecondaryDataTab.vue";

const tab = ref("dashboard");
</script>
