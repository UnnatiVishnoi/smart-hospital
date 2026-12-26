// SmartHospital navigation model — one source of truth for desktop sidebar and mobile drawer.
// Every entry maps to an existing route and is shown only when the user holds the permission.
export const NAVIGATION_SECTIONS = [
  {
    title: 'Overview',
    items: [
      { name: 'Dashboard', title: 'Dashboard', icon: 'mdi-view-dashboard-outline', permission: null },
    ],
  },
  {
    title: 'Equipment',
    items: [
      { name: 'EquipmentList', title: 'Equipment Registry', icon: 'mdi-medical-bag', permission: 'eq:viewList' },
      { name: 'LocationList', title: 'Departments', icon: 'mdi-office-building-outline', permission: 'loc:viewList' },
      { name: 'ModelEquipmentList', title: 'Equipment Categories', icon: 'mdi-shape-outline', permission: 'eqmod:viewList' },
      { name: 'QrTracking', title: 'QR Tracking', icon: 'mdi-qrcode', permission: 'sh:qr.view' },
    ],
  },
  {
    title: 'Maintenance',
    items: [
      { name: 'FailureList', title: 'Intervention Requests', icon: 'mdi-alert-circle-outline', permission: 'di:viewList' },
      { name: 'InterventionList', title: 'Work Orders', icon: 'mdi-wrench-outline', permission: 'bt:viewList' },
      { name: 'PreventiveMaintenance', title: 'Preventive Maintenance', icon: 'mdi-cog-clockwise', permission: 'mp:viewList' },
      { name: 'Calendar', title: 'Maintenance Calendar', icon: 'mdi-calendar-month-outline', permission: 'menu:calendar' },
      { name: 'Calibration', title: 'Calibration', icon: 'mdi-certificate-check-outline', permission: 'eq:viewList' },
    ],
  },
  {
    title: 'Intelligence',
    items: [
      { name: 'AiAssistant', title: 'AI Maintenance Assistant', icon: 'mdi-robot-outline', permission: 'sh:assistant.use', chip: 'AI' },
      { name: 'PredictiveMaintenance', title: 'Predictive Analytics', icon: 'mdi-chart-box-outline', permission: 'sh:prediction.view' },
    ],
  },
  {
    title: 'Inventory',
    items: [
      { name: 'Stocks', title: 'Spare Parts', icon: 'mdi-package-variant-closed', permission: 'stock:view' },
      { name: 'MagasinList', title: 'Warehouses', icon: 'mdi-warehouse', permission: 'mag:viewList' },
      { name: 'SupplierList', title: 'Suppliers', icon: 'mdi-truck-delivery-outline', permission: 'sup:viewList' },
    ],
  },
  {
    title: 'Management',
    items: [
      { name: 'ExportData', title: 'Reports & Analytics', icon: 'mdi-chart-pie-outline', permission: 'export:view' },
      { name: 'UserList', title: 'Users & Roles', icon: 'mdi-account-group-outline', permission: 'user:viewList' },
      { name: 'ActivityLogs', title: 'Activity Logs', icon: 'mdi-history', permission: 'role:viewList' },
      { name: 'Settings', title: 'Settings', icon: 'mdi-cog-outline', permission: null },
    ],
  },
]

export function visibleNavigationSections(hasPermission) {
  return NAVIGATION_SECTIONS
    .map((section) => ({
      title: section.title,
      items: section.items.filter((item) => !item.permission || hasPermission(item.permission)),
    }))
    .filter((section) => section.items.length > 0)
}

export function flatNavigation(hasPermission) {
  return visibleNavigationSections(hasPermission).flatMap((s) => s.items)
}
