<template>
  <v-expansion-panels multiple variant="accordion" class="doc-page">

    <!-- LISTE BT -->
    <v-expansion-panel v-if="roleIsAbove('Opérateur prod')">
      <v-expansion-panel-title>
        Viewing Your Work Orders
      </v-expansion-panel-title>

      <v-expansion-panel-text>
        <BTConsultTab :role="props.role" />
      </v-expansion-panel-text>
    </v-expansion-panel>

    <!-- ASSIGNER / MODIFIER BT -->
    <v-expansion-panel v-if="roleIsAbove('Technicien prod')">
      <v-expansion-panel-title>
        Carrying Out and Documenting an Intervention
      </v-expansion-panel-title>

      <v-expansion-panel-text>
        <BTRealisationTab :role="props.role" />
      </v-expansion-panel-text>
    </v-expansion-panel>

    <!-- ASSIGNER UN TECHNICIEN (Responsable GMAO uniquement) -->
    <v-expansion-panel v-if="props.role === 'Responsable GMAO'">
      <v-expansion-panel-title>
        Assigning a Technician to a Work Order
      </v-expansion-panel-title>

      <v-expansion-panel-text>
        <div class="text-body-2 mb-4">
          From a work order's details page, select one or more technicians in the
          <strong>Assigned Technicians</strong> section. Only accounts with the <strong>Technicien maintenance</strong>
          role appear in this list: they are the ones who carry out interventions and document work orders.
        </div>
        <ZoomImage v-if="assignerTechnicienImg" :src="assignerTechnicienImg" alt="Assigning a Technician" />
      </v-expansion-panel-text>
    </v-expansion-panel>

    <!-- CALENDRIER ET PLANS DE MAINTENANCE (Technicien maintenance et Responsable GMAO) -->
    <v-expansion-panel v-if="props.role === 'Technicien maintenance' || props.role === 'Responsable GMAO'">
      <v-expansion-panel-title>
        Calendar and Preventive Maintenance Plans
      </v-expansion-panel-title>

      <v-expansion-panel-text>
        <div class="text-body-2 mb-4">
          In addition to regular work order tracking, you have access to the <strong>Calendar</strong>, which displays
          all scheduled interventions as well as upcoming preventive maintenance due dates.
        </div>
        <ZoomImage v-if="calendrierImg" :src="calendrierImg" alt="Maintenance Calendar" />

        <div class="text-body-2 mt-4 mb-4">
          You can also create and edit <strong>preventive maintenance plans</strong> from an equipment's details
          page, under the <em>Maintenance Plans</em> tab: plan name, type, required certifications,
          required consumables, and trigger counters (numeric or calendar-based) with their thresholds.
        </div>
        <ZoomImage v-if="plansMaintenanceImg" :src="plansMaintenanceImg" alt="Preventive Maintenance Plans" />
      </v-expansion-panel-text>
    </v-expansion-panel>

  </v-expansion-panels>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";
import BTConsultTab from "./BTConsultTab.vue";
import BTRealisationTab from "./BTRealisationTab.vue";

const props = defineProps({
  role: {
    type: String,
    default: "Opérateur prod"
  }
});

const roles = ["Opérateur prod", "Technicien prod", "Technicien maintenance", "Responsable GMAO"];

const roleIsAbove = (minRole) => {
  return roles.indexOf(props.role) >= roles.indexOf(minRole);
};

const getBtImg = (name) => {
  try { return require(`@/assets/images/notices/BT/${name}`) } catch { return null }
}

const assignerTechnicienImg = getBtImg('assigner-technicien-bt.png')
const calendrierImg = getBtImg('calendrier-technicien-maintenance.png')
const plansMaintenanceImg = getBtImg('plans-maintenance-technicien-maintenance.png')
</script>

<style scoped>
.doc-page {
  max-width: 90%;
  margin: auto;
  margin-bottom: 2rem;
}
ul li {
  margin-bottom: 8px;
}
</style>
