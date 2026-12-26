<template>
  <v-container class="doc-page">
    <h4>Viewing the Inventory List</h4>

    <div class="text-body-2 mb-4 mt-2">
      The <strong>Inventory</strong> section provides an overall view of all spare parts and consumables. This list helps you anticipate your needs or check availability.
      <br /><br />

      <strong>Information available in the list:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Statistics:</strong> visual indicators of the overall stock level, showing consumables that are out of stock, below the critical threshold, and those with sufficient stock.</li>
        <li><strong>Details per consumable:</strong> for each item in the list, you can directly see the consumable name, the warehouse where it is located, and the available quantity.</li>
      </ul>

      <strong>Roles and permissions:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Viewing:</strong> you can check whether a part is in stock and its stock level at any time simply by reading this list.</li>
        <li v-if="!roleIsAbove('Magasinier')"><strong>Editing:</strong> as a technician, you cannot manually modify stock quantities. Entering new stock quantities or making manual adjustments can only be done by the storekeeper or the manager. Technicians affect stock only by using consumables during an intervention.</li>
        <li v-else><strong>Editing:</strong> as a Storekeeper or Manager, you have the permissions required to manually add parts or adjust product levels (inbound, outbound, inventory correction).</li>
      </ul>
    </div>

    <ZoomImage v-if="listeStockImg" :src="listeStockImg" alt="Inventory List" />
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

const roles = ["Technicien prod", "Technicien maintenance", "Magasinier", "Responsable GMAO"];

const roleIsAbove = (minRole) => {
  return roles.indexOf(props.role) >= roles.indexOf(minRole);
};

const getStockImg = (name) => {
  try { return require(`@/assets/images/notices/stocks/${name}`) } catch { return null }
}

const listeStockImg = (() => {
  if (props.role === 'Responsable GMAO')
    return getStockImg('liste-stock-responsable.png') || getStockImg('liste-stock-technicien.png')
  if (props.role === 'Magasinier')
    return getStockImg('liste-stock-magasinier.png') || getStockImg('liste-stock-technicien.png')
  return getStockImg('liste-stock-technicien.png')
})()
</script>

<style scoped>
.doc-page {
  padding: 0;
}
ul li {
  margin-bottom: 8px;
}
</style>
