<template>
  <v-container fluid>
    <v-card class="mb-4">
      <v-card-title class="text-h4 text-primary py-4 rounded-t" :class="isDarkTheme ? 'bg-grey-darken-4' : 'bg-grey-lighten-4'">
        <v-icon size="large" class="mr-2" color="primary">mdi-information</v-icon>
        General Guide
      </v-card-title>
      <v-card-text class="pt-4">
        <p class="text-body-1">
          Welcome to <strong>SmartHospital</strong> (Computerized Maintenance Management System).
          <br />This general documentation covers cross-cutting concepts, the user interface, and best practices for using the application.
        </p>

        <v-alert type="info" variant="tonal" class="mt-4 mb-4">
          SmartHospital is built around 4 distinct roles, each with specific permissions. To read the guide for your role, open the documentation from the left-hand menu.
        </v-alert>

        <v-divider class="my-4"></v-divider>

        <v-tabs v-model="tab" color="primary" :bg-color="isDarkTheme ? 'grey-darken-4' : 'grey-lighten-4'" show-arrows="always">
          <v-tab value="roles">
            <v-icon start>mdi-account-group</v-icon> Roles
          </v-tab>
          <v-tab value="connexion">
            <v-icon start>mdi-login</v-icon> Sign In
          </v-tab>
          <v-tab value="navigation">
            <v-icon start>mdi-compass</v-icon> Navigation & Profile
          </v-tab>
          <v-tab value="bonnes_pratiques">
            <v-icon start>mdi-thumb-up</v-icon> Best Practices
          </v-tab>
        </v-tabs>

        <v-window v-model="tab" class="mt-4">
          <!-- ONGLET : LES RÔLES -->
          <v-window-item value="roles">
            <v-expansion-panels multiple variant="accordion" class="doc-page">
              <v-expansion-panel>
                <v-expansion-panel-title>
                  Understanding Access Levels
                </v-expansion-panel-title>
                <v-expansion-panel-text class="pa-4">
                  <p class="mb-3">
                    SmartHospital is organized around specific roles. Each role grants access to the menus and views that match your responsibilities.
                  </p>
                  
                  <v-list lines="two">
                    <v-list-item>
                      <v-list-item-title class="font-weight-bold">Operator</v-list-item-title>
                      <v-list-item-subtitle>
                        The entry-level role. Users can view their own Intervention Requests (DI) and create new ones. Their access is limited to reporting issues.
                      </v-list-item-subtitle>
                    </v-list-item>

                    <v-list-item>
                      <v-list-item-title class="font-weight-bold">Technician</v-list-item-title>
                      <v-list-item-subtitle>
                        The driving force of operations. Technicians have operator permissions and, in addition, receive the Work Orders (BT) assigned to them, carry out maintenance tasks, and log their hours and intervention reports.
                      </v-list-item-subtitle>
                    </v-list-item>

                    <v-list-item>
                      <v-list-item-title class="font-weight-bold">Storekeeper</v-list-item-title>
                      <v-list-item-subtitle>
                        The storekeeper has a separate role with permissions limited to inventory and warehouses. They manage stock counts, parts, inbound/outbound movements, and reservations linked to Work Orders.
                      </v-list-item-subtitle>
                    </v-list-item>

                    <v-list-item>
                      <v-list-item-title class="font-weight-bold">GMAO Manager (Global Administrator)</v-list-item-title>
                      <v-list-item-subtitle>
                        The supervisor. They hold all viewing and administration permissions, including global configuration, Work Order creation, inventory management, and intervention approval.
                      </v-list-item-subtitle>
                    </v-list-item>
                  </v-list>
                </v-expansion-panel-text>
              </v-expansion-panel>
            </v-expansion-panels>
          </v-window-item>

          <!-- ONGLET : CONNEXION -->
          <v-window-item value="connexion">
            <ConnexionTab :hasMenu="true" />
          </v-window-item>

          <!-- ONGLET : NAVIGATION -->
          <v-window-item value="navigation">
            <v-expansion-panels multiple variant="accordion" class="doc-page">
              <v-expansion-panel>
                <v-expansion-panel-title>
                  Dashboard and Menu
                </v-expansion-panel-title>
                <v-expansion-panel-text class="pa-4">
                  <p>The <strong>Dashboard</strong> centralizes key shortcuts as soon as you sign in:</p>
                  <ul class="ml-4 mb-4">
                    <li>Shortcuts to your priority tasks (depending on your role: pending DIs, assigned Work Orders, reservations awaiting approval, etc.).</li>
                    <li>Simplified navigation using "tiles" or a list of key entry points.</li>
                  </ul>
                  <p>The <strong>Side Menu</strong>, on the left, adapts to your role. It lists all the views you have access to (Requests, Work Orders, Inventory, Equipment, etc.).</p>
                </v-expansion-panel-text>
              </v-expansion-panel>

              <v-expansion-panel>
                <v-expansion-panel-title>
                  Top Bar, Profile and Documentation
                </v-expansion-panel-title>
                <v-expansion-panel-text class="pa-4">
                  <p>The following are always available at the top of the screen:</p>
                  <ul class="ml-4 mb-4">
                    <li><strong>Breadcrumb</strong>: located at the top left, it shows the hierarchy of the current screen (e.g., "SmartHospital / Equipment / Details").</li>
                    <li><strong>Dark Mode Button</strong>: sun/moon icon to switch the display theme.</li>
                    <li><strong>Documentation Button</strong>: the question mark icon (<v-icon size="small">mdi-help-circle</v-icon>) opens the guide for the current section directly.</li>
                    <li><strong>Profile / Avatar Menu</strong>: located at the top right, it gives access to your account information.</li>
                  </ul>
                  
                  <h4 class="text-primary mt-4 mb-2">Account Settings</h4>
                  <p>From your avatar > <v-icon size="small">mdi-account</v-icon> <strong>My Profile</strong>, you can:</p>
                  <ul class="ml-4">
                    <li>View your personal information.</li>
                    <li>Change your password for security purposes.</li>
                  </ul>
                </v-expansion-panel-text>
              </v-expansion-panel>

              <v-expansion-panel>
                <v-expansion-panel-title>
                  Document Management
                </v-expansion-panel-title>
                <v-expansion-panel-text class="pa-4">
                  <p class="mb-2">SmartHospital lets you attach documents to multiple entities (Equipment, Intervention Requests, Work Orders, etc.).</p>
                  <ul class="ml-4">
                    <li><strong>Viewing</strong>: You can view and download existing attachments (images, manuals, PDF reports).</li>
                    <li><strong>Adding / Editing</strong>: If your role permits, dedicated menus let you upload new files to enrich the knowledge base and the equipment history.</li>
                  </ul>
                </v-expansion-panel-text>
              </v-expansion-panel>
            </v-expansion-panels>
          </v-window-item>

          <!-- ONGLET : BONNES PRATIQUES -->
          <v-window-item value="bonnes_pratiques">
             <v-expansion-panels multiple variant="accordion" class="doc-page">
               <v-expansion-panel>
                <v-expansion-panel-title class="text-success">
                  Guidelines and Usage Tips
                </v-expansion-panel-title>
                <v-expansion-panel-text class="pa-4">
                   <ul class="ml-4">
                    <li class="mb-2"><strong>Information Quality:</strong> Write precise descriptions (titles and body) in your Intervention Requests or reports. This helps the Manager assess the work and saves valuable time for Technicians.</li>
                    <li class="mb-2"><strong>Session Management:</strong> If you use SmartHospital on a shared workstation (workshop, warehouse), always remember to <strong>sign out</strong> at the end of your session so no action is taken in your name.</li>
                    <li class="mb-2"><strong>Real-Time Updates:</strong> Record your actions as close as possible to when they occur (logging time, using parts) to keep inventory and intervention history accurate.</li>
                    <li class="mb-2"><strong>Secure Passwords:</strong> Change your temporary password on your first sign-in and never share it.</li>
                  </ul>
                </v-expansion-panel-text>
              </v-expansion-panel>
             </v-expansion-panels>
          </v-window-item>
        </v-window>

      </v-card-text>
    </v-card>
  </v-container>
</template>

<script setup>
import { ref, computed } from 'vue';
import ConnexionTab from './Auth/ConnexionTab.vue';
import vuetify from '@/plugins/vuetify'

const tab = ref('roles');

const isDarkTheme = computed(() => vuetify.theme.global.current.value.dark)
</script>

<style scoped>
.v-list-item-title {
  font-size: 1.1rem !important;
}
.doc-page {
  max-width: 80%;
  margin: auto;
  margin-bottom: 2rem;
}
</style>
