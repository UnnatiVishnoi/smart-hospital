<template>
  <v-container class="doc-page">
    <h4>Viewing and Tracking Work Orders</h4>

    <div class="text-body-2 mb-4 mt-2">
      There are two ways to view your work orders:
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Your Assigned Work Orders:</strong> directly from your dashboard home page, you get a summary view of the interventions assigned to you.</li>

        <ZoomImage v-if="dashboardImg" :src="dashboardImg" alt="Dashboard" />

        <li><strong>All Work Orders:</strong> through the corresponding "Work Orders" menu, where you can access all interventions.</li>
      </ul>

      <ZoomImage v-if="listeBtImg" :src="listeBtImg" alt="Work Orders List" />

      <strong>Information shown in the Work Orders table:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Name:</strong> the name of the intervention.</li>
        <li><strong>Equipment:</strong> the equipment associated with the intervention.</li>
        <li><strong>Diagnostic:</strong> the initial diagnostic recorded.</li>
        <li><strong>Dates:</strong> the assignment date and the scheduled date for the intervention.</li>
        <li><strong>Status:</strong> the current state of the intervention (see the list below).</li>
        <li><strong>Manager:</strong> the person responsible for supervising the Work Order.</li>
      </ul>

      <strong>The different Work Order statuses:</strong>
      <ul class="ml-4 mt-2 mb-4 list-unstyled">
        <li>- <strong>Pending</strong>: the intervention is planned and assigned, but the technician has not started the work yet.</li>
        <li>- <strong>In Progress</strong>: the technician has signaled the start of the intervention (start date recorded).</li>
        <li>- <strong>Overdue</strong>: the originally scheduled due date has passed without the intervention being completed.</li>
        <li>- <strong>Completed</strong>: the technician has finished the intervention and filled out the report.</li>
        <li>- <strong>Closed</strong>: the manager has verified the work, updated inventory if needed, and definitively closed the Work Order.</li>
      </ul>

      <em>Note:</em> A preventive Work Order is generated automatically when an equipment counter (hours, kilometers, cycles) reaches a defined threshold. These preventive Work Orders are assigned to you in the same way as regular corrective Work Orders.
    </div>
  </v-container>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";

const props = defineProps({
  role: {
    type: String,
    default: "Technicien prod"
  }
});

const getBtImg = (name) => {
  try { return require(`@/assets/images/notices/BT/${name}`) } catch { return null }
}
const getDashImg = (name) => {
  try { return require(`@/assets/images/notices/Dashboard/${name}`) } catch { return null }
}

const isResponsable = props.role === 'Responsable GMAO'

const dashboardImg = isResponsable
  ? getDashImg('responsable.png') || getDashImg('technicien.png')
  : getDashImg('technicien.png')

const listeBtImg = isResponsable
  ? getBtImg('liste-bt-responsable.png') || getBtImg('liste-bt-technicien.png')
  : getBtImg('liste-bt-technicien.png')
</script>

<style scoped>
.doc-page {
  padding: 0;
}
ul.list-unstyled li {
  list-style-type: none;
  margin-bottom: 8px;
}
ul li {
  margin-bottom: 8px;
}
</style>
