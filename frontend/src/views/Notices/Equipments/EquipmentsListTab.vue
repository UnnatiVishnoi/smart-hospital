<template>
  <div>
    <div class="text-body-1 font-weight-bold mb-2">
      Equipment List
    </div>

    <div class="text-body-2 mb-4">
      The equipment list is available from the corresponding menu as well as on your dashboard.
      It lets you view all the equipment in your company. It provides access to
      detailed information for each piece of equipment and can also be used to report a failure directly
      from it.

      If you need to change the status of a piece of equipment, this is done by creating an Intervention
      Request (DI). When reporting the issue, you can select the new status that matches the situation.
    </div>

    <ZoomImage v-if="listeEqImg" :src="listeEqImg" alt="Equipment List" />

    <div v-if="props.role === 'Responsable GMAO'" class="mt-4">
      <div class="text-body-1 font-weight-bold mb-2">
        Importing Equipment from Excel
      </div>
      <div class="text-body-2 mb-4">
        To load multiple pieces of equipment at once (for example, during a deployment for a new
        customer), use the <strong>Excel Template</strong> and <strong>Import from Excel</strong> buttons
        at the top of the equipment list.
        <ul class="ml-4 mt-2 mb-4">
          <li>First download the template: it contains one tab per data type (locations, manufacturers,
            suppliers, families, models, equipment) with an example row.</li>
          <li>Fill in the file with your data, then import it from the same screen.</li>
          <li>Locations, manufacturers, suppliers, and families listed are created automatically if they do not
            already exist.</li>
        </ul>
      </div>
      <ZoomImage v-if="importExcelImg" :src="importExcelImg" alt="Excel Import Window" />

      <div class="text-body-2 mt-4 mb-4">
        A report is displayed after the import, showing for each tab the number of rows created, already
        existing, and any errors along with their row numbers. Re-importing the same file does not create
        duplicates: equipment already present (identified by its GMAO Code) is simply skipped.
      </div>
      <ZoomImage v-if="importResultatImg" :src="importResultatImg" alt="Excel Import Result" />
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

const listeEqImg = props.role === 'Opérateur prod'
  ? getEquipImg('list-eq-operateur.png')
  : props.role === 'Responsable GMAO'
      ? getEquipImg('list-eq-responsable.png') || getEquipImg('list-eq-technicien.png')
      : getEquipImg('list-eq-technicien.png')

const importExcelImg = getEquipImg('import-excel-equipements.png')
const importResultatImg = getEquipImg('import-excel-resultat.png')
</script>
