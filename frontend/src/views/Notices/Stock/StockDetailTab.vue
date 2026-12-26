<template>
  <v-container class="doc-page">
    <h4>Consumable Details and Traceability</h4>

    <div class="text-body-2 mb-4 mt-2">
      By clicking on a specific part from the inventory list, you open its <strong>details page</strong>. This page centralizes the key information needed to manage the part.
      <br /><br />

      <strong>Contents of a consumable's details page:</strong>
      <ul class="ml-4 mt-2 mb-4">
        <li><strong>Information Section:</strong> summarizes overall data such as the consumable name, the low-stock alert threshold, and the total available quantity.</li>
        <li><strong>Warehouse Stock Section:</strong> presents a table of the stock distribution, showing for each warehouse the quantity physically on hand.</li>
        <li><strong>Purchase History Section:</strong> lets you trace replenishments through a table showing the date, supplier, manufacturer name, quantity ordered, unit price, and total price.</li>
      </ul>
    </div>

    <ZoomImage v-if="detailStockImg" :src="detailStockImg" alt="Inventory Details" />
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

const detailStockImg = (() => {
  if (props.role === 'Responsable GMAO')
    return getStockImg('detail-stock-responsable.png') || getStockImg('detail-stock-technicien.png')
  if (props.role === 'Magasinier')
    return getStockImg('detail-stock-magasinier.png') || getStockImg('detail-stock-technicien.png')
  return getStockImg('detail-stock-technicien.png')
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
