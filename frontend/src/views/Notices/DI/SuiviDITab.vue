<template>
    <v-container class="doc-page">
        <h4 v-if="role === 'Opérateur prod'">
            Viewing Your Intervention Requests
        </h4>
        <h4 v-else>
            Viewing Intervention Requests
        </h4>

        <div class="text-body-2 mb-4 mt-2">
            <template v-if="role === 'Opérateur prod'">
                The "Your DIs" list shows all the Intervention Requests you have created.
                It gathers all the failures you have reported in the past and lets you view them at any time.
                This list also helps you track the progress of your requests so you can
                complete or edit them if needed.
            </template>
            <template v-else>
                The DI list shows all Intervention Requests.
                It gathers all reported failures. You can view the details of each request and track their progress
                in order to carry out any necessary repairs or diagnostics.
            </template>

            <ZoomImage v-if="listeDiImg" :src="listeDiImg" />

            <br /><br />

            Intervention Requests can have the following statuses:

            <br />

             - <strong>Pending</strong>: the DI has not yet been processed by your GMAO Manager.

            <br />

             - <strong>Accepted</strong>: the DI has been approved by your manager and is awaiting a diagnostic by a technician.

            <br />

             - <strong>Converted</strong>: a technician has intervened and determined that a repair was necessary.
            The DI was then converted into a Work Order so the intervention can be handled.

            <br />

             - <strong>Rejected</strong>: the DI was reviewed by your manager, who determined that the failure did not require
            an intervention.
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

const roles = ["Opérateur prod", "Technicien prod", "Technicien maintenance", "Responsable GMAO"]

const roleIsAbove = (role) => {
    return roles.indexOf(props.role) >= roles.indexOf(role);
}

const getDIImg = (name) => {
    try { return require(`@/assets/images/notices/DI/${name}`) } catch { return null }
}

const listeDiImg = props.role === 'Opérateur prod'
    ? getDIImg('liste-di.png')
    : props.role === 'Responsable GMAO'
        ? getDIImg('liste-di-responsable.png') || getDIImg('liste-di-technicien.png')
        : getDIImg('liste-di-technicien.png')
</script>
