<template>
  <div>
    <div class="text-body-1 font-weight-bold mb-2">
      Reporting a Failure
    </div>

    <div class="text-body-2 mb-4">
      From an equipment details page, you can report a new failure. By clicking the "
      Create Intervention Request (DI)" button, you will be redirected to the Intervention Request (DI) creation
      form. How this form works is described in the Intervention Request > Creating a DI section.
    </div>

    <ZoomImage :src="require('@/assets/images/notices/equips/detail-eq-creer-di-operateur.png')" alt="Reporting from Equipment Details" v-if="role === 'Opérateur prod'"/>
    <ZoomImage :src="require('@/assets/images/notices/equips/detail-eq-creer-di-technicien.png')" alt="Reporting from Equipment Details" v-else/>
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

const roles = ["Opérateur prod", "Technicien prod", "Technicien maintenance", "Responsable GMAO"];

const roleIsAbove = (minRole) => {
  return roles.indexOf(props.role) >= roles.indexOf(minRole);
};
</script>
