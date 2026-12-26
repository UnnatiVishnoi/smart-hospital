<template>
    <v-expansion-panels multiple variant="accordion" class="doc-page">

        <!-- CONNEXION -->
        <v-expansion-panel>
            <v-expansion-panel-title>
                Signing In to the Application
            </v-expansion-panel-title>

            <v-expansion-panel-text>
                <div class="text-body-2 mb-4">
                    <strong>Accessing the application:</strong><br /><br />

                    On the sign-in page:<br />
                    - Enter the username provided by the GMAO Manager<br />
                    - Click <strong>Sign In</strong>
                </div>

                <ZoomImage v-if="loginImg1" :src="loginImg1" alt="Sign-in page" />

                <div class="text-body-2 mb-4">
                    <strong>First sign-in:</strong><br /><br />
                    On your first sign-in, you will need to set a password to secure your
                    account.
                </div>

                <ZoomImage v-if="loginImg3" :src="loginImg3" alt="Setting your password" />

                <v-divider class="my-4" />

                <div class="text-body-2 mb-4">
                    <strong>Standard sign-in:</strong><br /><br />
                    If a password is already set:<br />
                    - A password field appears after clicking <strong>Sign
                        In</strong><br />
                    - Enter your password<br />
                    - Click <strong>Sign In</strong> again
                </div>

                <ZoomImage v-if="loginImg2" :src="loginImg2" alt="Standard sign-in" />

                <div class="text-body-2">
                    Once signed in, you are taken to your <strong>dashboard</strong>, tailored to your role.
                </div>
            </v-expansion-panel-text>
        </v-expansion-panel>

        <!-- DÉCONNEXION -->
        <v-expansion-panel>
            <v-expansion-panel-title>
                Signing Out
            </v-expansion-panel-title>

            <v-expansion-panel-text>
                <div class="text-body-2">
                    To sign out:
                    <br /><br />
                    - Return to the dashboard using the breadcrumb at the top of the screen<br />
                    - Click <strong>Dashboard</strong><br />
                    - At the bottom left, click the <strong>Sign Out</strong> button<br /><br />

                    You will then be automatically signed out of the application.
                </div>

                <ZoomImage v-if="logoutImg" :src="logoutImg" alt="Sign Out button" />
            </v-expansion-panel-text>
        </v-expansion-panel>

    </v-expansion-panels>
</template>

<script setup>
import { computed } from 'vue'
import ZoomImage from "../common/ZoomImage.vue";

const props = defineProps({
    hasMenu: {
        type: Boolean,
        default: false
    },
    role: {
        type: String,
        default: ''
    }
});

const getAuthImg = (name) => {
    try { return require(`@/assets/images/notices/auth/${name}`) } catch { return null }
}

const loginImg1 = computed(() =>
    (props.role ? getAuthImg(`login-1-${props.role}.png`) : null) || getAuthImg('login-1.png')
)
const loginImg2 = computed(() =>
    (props.role ? getAuthImg(`login-2-${props.role}.png`) : null) || getAuthImg('login-2.png')
)
const loginImg3 = computed(() =>
    (props.role ? getAuthImg(`login-3-${props.role}.png`) : null) || getAuthImg('login-3.png')
)
const logoutImg = computed(() => {
    if (props.role) {
        const specific = getAuthImg(`logout-${props.role}.png`)
        if (specific) return specific
    }
    return props.hasMenu
        ? getAuthImg('logout-technicien.png')
        : getAuthImg('logout-operateur.png')
})
</script>

<style scoped>
.doc-page {
  max-width: 80%;
  margin: auto;
  margin-bottom: 2rem;
}
</style>
