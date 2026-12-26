<template>
  <div>
    <div class="text-body-1 font-weight-bold mb-2">
      Equipment Details
    </div>

    <div class="text-body-2 mb-4">
      When you click on a piece of equipment, you are taken to its details page. This page gives you an
      overview of all available information about the equipment. You can review its specifications
      as well as any associated documents that have been provided by your supervisors. These documents may
      include useful guides or user manuals.
    </div>

    <ZoomImage v-if="detailEqImg" :src="detailEqImg" alt="Equipment Details" />

    <div class="text-body-1 font-weight-bold mb-2">
      At the bottom of the left column, you will find the associated documents for this equipment, if they have been provided by your supervisors.
    </div>

    <ZoomImage v-if="detailEqDocsImg" :src="detailEqDocsImg" alt="Equipment Documents" />

    <div class="text-body-2 mb-4">
      From this page, you can also report a failure by clicking the <strong>Create Intervention
        Request (DI)</strong> button. The DI creation form then opens with the equipment already selected, making
      it easier to report the issue.
    </div>

    <ZoomImage v-if="detailEqCreerDiImg" :src="detailEqCreerDiImg" alt="Reporting from Equipment Details" />

    <div v-if="roleIsAbove('Technicien prod')" class="mt-4">
      <div class="text-body-1 font-weight-bold mb-2">
        Editing and Counters
      </div>
      <div class="text-body-2 mb-4">
        - You have access to the <strong>counters</strong> for each piece of equipment: view and edit the values (hours, km, cycles, etc.).
      </div>
    </div>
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

const getEquipImg = (name) => {
  try { return require(`@/assets/images/notices/equips/${name}`) } catch { return null }
}

const detailEqImg = props.role === 'Opérateur prod'
  ? getEquipImg('detail-eq-operateur.png')
  : props.role === 'Responsable GMAO'
      ? getEquipImg('detail-eq-responsable.png') || getEquipImg('detail-eq-technicien.png')
      : getEquipImg('detail-eq-technicien.png')

const detailEqDocsImg = props.role === 'Opérateur prod'
  ? getEquipImg('detail-eq-docs-operateur.png')
  : props.role === 'Responsable GMAO'
      ? getEquipImg('detail-eq-docs-responsable.png') || getEquipImg('detail-eq-docs-technicien.png')
      : getEquipImg('detail-eq-docs-technicien.png')

const detailEqCreerDiImg = props.role === 'Opérateur prod'
  ? getEquipImg('detail-eq-creer-di-operateur.png')
  : props.role === 'Responsable GMAO'
      ? getEquipImg('detail-eq-creer-di-responsable.png') || getEquipImg('detail-eq-creer-di-technicien.png')
      : getEquipImg('detail-eq-creer-di-technicien.png')
</script>
