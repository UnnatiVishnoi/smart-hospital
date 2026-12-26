<template>
    <v-container class="doc-page">
        <h4>
            Editing an Intervention Request
        </h4>

        <div class="text-body-2 mb-4" v-if="role === 'Opérateur prod'">
            Once your Intervention Request has been created, it appears on your dashboard.
            If you want to edit it, simply click on it to open its details page.

            From this page, you can edit your request's information using the "Pen" button,
            located in the bottom right corner of the screen.
        </div>
        <div class="text-body-2 mb-4" v-else>
            Intervention Requests can be viewed from the corresponding menu.
            If you want to edit one to add information (status, priority, etc.), click on the
            desired row to open its details page.

            From this page, you can edit the request's information using the "Pen" button,
            located in the bottom right corner of the screen.
        </div>

        <ZoomImage v-if="detailDiEditImg" :src="detailDiEditImg" alt="Editing a DI" />

        <div class="text-body-2 mb-4">
            After making your changes, click "Save Changes". You will then be
            redirected to the updated details page of your DI.
        </div>

        <ZoomImage v-if="modifDiImg" :src="modifDiImg" alt="Confirming DI Changes" />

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

const roles = ["Opérateur prod", "Technicien prod", "Technicien maintenance", "Responsable GMAO"];

const roleIsAbove = (minRole) => {
  return roles.indexOf(props.role) >= roles.indexOf(minRole);
};

const getDIImg = (name) => {
    try { return require(`@/assets/images/notices/DI/${name}`) } catch { return null }
}

const detailDiEditImg = props.role === 'Opérateur prod'
    ? getDIImg('detail-di-edit.png')
    : props.role === 'Responsable GMAO'
        ? getDIImg('detail-di-responsable-edit.png') || getDIImg('detail-di-technicien-edit.png')
        : getDIImg('detail-di-technicien-edit.png')

const modifDiImg = props.role === 'Opérateur prod'
    ? getDIImg('modif-di.png')
    : props.role === 'Responsable GMAO'
        ? getDIImg('modif-di-responsable.png') || getDIImg('modif-di-technicien.png')
        : getDIImg('modif-di-technicien.png')
</script>
