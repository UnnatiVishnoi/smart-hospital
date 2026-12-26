<template>
  <v-container class="doc-page">
    <h4>Creating a DI</h4>

    <div class="text-body-2 mb-4" v-if="role === 'Opérateur prod'">
      If you want to report a new failure on a piece of equipment,
      you can do so directly from the dashboard.
      It provides a <strong>"Create a DI"</strong> button
      for reporting the failure.
    </div>
    <div class="text-body-2 mb-4" v-else>
      If you want to report a new failure, you can do so from the Intervention Requests page.
      To do this, go to the Intervention Requests page and click the "+" button in the bottom right corner.
    </div>

    <ZoomImage v-if="listeCreerDiImg" :src="listeCreerDiImg" alt="Create DI Button" />

    <div class="text-body-2 mb-4">
      Clicking it takes you to a form to fill out
      so you can provide all the information at your
      disposal to the Maintenance Manager.
    </div>

    <ZoomImage v-if="creerDiImg" :src="creerDiImg" alt="DI Form" />

    <div class="text-body-2 mb-4">
      The various form fields have the following meanings:<br />
      <strong>Name</strong>: a concise description of the failure or problem observed.<br />
      <strong>Equipment</strong>: the equipment affected by the failure.<br />
      <strong>Assumed Status</strong>: the proposed new status for the equipment following the report.<br />
      <strong>Comments</strong>: space to provide further details about the incident, such as the circumstances or observations.<br />
      <strong>Documents</strong>: the option to attach files (for example, photos). Make sure to select the appropriate document type and give it a clear name.
    </div>

    <div class="text-body-2 mb-4">
      To submit this information, simply fill in the required
      fields and then click <strong>"Submit"</strong>.
    </div>

  </v-container>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";

const props = defineProps({
  role: {
    type: String,
    default: "Opérateur prod"
  }
});

const getDIImg = (name) => {
  try { return require(`@/assets/images/notices/DI/${name}`) } catch { return null }
}

const listeCreerDiImg = props.role === 'Opérateur prod'
  ? getDIImg('liste-creer-di.png')
  : props.role === 'Responsable GMAO'
      ? getDIImg('liste-creer-di-responsable.png') || getDIImg('liste-creer-di-technicien.png')
      : getDIImg('liste-creer-di-technicien.png')

const creerDiImg = props.role === 'Opérateur prod'
  ? getDIImg('creer-di.png')
  : props.role === 'Responsable GMAO'
      ? getDIImg('creer-di-responsable.png') || getDIImg('creer-di-technicien.png')
      : getDIImg('creer-di-technicien.png')
</script>

<style scoped>
.doc-page {
  max-width: 900px;
  line-height: 1.6;
}
p {
  margin-bottom: 20px;
}
</style>
