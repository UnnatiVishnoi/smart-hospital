<template>
  <v-container class="doc-page">
    <div class="text-body-2 mt-2">
      Secondary data consists of the base reference lists used in SmartHospital: locations, suppliers, manufacturers, and equipment models.
      They are accessible from their corresponding menus and must be entered before creating equipment.
      <br /><br />

      <!-- LIEUX -->
      <h4 class="mb-2">Locations</h4>
      Locations represent the physical hierarchy of your company (buildings, workshops, areas).
      They allow you to pinpoint the location of each piece of equipment.
      <ul class="ml-4 mt-2 mb-4">
        <li>Click <strong>Locations</strong> in the menu to display the list.</li>
        <li>You can create a location by clicking <strong>Add</strong>, entering its name, and optionally associating it with a parent location to build the hierarchy.</li>
        <li>Locations are used when creating or editing a piece of equipment.</li>
      </ul>

      <ZoomImage v-if="rubriqueLieuImg" :src="rubriqueLieuImg" alt="Locations Section in the Menu" />
      <ZoomImage v-if="listeLieuxImg" :src="listeLieuxImg" alt="Location List" />

      <!-- FOURNISSEURS -->
      <h4 class="mb-2 mt-4">Suppliers</h4>
      Suppliers are the companies from which you purchase equipment or spare parts.
      <ul class="ml-4 mt-2 mb-4">
        <li>Open the list from the <strong>Suppliers</strong> menu.</li>
        <li>Add a supplier by entering its name and contact details.</li>
        <li>Suppliers are associated with consumables in inventory management.</li>
      </ul>

      <ZoomImage v-if="rubriqueFournisseursImg" :src="rubriqueFournisseursImg" alt="Suppliers Section in the Menu" />
      <ZoomImage v-if="listeFournisseursImg" :src="listeFournisseursImg" alt="Supplier List" />

      <!-- FABRICANTS -->
      <h4 class="mb-2 mt-4">Manufacturers</h4>
      Manufacturers are the makers of the equipment in your asset base.
      <ul class="ml-4 mt-2 mb-4">
        <li>Open the list from the <strong>Manufacturers</strong> menu.</li>
        <li>Each manufacturer can be associated with one or more equipment models.</li>
      </ul>

      <ZoomImage v-if="rubriqueFabricantsImg" :src="rubriqueFabricantsImg" alt="Manufacturers Section in the Menu" />
      <ZoomImage v-if="listeFabricantsImg" :src="listeFabricantsImg" alt="Manufacturer List" />

      <!-- MODÈLES D'ÉQUIPEMENT -->
      <h4 class="mb-2 mt-4">Equipment Models</h4>
      Models group the characteristics shared by several pieces of equipment of the same type (manufacturer reference, associated manufacturer).
      <ul class="ml-4 mt-2 mb-4">
        <li>Open the list from the <strong>Equipment Models</strong> menu.</li>
        <li>Create a model by entering its description, reference, and corresponding manufacturer.</li>
        <li>When creating a piece of equipment, you can link it to an existing model.</li>
      </ul>

      <ZoomImage v-if="rubriqueModeleImg" :src="rubriqueModeleImg" alt="Models Section in the Menu" />
      <ZoomImage v-if="listeModelesImg" :src="listeModelesImg" alt="Equipment Model List" />

    </div>
  </v-container>
</template>

<script setup>
import ZoomImage from "../common/ZoomImage.vue";

const getImg = (name) => {
  try { return require(`@/assets/images/notices/admin/${name}`) } catch { return null }
}

const rubriqueLieuImg        = getImg('rubrique-lieu.png')
const listeLieuxImg          = getImg('liste-lieux.png')
const rubriqueFournisseursImg = getImg('rubrique-fournisseurs.png')
const listeFournisseursImg   = getImg('liste-fournisseurs.png')
const rubriqueFabricantsImg  = getImg('rubrique-fabricants.png')
const listeFabricantsImg     = getImg('liste-fabricants.png')
const rubriqueModeleImg      = getImg('rubrique-modele-equipement.png')
const listeModelesImg        = getImg('liste-modeles.png')
</script>

<style scoped>
.doc-page { padding: 0; }
ul li { margin-bottom: 8px; }
</style>
