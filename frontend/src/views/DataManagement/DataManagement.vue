<template>
  <div class="sh-page sh-data-hub">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Administration</div>
        <h1 class="sh-title">Data Management</h1>
        <p class="sh-subtitle">Manage reference data, access rules, and exports across the platform.</p>
      </div>
      <span class="sh-badge sh-badge--neutral sh-numeric">
        {{ filtered_menu_items.length }} section{{ filtered_menu_items.length === 1 ? '' : 's' }}
      </span>
    </div>

    <div v-if="filtered_menu_items.length === 0" class="sh-empty">
      <div class="sh-empty-icon"><v-icon icon="mdi-database-off" size="24" /></div>
      <div class="sh-section-title">No sections available</div>
      <p class="sh-subtitle">Contact your administrator to request access to reference data.</p>
    </div>

    <v-row v-else>
      <v-col v-for="menu_item in filtered_menu_items" :key="menu_item.name" cols="12" sm="6" lg="4">
        <v-card class="sh-hub-card sh-hoverable pa-5" @click="navigate_to(menu_item.route)">
          <div class="d-flex align-start justify-space-between">
            <div class="sh-hub-icon">
              <v-icon :icon="menu_item.icon" size="24" :color="menu_item.color" />
            </div>
            <v-icon icon="mdi-arrow-up-right" size="18" class="sh-hub-arrow" />
          </div>
          <div class="sh-section-title mt-4">{{ menu_item.name }}</div>
          <div class="sh-hub-foot">Open section</div>
        </v-card>
      </v-col>
    </v-row>
  </div>
</template>

<script>
export default {
  name: 'DataManagement',
  data() {
    return {
      menu_items: [
        { name: "Locations", route: "/LocationList", icon: "mdi-map-marker", color: "blue", requiresPermission: "loc:viewList" },
        { name: "Suppliers", route: "/SupplierList", icon: "mdi-truck", color: "orange", requiresPermission: "sup:viewList" },
        { name: "Manufacturers", route: "/ManufacturerList", icon: "mdi-factory", color: "red", requiresPermission: "man:viewList" },
        { name: "Equipment Models", route: "/ModelEquipmentList", icon: "mdi-cog", color: "purple", requiresPermission: "eqmod:viewList" },
        { name: "Roles", route: "/RoleList", icon: "mdi-shield-account", color: "green", requiresPermission: "role:viewList" },
        { name: "Data Export", route: "/ExportData", icon: "mdi-database-export", color: "teal", requiresPermission: "export:view" },
      ],
    };
  },
  methods: {
    navigate_to(route) {
      this.$router.push(route);
    },
  },
  computed: {
    filtered_menu_items() {
      return this.menu_items.filter(item => {
        return this.$store.getters.hasPermission(item.requiresPermission);
      });
    },
  },
};
</script>

<style scoped>
.sh-hub-card {
  min-height: 156px;
  display: flex;
  flex-direction: column;
  transition: transform 150ms ease, border-color 150ms ease, box-shadow 150ms ease;
}
.sh-hub-card:hover {
  transform: translateY(-2px);
  border-color: var(--sh-primary) !important;
  box-shadow: var(--sh-shadow-md) !important;
}
.sh-hub-icon {
  width: 44px; height: 44px;
  border-radius: 10px;
  display: grid; place-items: center;
  background: var(--sh-primary-soft);
}
.sh-hub-arrow { color: var(--sh-text-subtle); transition: color 150ms ease, transform 150ms ease; }
.sh-hub-card:hover .sh-hub-arrow { color: var(--sh-primary); transform: translate(2px, -2px); }
.sh-hub-foot { font-size: 0.75rem; color: var(--sh-text-subtle); margin-top: 6px; }
</style>
