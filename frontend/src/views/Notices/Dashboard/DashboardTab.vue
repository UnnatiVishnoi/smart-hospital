<template>
  <div class="doc-page">
    <div class="text-body-1 font-weight-bold mb-2">
      Dashboard
    </div>

    <div class="text-body-2 mb-4">
      After signing in, your dashboard is displayed automatically.
      It centralizes the essential information related to your activity.
      <br /><br />

      <template v-if="role === 'Opérateur prod'">
        At the top of the screen, you will find several indicators:
        <br /><br />

        - <strong>Your DIs</strong>: the total number of Intervention Requests you have created.<br />
        - <strong>Your Pending DIs</strong>: requests that have not yet been processed by the GMAO Manager.<br />
        - <strong>Your Accepted DIs</strong>: approved requests awaiting a diagnostic or assignment.<br /><br />

        The dashboard also provides access to the main features directly as sections:
        <br /><br />

        - A panel dedicated to your Intervention Requests, described in the
        <em>Intervention Request &gt; Viewing Your DIs</em> tab.<br />

        - A list of the company's equipment, described in the
        <em>Equipment &gt; Equipment List</em> tab.<br /><br />
      </template>

      <template v-else>
        At the top of the screen, you will find your statistics:
        <br /><br />

        - <strong>Your Work Orders</strong>: work orders assigned to you.<br />
        - <strong>Your Work Orders In Progress</strong>: work orders you have started.<br />
        - <strong>Your Completed Work Orders</strong>: finished interventions.<br /><br />

        The dashboard also gives access to your work tools through a side menu:
        <br /><br />
        
        - <strong>Dashboard</strong>: return to the home page.<br />
        - <strong>Equipment</strong>: access to all equipment.<br />
        - <strong>Intervention Requests (DI)</strong>: access to all intervention requests.<br />
        - <strong>Work Orders (BT)</strong>: access to all work orders.<br />
        - <strong>Inventory</strong>: access to viewing and managing parts.<br /><br />

        The main page displays the list of <strong>Your Work Orders</strong> assigned to you, as well as the equipment list.<br /><br />
      </template>

      The content displayed depends on the permissions granted to your account.
    </div>

    <ZoomImage :src="require('@/assets/images/notices/Dashboard/operateur.png')" alt="Dashboard" v-if="role === 'Opérateur prod'"/>
    <ZoomImage :src="require('@/assets/images/notices/Dashboard/technicien-prod.png')" alt="Dashboard" v-if="role === 'Technicien prod'"/>
    <ZoomImage :src="require('@/assets/images/notices/Dashboard/technicien-maintenance.png')" alt="Dashboard" v-if="role === 'Technicien maintenance'"/>
    <ZoomImage :src="require('@/assets/images/notices/Dashboard/responsable.png')" alt="Dashboard" v-if="role === 'Responsable GMAO'"/>
  </div>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";

const props = defineProps({
  role: {
    type: String,
    default: "Opérateur prod"
  }
});
</script>

<style scoped>
.doc-page {
  max-width: 80%;
  margin: auto;
  margin-bottom: 2rem;
}
</style>
