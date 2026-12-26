// ============================================
// CONSTANTES GÉNÉRALES
// ============================================

export const BASE_URL = process.env.VUE_APP_BACKEND_BASE_URL;
export const API_BASE_URL = `${BASE_URL}/api/`;
export const MEDIA_BASE_URL = "/media/";
export const DEFAULT_ITEMS_PER_PAGE = 10;

// ============================================
// STATUTS D'ÉQUIPEMENT
// ============================================

export const EQUIPMENT_STATUS = {
    EN_FONCTIONNEMENT: "Operational",
    A_LARRET: "Stopped",
    DEGRADE: "Degraded",
    HORS_SERVICE: "Out of Service",
};

export const EQUIPMENT_STATUS_COLORS = {
    EN_FONCTIONNEMENT: "green",
    A_LARRET: "red",
    DEGRADE: "orange",
    HORS_SERVICE: "grey",
};

export const EQUIPMENT_CREATE_STEPS = [
    "General Information",
    "Equipment Model",
    "Installation Location",
];

export const EQUIPMENT_TYPES = [
    { value: "PEDAGOGIQUE", title: "Educational" },
    { value: "INFRASTRUCTURE", title: "Infrastructure" },
    { value: "MECANIQUE", title: "Mechanical" },
    { value: "ELECTRIQUE", title: "Electrical" },
    { value: "HYDRAULIQUE", title: "Hydraulic" },
    { value: "PLURITECHNIQUE", title: "Multitechnical" },
];

// ============================================
// NIVEAUX DE DÉFAILLANCE
// ============================================

export const FAILURE_STATUS = {
    EN_ATTENTE: "Pending",
    ACCEPTEE: "Accepted",
    REFUSEE: "Rejected",
    TRANSFORMEE: "Converted",
};

export const FAILURE_STATUS_COLORS = {
    EN_ATTENTE: "orange",
    ACCEPTEE: "green",
    REFUSEE: "red",
    TRANSFORMEE: "grey",
};

// ============================================
// STATUTS D'INTERVENTION (BT)
// ============================================
export const INTERVENTION_STATUS = {
    EN_ATTENTE: "Pending",
    EN_COURS: "In Progress",
    TERMINE: "Completed",
    EN_RETARD: "Overdue",
    CLOTURE: "Closed",
};

// Couleurs (tokens Vuetify) associées aux statuts de BT
export const INTERVENTION_STATUS_COLORS = {
    EN_ATTENTE: "orange",
    EN_COURS: "primary",
    TERMINE: "green",
    EN_RETARD: "red",
    CLOTURE: "grey",
};

export const INTERVENTION_TYPE = {
    PREVENTIF: "Preventive",
    CORRECTIF: "Corrective",
};

// ============================================
// Unités pour les compteurs
// ============================================
export const COUNTER_UNITS = [
  { value: 'heures', title: 'Hours' },
  { value: 'km', title: 'Kilometers' },
  { value: 'cycles', title: 'Cycles' },
  { value: 'jours', title: 'Days' },
  { value: 'unites', title: 'Units' },
  { value: 'pieces', title: 'Parts' },
  { value: 'litres', title: 'Liters' },
  { value: 'tonnes', title: 'Tonnes' }
]

// ============================================
// LOCATION TYPE DISPLAY LABELS (DB values stay unchanged)
// ============================================
export const LOCATION_TYPE_LABELS = {
  'Bâtiment': 'Building',
  'Étage': 'Floor',
  'RDC': 'Ground floor',
  'Salle': 'Room',
  'Atelier': 'Workshop',
  'Couloir': 'Corridor',
  'Extérieur': 'Outdoor',
  'Autre': 'Other',
};

export const LOCATION_TYPE_OPTIONS = Object.entries(LOCATION_TYPE_LABELS).map(
  ([value, title]) => ({ value, title })
);

// ============================================
// HEADERS DE TABLEAUX
// ============================================

