<template>
  <v-container class="doc-page">
    <h4>Carrying Out and Documenting an Intervention</h4>

    <div class="text-body-2 mb-4 mt-2">
      As a technician or manager, you are responsible for carrying out the Work Orders assigned to you. This section explains how to update the intervention status and add all the information needed to track it.
      <br /><br />

      <strong>Information shown on a Work Order details page:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Left column:</strong> main information such as the name, type (corrective or preventive), status, technical diagnostic, assignment date, scheduled start date, planned duration, actual start date, end date, and closure date.</li>
        <li><strong>Right column:</strong> additional details:
          <ul class="ml-4 mt-2">
            <li><strong>Comments:</strong> general comment and any closure rejection comment.</li>
            <li><strong>Assignment:</strong> the person in charge of the intervention and the assigned users.</li>
            <li><strong>Associated Intervention Request:</strong> name, comment, requester, and creation date of the original DI.</li>
            <li><strong>Equipment:</strong> reference, description, location, and status of the equipment concerned.</li>
            <li><strong>Documents:</strong> name, type, and buttons to download or delete attachments.</li>
            <li><strong>Consumables:</strong> image, description, and quantity of the parts requested for the Work Order.</li>
          </ul>
        </li>
      </ul>

      <ZoomImage v-if="detailBtImg" :src="detailBtImg" alt="Work Order Details" />

      <strong>The intervention lifecycle:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Starting an intervention</strong>: from the Work Order details, click the <strong>Start</strong> action when you physically begin the work. The Work Order status then changes to <em>In Progress</em> and the start time is officially recorded.</li>
        <li><strong>Finishing an intervention</strong>: once the repairs are complete and the equipment is back in service, click <strong>Finish</strong>. The status changes to <em>Completed</em> and the end time is saved, which is used in particular to calculate the time spent on the intervention.</li>
      </ul>

      <ZoomImage v-if="demarrerBtImg" :src="demarrerBtImg" alt="Starting the Intervention" />
      <ZoomImage v-if="terminerBtImg" :src="terminerBtImg" alt="Finishing the Intervention" />

      <strong>Documenting the intervention (Report):</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Diagnostic and comments:</strong> at any point during the intervention, you can update the Work Order report to record your diagnostic, note any difficulties encountered, or specify the work performed.</li>
        <li><strong>Attachments:</strong> do not hesitate to upload relevant documents to properly close out the file (before/after photos, manufacturer's intervention report, etc.).</li>
      </ul>

      <strong>Consuming spare parts:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Requesting parts:</strong> if you need materials for the intervention, you can request them via the "Consumables" section of the intervention. Indicate the required quantity and the desired product.</li>
        <li><strong>Inventory deduction:</strong> The request will be reviewed and approved by the storekeeper or the manager. Once approved by them (or upon closure), inventory will be updated automatically.</li>
      </ul>

      <ZoomImage v-if="detailBtEditImg" :src="detailBtEditImg" alt="Editing the Work Order" />

      <strong>Remember to save your changes before leaving the page.</strong>

      <ZoomImage v-if="modifBtImg" :src="modifBtImg" alt="Saving Work Order Changes" />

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

const isResponsable = props.role === 'Responsable GMAO'

const detailBtImg    = isResponsable ? getBtImg('detail-bt-responsable.png')      || getBtImg('detail-bt-technicien.png')      : getBtImg('detail-bt-technicien.png')
const demarrerBtImg  = isResponsable ? getBtImg('demarrer-bt-responsable.png')     || getBtImg('demarrer-bt-technicien.png')     : getBtImg('demarrer-bt-technicien.png')
const terminerBtImg  = isResponsable ? getBtImg('terminer-bt-responsable.png')     || getBtImg('terminer-bt-technicien.png')     : getBtImg('terminer-bt-technicien.png')
const detailBtEditImg = isResponsable ? getBtImg('detail-bt-responsable-edit.png') || getBtImg('detail-bt-technicien-edit.png') : getBtImg('detail-bt-technicien-edit.png')
const modifBtImg     = isResponsable ? getBtImg('modif-bt-responsable.png')        || getBtImg('modif-bt-technicien.png')        : getBtImg('modif-bt-technicien.png')
</script>

<style scoped>
.doc-page {
  padding: 0;
}
ul li {
  margin-bottom: 8px;
}
</style>
