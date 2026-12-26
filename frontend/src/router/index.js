import { createRouter, createWebHistory } from 'vue-router'

// Utils
import store, { checkAuthValidity } from '@/store'

const routes = [
  // Auth routes (publiques)
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Auth/Login.vue'),
    meta: { public: true }
  },
  {
    path: '/set-password',
    name: 'SetPassword',
    component: () => import('@/views/Auth/SetPassword.vue'),
    meta: { public: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Auth/Register.vue'),
    meta: { public: true }
  },

  // Routes protégées
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard/Dashboard.vue'),
    meta: { title: 'Dashboard' }
  },
  //  ROLES ET PERMISSIONS
  {
    path: '/RoleList',
    name: 'RoleList',
    component: () => import('@/views/Users/RoleList.vue'),
    meta: { title: 'Role Management', requiresPermissions: ['role:viewList'] }
  },
  {
    path: '/UserPermissions/:id',
    name: 'UserPermissions',
    component: () => import('@/views/Users/UserPermissions.vue'),
    props: true,
    meta: { title: 'User Permissions', requiresPermissions: ['user:edit'] }
  },
  // 

  {
    path: '/UserList',
    name: 'UserList',
    component: () => import('@/views/Users/UserList.vue'),
    meta: {
      title: 'Account Management',
      requiresPermissions: ['user:viewList']
    }
  },

  {
    path: '/UserDetail/:id',
    name: 'UserDetail',
    component: () => import('@/views/Users/UserDetail.vue'),
    props: true,
    meta: {
      title: 'View User',
      requiresPermissions: ['user:viewDetail'],
      checksIfSelf: true
    }
  },

  {
    path: '/EditUser/:id',
    name: 'EditUser',
    component: () => import('@/views/Users/EditUser.vue'),
    props: true,
    meta: { title: 'Edit User', requiresPermissions: ['user:edit'], checksIfSelf: true }
  },

  {
    path: '/CreateUser',
    name: 'CreateUser',
    component: () => import('@/views/Users/CreateUser.vue'),
    meta: { title: 'Create User', requiresPermissions: ['user:create'] }
  },

  // Stocks & Consommables --------------------------------------------------------

  {
    path: '/stocks',
    name: 'Stocks',
    component: () => import('@/views/Stocks/Stocks.vue'),
    meta: { title: 'Inventory', requiresPermissions: ['stock:view'] }
  },

  {
    path: '/CreateConsumable',
    name: 'CreateConsumable',
    component: () => import('@/views/Stocks/CreateConsumable.vue'),
    meta: { title: 'Create Consumable', requiresPermissions: ['cons:create'] }
  },

  {
    path: '/EditConsumable/:id',
    name: 'EditConsumable',
    component: () => import('@/views/Stocks/EditConsumable.vue'),
    props: true,
    meta: { title: 'Edit Consumable', requiresPermissions: ['cons:edit'] }
  },

  {
    path: '/Consumable/:id',
    name: 'ConsumableDetail',
    component: () => import('@/views/Stocks/ConsumableDetail.vue'),
    props: true,
    meta: { title: 'Consumable Details', requiresPermissions: ['cons:viewDetail'] }
  },

  {
    path: '/DeleteConsumable/:id',
    name: 'DeleteConsumable',
    component: () => import('@/views/Stocks/CreateConsumable.vue'),
    props: true,
    meta: { title: 'Delete Consumable', requiresPermissions: ['cons:delete'] }
  },

  // Magasins
  {
    path: '/MagasinList',
    name: 'MagasinList',
    component: () => import('@/views/Stocks/Stocks.vue'),
    meta: { title: 'Warehouses', requiresPermissions: ['mag:viewList'] }
  },

  {
    path: '/MagasinDetail/:id',
    name: 'MagasinDetail',
    component: () => import('@/views/Stocks/Stocks.vue'),
    props: true,
    meta: { title: 'Warehouse Details', requiresPermissions: ['mag:viewDetail'] }
  },

  {
    path: '/CreateMagasin',
    name: 'CreateMagasin',
    component: () => import('@/views/Stocks/Stocks.vue'),
    meta: { title: 'Create Warehouse', requiresPermissions: ['mag:create'] }
  },

  {
    path: '/EditMagasin/:id',
    name: 'EditMagasin',
    component: () => import('@/views/Stocks/Stocks.vue'),
    props: true,
    meta: { title: 'Edit Warehouse', requiresPermissions: ['mag:edit'] }
  },

  {
    path: '/DeleteMagasin/:id',
    name: 'DeleteMagasin',
    component: () => import('@/views/Stocks/Stocks.vue'),
    props: true,
    meta: { title: 'Delete Warehouse', requiresPermissions: ['mag:delete'] }
  },

  // Fabricants ------------------------------------------------------------------

  {
    path: '/ManufacturerList',
    name: 'ManufacturerList',
    component: () => import('@/views/DataManagement/Manufacturers/ManufacturerList.vue'),
    meta: { title: 'Manufacturers', requiresPermissions: ['man:viewList'] }
  },

  {
    path: '/CreateManufacturer',
    name: 'CreateManufacturer',
    component: () => import('@/views/DataManagement/Manufacturers/CreateManufacturer.vue'),
    meta: { title: 'Create Manufacturer', requiresPermissions: ['man:create'] }
  },

  {
    path: '/ManufacturerDetail/:id',
    name: 'ManufacturerDetail',
    component: () => import('@/views/DataManagement/Manufacturers/ManufacturerDetail.vue'),
    props: true,
    meta: { title: 'Manufacturer Details', requiresPermissions: ['man:viewDetail'] }
  },
  {
    path: '/EditManufacturer/:id',
    name: 'EditManufacturer',
    component: () => import('@/views/DataManagement/Manufacturers/EditManufacturer.vue'),
    props: true,
    meta: { title: 'Edit Manufacturer', requiresPermissions: ['man:edit'] }
  },

  // Fournisseurs ------------------------------------------------------------------

  {
    path: '/SupplierList',
    name: 'SupplierList',
    component: () => import('@/views/DataManagement/Suppliers/SupplierList.vue'),
    meta: { title: 'Suppliers', requiresPermissions: ['sup:viewList'] }
  },

  {
    path: '/CreateSupplier',
    name: 'CreateSupplier',
    component: () => import('@/views/DataManagement/Suppliers/CreateSupplier.vue'),
    meta: { title: 'Create Supplier', requiresPermissions: ['sup:create'] }
  },

  {
    path: '/SupplierDetail/:id',
    name: 'SupplierDetail',
    component: () => import('@/views/DataManagement/Suppliers/SupplierDetail.vue'),
    props: true,
    meta: { title: 'Supplier Details', requiresPermissions: ['sup:viewDetail'] }
  },
  {
    path: '/EditSupplier/:id',
    name: 'EditSupplier',
    component: () => import('@/views/DataManagement/Suppliers/EditSupplier.vue'),
    props: true,
    meta: { title: 'Edit Supplier', requiresPermissions: ['sup:edit'] }
  },

  // GestionDonnees ---------------------------------------------------------------

  {
    path: '/DataManagement',
    name: 'DataManagement',
    component: () => import('@/views/DataManagement/DataManagement.vue'),
    // meta: { title: 'Gestion des données', requiresPermissions: ['loc:viewList'] }
    meta: { title: 'Data Management', requiresPermissions: ['menu:dataManagement'] }
  },

  {
    path: '/ExportData',
    name: 'ExportData',
    component: () => import('@/views/DataManagement/ExportData.vue'),
    meta: { title: 'Data Export', requiresPermissions: ['export:view'] }
  },

  // Bon de travail ---------------------------------------------------------------

  {
    path: '/InterventionList',
    name: 'InterventionList',
    component: () => import('@/views/Interventions/InterventionList.vue'),
    meta: { title: 'Work Orders', requiresPermissions: ['bt:viewList'] }
  },

  {
    path: '/intervention/:id',
    name: 'InterventionDetail',
    component: () => import('@/views/Interventions/InterventionDetail.vue'),
    props: true,
    meta: { title: 'Work Order Details', requiresPermissions: ['bt:viewDetail'] }
  },

  {
    path: '/CreateIntervention/',
    name: 'CreateIntervention',
    component: () => import('@/views/Interventions/CreateIntervention.vue'),
    meta: { title: 'Create Work Order', requiresPermissions: ['bt:create'] }
  },

  {
    path: '/EditIntervention/:id',
    name: 'EditIntervention',
    component: () => import('@/views/Interventions/EditIntervention.vue'),
    props: true,
    meta: { title: 'Edit Work Order', requiresPermissions: ['bt:editAll', 'bt:editAssigned'], permissionMode: 'OR' }
  },

  {
    path: '/intervention/:id/AddDocumentIntervention',
    name: 'AddDocumentIntervention',
    component: () => import('@/views/Interventions/AddDocumentIntervention.vue'),
    props: true,
    meta: { title: 'Add Document to Work Order', requiresPermissions: ['bt:editAll', 'bt:editAssigned'], permissionMode: 'OR' }
  },

  // Equipements ---------------------------------------------------------------

  {
    path: '/EquipmentList',
    name: 'EquipmentList',
    component: () => import('@/views/Equipments/EquipmentList.vue'),
    meta: { title: 'Equipment', requiresPermissions: ['eq:viewList'] }
  },

  {
    path: '/EquipmentDetail/:id',
    name: 'EquipmentDetail',
    component: () => import('@/views/Equipments/EquipmentDetail.vue'),
    props: true,
    meta: { title: 'Equipment Overview', requiresPermissions: ['eq:viewDetail'] }
  },

  {
    path: '/CreateEquipment',
    name: 'CreateEquipment',
    component: () => import('@/views/Equipments/CreateEquipment.vue'),
    meta: { title: 'Add Equipment', requiresPermissions: ['eq:create'] }
  },

  {
    path: '/EditEquipment/:id',
    name: 'EditEquipment',
    component: () => import('@/views/Equipments/EditEquipment.vue'),
    meta: { title: 'Edit Equipment', requiresPermissions: ['eq:edit'] }
  },

  {
    path: '/CounterDetail/:id',
    name: 'CounterDetail',
    component: () => import('@/views/Equipments/Counters/CounterDetail.vue'),
    meta: { title: 'Counter Details', requiresPermissions: ['cp:viewDetail'] }
  },

  // Defaillance ---------------------------------------------------------------
  {
    path: '/FailureList',
    name: 'FailureList',
    component: () => import('@/views/Failures/FailureList.vue'),
    meta: { title: 'Intervention Requests', requiresPermissions: ['di:viewList'] }
  },

  {
    path: '/CreateFailure/:equipementReference?',
    name: 'CreateFailure',
    component: () => import('@/views/Failures/CreateFailure.vue'),
    props: true,
    meta: { title: 'Intervention Request', requiresPermissions: ['di:create'] }
  },

  {
    path: '/Failure/:id',
    name: 'FailureDetail',
    component: () => import('@/views/Failures/FailureDetail.vue'),
    props: true,
    meta: { title: 'Request Details', requiresPermissions: ['di:viewDetail'] }
  },

  {
    path: '/Failure/:id/edit',
    name: 'EditFailure',
    component: () => import('@/views/Failures/EditFailure.vue'),
    props: true,
    meta: { title: 'Edit Intervention Request', requiresPermissions: ['di:editCreated', 'di:editAll'], permissionMode: 'OR' }
  },

  {
    path: '/Failure/:id/addDocument',
    name: 'AddDocumentFailure',
    component: () => import('@/views/Failures/AddDocumentFailure.vue'),
    props: true,
    meta: { title: 'Add Document to Intervention Request', requiresPermissions: ['di:editCreated', 'di:editAll'], permissionMode: 'OR' }
  },

  // Notices ------------------------------------------------------------------
  {
    path: '/Notice',
    name: 'Notice',
    component: () => import('@/views/Notices/NoticesHome.vue'),
    meta: { title: 'User Guides', public: true }
  },

  // Lieux ---------------------------------------------------------------

  {
    path: '/LocationList',
    name: 'LocationList',
    component: () => import('@/views/DataManagement/Locations/LocationList.vue'),
    meta: { title: 'Locations', requiresPermissions: ['loc:viewList'] }
  },

  {
    path: '/CreateLocation',
    name: 'CreateLocation',
    component: () => import('@/views/DataManagement/Locations/CreateLocation.vue'),
    meta: { title: 'Create Location', requiresPermissions: ['loc:create'] }
  },

  {
    path: '/LocationDetail/:id',
    name: 'LocationDetail',
    component: () => import('@/views/DataManagement/Locations/LocationDetail.vue'),
    props: true,
    meta: { title: 'Location Details', requiresPermissions: ['loc:viewDetail'] }
  },

  // Modele Equipements ---------------------------------------------------------------

  {
    path: '/ModelEquipmentList',
    name: 'ModelEquipmentList',
    component: () => import('@/views/DataManagement/EquipmentsModels/ModelEquipmentList.vue'),
    meta: { title: 'Models', requiresPermissions: ['eqmod:viewList'] }
  },

  {
    path: '/CreateModelEquipment',
    name: 'CreateModelEquipment',
    component: () => import('@/views/DataManagement/EquipmentsModels/CreateModelEquipment.vue'),
    meta: { title: 'Create Equipment Model', requiresPermissions: ['eqmod:create'] }
  },

  {
    path: '/ModelEquipmentDetail/:id',
    name: 'ModelEquipmentDetail',
    component: () => import('@/views/DataManagement/EquipmentsModels/ModelEquipmentDetail.vue'),
    meta: { title: 'Equipment Model Details', requiresPermissions: ['eqmod:viewDetail'] }
  },
  {
    path: '/EditModelEquipment/:id',
    name: 'EditModelEquipment',
    component: () => import('@/views/DataManagement/EquipmentsModels/EditModelEquipment.vue'),
    meta: { title: 'Edit Equipment Model', requiresPermissions: ['eqmod:edit'] }
  },

  // Maintenance préventive -----------------------------------------------------------
  {
    path: '/MaintenancePreventive',
    name: 'PreventiveMaintenance',
    component: () => import('@/views/PreventiveMaintenance/PreventiveMaintenance.vue'),
    meta: { title: 'Preventive Maintenance', requiresPermissions: ['mp:viewList'] }
  },

  // Dashboard -------------------------------------------------------------------------
  {
    path: '/qr-tracking',
    name: 'QrTracking',
    component: () => import('@/views/SmartHospital/QrTracking.vue'),
    meta: { title: 'QR Equipment Tracking', requiresPermissions: ['sh:qr.view'] }
  },
  {
    path: '/qr-scan',
    name: 'QrScan',
    component: () => import('@/views/SmartHospital/QrScan.vue'),
    meta: { title: 'QR Equipment Lookup', requiresPermissions: ['sh:qr.scan'] }
  },
  {
    path: '/ai-assistant',
    name: 'AiAssistant',
    component: () => import('@/views/SmartHospital/AiAssistant.vue'),
    meta: { title: 'AI Maintenance Assistant', requiresPermissions: ['sh:assistant.use'] }
  },
  {
    path: '/predictive-maintenance',
    name: 'PredictiveMaintenance',
    component: () => import('@/views/SmartHospital/PredictiveMaintenance.vue'),
    meta: { title: 'Predictive Maintenance', requiresPermissions: ['sh:prediction.view'] }
  },
  {
    path: '/calibration',
    name: 'Calibration',
    component: () => import('@/views/SmartHospital/Calibration.vue'),
    meta: { title: 'Calibration', requiresPermissions: ['eq:viewList'] }
  },
  {
    path: '/activity-logs',
    name: 'ActivityLogs',
    component: () => import('@/views/Management/ActivityLogs.vue'),
    meta: { title: 'Activity Logs', requiresPermissions: ['role:viewList'] }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('@/views/Management/Settings.vue'),
    meta: { title: 'Settings' }
  },
  {
    path: '/Calendar',
    name: 'Calendar',
    component: () => import('@/views/Calendar/Calendar.vue'),
    meta: { title: 'Calendar', requiresPermissions: ['menu:calendar'] }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// Protection des routes
router.beforeEach((to, from, next) => {
  const userRaw = localStorage.getItem('user')
  const isAuthenticated = !!userRaw

  if (!store.getters.isAuthenticated) {
    store.dispatch('initAuth')
  }

  if (to.meta.public) {
    next()
    return
  } 

  if (!isAuthenticated) {
    next('/login')
    return
  }

  // Vérification validité auth
  if (!checkAuthValidity(store)) {
    store.commit('logout')
    next({ path: '/login', state: { message: 'Your session has expired. Please sign in again.' } })   
    return
  }

  const user = JSON.parse(userRaw)
  const userPermissions = user?.permissions_names || []

  const requiredPermissions = to.meta.requiresPermissions
  const permissionMode = to.meta.permissionMode || 'OR'

  // -----------------------------
  // Permissions
  // -----------------------------
  if (requiredPermissions && requiredPermissions.length > 0) {

    const hasPermission =
      permissionMode === 'AND'
        ? requiredPermissions.every(p => userPermissions.includes(p))
        : requiredPermissions.some(p => userPermissions.includes(p))

    if (!hasPermission) {

      // Cas spécial : self
      if (to.meta.checksIfSelf) {
        const userId = user.id
        const routeId = parseInt(to.params.id)

        if (userId === routeId) {
          next()
          return
        }
      }

      alert("You do not have permission to access this page.")
      next(from.fullPath || '/')
      return
    }
  }

  next()
})

router.afterEach((to) => {
  document.title = to.meta.title ? `SmartHospital - ${to.meta.title}` : 'SmartHospital'
})

export default router