export const TABLE_HEADERS = {
    /********************************
     *  DEMANDES D'INTERVENTION
     *******************************/

    FAILURES_SUPER_LIGHT: [
        {
            title: "Request #",
            align: "start",
            sortable: true,
            value: "id",
        },
        {
            title: "Description",
            align: "start",
            sortable: false,
            value: "commentaire",
        },
        {
            title: "Equipment",
            value: "equipement.designation",
            align: "center",
            sortable: false
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
    ],

    FAILURES_LIGHT: [
        {
            title: "Request #",
            align: "start",
            sortable: true,
            value: "id",
        },
        {
            title: "Description",
            align: "start",
            sortable: false,
            value: "commentaire",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
    ],

    FAILURES: [
        {
            title: "Request #",
            align: "start",
            sortable: true,
            value: "id",
        },
        {
            title: "Description",
            align: "start",
            sortable: false,
            value: "commentaire",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
        {
            title: "Equipment",
            align: "center",
            sortable: true,
            value: "equipement",
        },
    ],

    /********************************
     *  BONS DE TRAVAIL
     *******************************/

    INTERVENTIONS: [
        {
            title: "Work Order #",
            align: "center",
            sortable: true,
            value: "id",
        },
        {
            title: "Name",
            align: "start",
            sortable: true,
            value: "nom",
        },
        {
            title: "Equipment",
            align: "center",
            sortable: true,
            value: "equipement_designation",
        },
        {
            title: "Diagnosis",
            align: "center",
            sortable: true,
            value: "diagnostic",
            width: "15%",
            maxWidth: "15%",
        },
        {
            title: "Assignment Date",
            align: "center",
            sortable: true,
            value: "date_assignation",
        },
        {
            title: "Due Date",
            align: "center",
            sortable: true,
            value: "date_prevue",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
        {
            title: "Assigned To",
            align: "center",
            sortable: false,
            value: "utilisateur_assigne",
        },
    ],

    INTERVENTIONS_LIGHT: [
        {
            title: "Name",
            align: "start",
            sortable: true,
            value: "nom",
        },
        {
            title: "Equipment",
            align: "center",
            sortable: true,
            value: "equipement_designation",
        },
        {
            title: "Diagnosis",
            align: "center",
            sortable: true,
            value: "diagnostic",
            width: "15%",
            maxWidth: "15%",
        },
        {
            title: "Due Date",
            align: "center",
            sortable: true,
            value: "date_prevue",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
    ],

    INTERVENTIONS_MOBILE: [
        {
            title: "Work Order #",
            align: "start",
            sortable: true,
            value: "id",
        },
        {
            title: "Description",
            align: "start",
            sortable: true,
            value: "nom",
        },
        {
            title: "Equipment",
            align: "center",
            sortable: true,
            value: "equipement_designation",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
    ],

    /********************************
     *  ÉQUIPEMENTS
     *******************************/

    EQUIPMENTS: [
        {
            title: "Description",
            value: "modeleEquipement.nomModeleEquipement",
            sortable: true,
            align: "center",
        },
        {
            title: "Location",
            value: "lieu.nomLieu",
            sortable: true,
            align: "center",
        },
        {
            title: "Status",
            value: "statut.statutEquipement",
            sortable: true,
            align: "center",
        },
    ],

    INTERVENTIONS_EQUIPMENT: [
        {
            title: "Work Order #",
            align: "center",
            sortable: true,
            value: "id",
        },
        {
            title: "Name",
            align: "start",
            sortable: true,
            value: "nom",
        },
        {
            title: "Assignment Date",
            align: "center",
            sortable: true,
            value: "date_assignation",
        },
        {
            title: "Status",
            align: "center",
            sortable: true,
            value: "statut",
        },
        {
            title: "View",
            align: "center",
            sortable: false,
            value: "action",
        },
    ],

    COUNTER: [
        {
            title: "ID",
            value: "id",
            sortable: true,
            align: "center",
        },
        {
            title: "Counter Name",
            value: "nom",
            sortable: false,
            align: "center",
        },
        {
            title: "Current Value",
            value: "valeurCourante",
            sortable: false,
            align: "center",
        },
        {
            title: "Unit",
            value: "unite",
            sortable: false,
            align: "center",
        },
        {
            title: "Type",
            value: "type",
            sortable: false,
            align: "center",
        },
        {
            title: "View",
            value: "action",
            sortable: false,
            align: "center",
        },
    ],

    COUNTERS: [
        {
            title: "Counter Name",
            value: "nom",
            sortable: true,
            align: "center",
        },
        {
            title: "Maintenance Interval",
            value: "intervalle",
            sortable: false,
            align: "center",
        },
        {
            title: "Unit",
            value: "unite",
            sortable: false,
            align: "center",
        },
        {
            title: "Current Value",
            value: "valeurCourante",
            sortable: false,
            align: "center",
        },
        {
            title: "Last Intervention",
            value: "derniereIntervention",
            sortable: false,
            align: "center",
        },
        {
            title: "Maintenance Plan",
            value: "planMaintenance",
            sortable: false,
            align: "center",
        },
        {
            title: "Options",
            value: "options",
            sortable: false,
            align: "center",
        },
        {
            title: "Actions",
            value: "actions",
            sortable: false,
            align: "center",
        },
    ],

    CONSUMABLES: [
        {
            title: "Description",
            value: "designation",
            sortable: true,
            align: "center",
        },
        {
            title: "Manufacturer",
            value: "fabricant",
            sortable: true,
            align: "center",
        },
    ],

    /********************************
     * DOCUMENTS
     *******************************/
    DOCUMENTS: [
        {
            title: "Document",
            value: "nomDocument",
            sortable: false,
            align: "center",
        },
        {
            title: "Type",
            value: "typeDocument",
            sortable: true,
            align: "center",
        },
        {
            title: "Actions",
            value: "action",
            sortable: false,
            align: "center",
        },
    ],

    /********************************
     * DONNEES SECONDAIRES
     *******************************/
    SUPPLIERS: [
        {
            title: "Name",
            value: "nom",
            sortable: true,
            align: "center",
        },
        {
            title: "Email",
            value: "email",
            sortable: true,
            align: "center",
        },
        {
            title: "Phone",
            value: "numTelephone",
            sortable: true,
            align: "center",
        },
        {
            title: "After-Sales Service",
            value: "serviceApresVente",
            sortable: true,
            align: "center",
        },
        {
            title: "Country",
            value: "adresse.pays",
            sortable: true,
            align: "center",
        },
        {
            title: "Actions",
            value: "actions",
            sortable: false,
            align: "center",
        }
    ],

    MANUFACTURERS: [
        {
            title: "Name",
            value: "nom",
            sortable: true,
            align: "center",
        },
        {
            title: "Email",
            value: "email",
            sortable: true,
            align: "center",
        },
        {
            title: "Phone",
            value: "numTelephone",
            sortable: true,
            align: "center",
        },
        {
            title: "After-Sales Service",
            value: "serviceApresVente",
            sortable: true,
            align: "center",
        },
        {
            title: "Country",
            value: "adresse.pays",
            sortable: true,
            align: "center",
        },
        {
            title: "Actions",
            value: "actions",
            sortable: false,
            align: "center",
        }
    ],

    MODEL_EQUIPMENTS: [
        {
            title: "ID",
            value: "id",
            sortable: true,
            align: "center",
        },
        {
            title: "Model Name",
            value: "nom",
            sortable: true,
            align: "center",
        },
        {
            title: "Manufacturer",
            value: "fabricant.nom",
            sortable: true,
            align: "center",
        },
        {
            title: "View",
            value: "action",
            sortable: false,
            align: "center",
        },
    ]
};
