# Structure : nom_permission -> (description, type, permission_parente)
# type : 'affichage' | 'action'
# permission_parente : nom de la permission prérequise (str) ou None
#
# Règle : cocher un enfant coche automatiquement son parent (et ses ancêtres).
# Exemple : cocher di:archive coche di:viewDetail puis di:viewList.

perms = {
    # ── Demandes d'intervention ──────────────────────────────────────────────
    'di:viewList':    ("View the list of intervention requests",              'affichage', None),
    'di:viewDetail':  ("View intervention request details",                   'affichage', 'di:viewList'),
    'di:create':      ("Create an intervention request",                      'action',    'di:viewList'),
    'di:editAll':     ("Edit all intervention requests",                      'action',    'di:viewDetail'),
    'di:editCreated': ("Edit own intervention requests",                      'action',    'di:viewDetail'),
    'di:delete':      ("Delete an intervention request",                      'action',    'di:viewDetail'),
    'di:accept':      ("Accept an intervention request",                      'action',    'di:viewDetail'),
    'di:refuse':      ("Reject an intervention request",                      'action',    'di:viewDetail'),
    'di:transform':   ("Convert an intervention request into a work order",   'action',    'di:viewDetail'),
    'di:export':      ("Export intervention requests",                        'action',    'di:viewList'),
    'di:archive':     ("Archive an intervention request",                     'action',    'di:viewDetail'),

    # ── Bons de travail ──────────────────────────────────────────────────────
    'bt:viewList':               ("View the list of work orders",               'affichage', None),
    'bt:viewDetail':             ("View work order details",                    'affichage', 'bt:viewList'),
    'bt:create':                 ("Create a work order",                        'action',    'bt:viewList'),
    'bt:editAll':                ("Edit all work orders",                       'action',    'bt:viewDetail'),
    'bt:editAssigned':           ("Edit assigned work orders",                  'action',    'bt:viewDetail'),
    'bt:delete':                 ("Delete a work order",                        'action',    'bt:viewDetail'),
    'bt:start':                  ("Start a work order",                         'action',    'bt:viewDetail'),
    'bt:end':                    ("Close a work order",                         'action',    'bt:viewDetail'),
    'bt:refuse':                 ("Reject a work order",                        'action',    'bt:viewDetail'),
    'bt:refuseClosure':          ("Reject work order closure",                  'action',    'bt:viewDetail'),
    'bt:acceptClosure':          ("Accept work order closure",                  'action',    'bt:viewDetail'),
    'bt:acceptConsumableRequest':("Approve a consumable request",               'action',    'bt:viewDetail'),
    'bt:export':                 ("Export work orders",                         'action',    'bt:viewList'),
    'bt:archive':                ("Archive a work order",                       'action',    'bt:viewDetail'),

    # ── Équipements ──────────────────────────────────────────────────────────
    'eq:viewList':      ("View the list of equipment",                          'affichage', None),
    'eq:viewDetail':    ("View equipment details",                              'affichage', 'eq:viewList'),
    'eq:view.calendar': ("View the maintenance calendar for equipment",        'affichage', 'eq:viewDetail'),
    'eq:create':        ("Create equipment",                                    'action',    'eq:viewList'),
    'eq:edit':          ("Edit equipment",                                     'action',    'eq:viewDetail'),
    'eq:delete':        ("Delete equipment",                                   'action',    'eq:viewDetail'),
    'eq:export':        ("Export equipment",                                   'action',    'eq:viewList'),
    'eq:archive':       ("Archive equipment",                                  'action',    'eq:viewDetail'),
    'eq:document.add':   ("Add a document to equipment",                       'action',    'eq:viewDetail'),
    'eq:document.delete':("Delete a document from equipment",                  'action',    'eq:viewDetail'),
    'eq:kpi.view':        ("View maintenance KPI indicators for equipment",    'affichage', 'eq:viewDetail'),
    'eq:historique.view': ("View the status history of equipment",              'affichage', 'eq:viewDetail'),

    # ── Compteurs ────────────────────────────────────────────────────────────
    'cp:viewList':   ("View the list of counters",    'affichage', None),
    'cp:viewDetail': ("View counter details",         'affichage', 'cp:viewList'),
    'cp:create':     ("Create a counter",             'action',    'cp:viewList'),
    'cp:edit':       ("Edit a counter",               'action',    'cp:viewDetail'),
    'cp:delete':     ("Delete a counter",             'action',    'cp:viewDetail'),
    'cp:export':     ("Export counters",              'action',    'cp:viewList'),

    # ── Maintenance préventive ───────────────────────────────────────────────
    'mp:viewList':   ("View the list of preventive maintenance",  'affichage', None),
    'mp:viewDetail': ("View preventive maintenance details",      'affichage', 'mp:viewList'),
    'mp:calendar':   ("View the preventive maintenance calendar", 'affichage', 'mp:viewList'),
    'mp:create':     ("Create preventive maintenance",            'action',    'mp:viewList'),
    'mp:edit':       ("Edit preventive maintenance",              'action',    'mp:viewDetail'),
    'mp:delete':     ("Delete preventive maintenance",            'action',    'mp:viewDetail'),
    'mp:export':     ("Export preventive maintenance",            'action',    'mp:viewList'),

    # ── Stocks ───────────────────────────────────────────────────────────────
    'stock:view':             ("View stock",                            'affichage', None),
    'stock:viewReservations': ("View stock reservations",               'affichage', 'stock:view'),
    'stock:export':           ("Export stock",                          'action',    'stock:view'),
    'stock:addPurchase':      ("Record a purchase",                     'action',    'stock:view'),
    'stock:transfer':         ("Transfer stock between warehouses",    'action',    'stock:view'),

    # ── Consommables ─────────────────────────────────────────────────────────
    'cons:viewDetail': ("View consumable details",  'affichage', None),
    'cons:create':     ("Create a consumable",      'action',    'cons:viewDetail'),
    'cons:edit':       ("Edit a consumable",        'action',    'cons:viewDetail'),
    'cons:delete':     ("Delete a consumable",      'action',    'cons:viewDetail'),
    'cons:export':     ("Export consumables",       'action',    'cons:viewDetail'),
    'cons:archive':    ("Archive a consumable",     'action',    'cons:viewDetail'),

    # ── Magasins ─────────────────────────────────────────────────────────────
    'mag:viewList':   ("View the list of warehouses",    'affichage', None),
    'mag:viewDetail': ("View warehouse details",         'affichage', 'mag:viewList'),
    'mag:create':     ("Create a warehouse",             'action',    'mag:viewList'),
    'mag:edit':       ("Edit a warehouse",               'action',    'mag:viewDetail'),
    'mag:delete':     ("Delete a warehouse",             'action',    'mag:viewDetail'),
    'mag:export':     ("Export warehouses",              'action',    'mag:viewList'),
    'mag:archive':    ("Archive a warehouse",            'action',    'mag:viewDetail'),

    # ── Utilisateurs ─────────────────────────────────────────────────────────
    'user:viewList':   ("View the list of users",   'affichage', None),
    'user:viewDetail': ("View user details",        'affichage', 'user:viewList'),
    'user:create':     ("Create a user",            'action',    'user:viewList'),
    'user:edit':       ("Edit a user",              'action',    'user:viewDetail'),
    'user:disable':    ("Disable a user",           'action',    'user:viewDetail'),
    'user:enable':     ("Enable a user",            'action',    'user:viewDetail'),
    'user:delete':     ("Delete a user",            'action',    'user:viewDetail'),
    'user:export':     ("Export users",             'action',    'user:viewList'),

    # ── Rôles ────────────────────────────────────────────────────────────────
    'role:viewList':   ("View the list of roles",   'affichage', None),
    'role:viewDetail': ("View role details",        'affichage', 'role:viewList'),
    'role:create':     ("Create a role",            'action',    'role:viewList'),
    'role:edit':       ("Edit a role",              'action',    'role:viewDetail'),
    'role:delete':     ("Delete a role",            'action',    'role:viewDetail'),
    'role:export':     ("Export roles",             'action',    'role:viewList'),

    # ── Lieux ────────────────────────────────────────────────────────────────
    'loc:viewList':   ("View the list of locations",   'affichage', None),
    'loc:viewDetail': ("View location details",        'affichage', 'loc:viewList'),
    'loc:create':     ("Create a location",            'action',    'loc:viewList'),
    'loc:edit':       ("Edit a location",              'action',    'loc:viewDetail'),
    'loc:delete':     ("Delete a location",            'action',    'loc:viewDetail'),
    'loc:export':     ("Export locations",             'action',    'loc:viewList'),
    'loc:archive':    ("Archive a location",           'action',    'loc:viewDetail'),

    # ── Fournisseurs ─────────────────────────────────────────────────────────
    'sup:viewList':   ("View the list of suppliers",   'affichage', None),
    'sup:viewDetail': ("View supplier details",        'affichage', 'sup:viewList'),
    'sup:create':     ("Create a supplier",            'action',    'sup:viewList'),
    'sup:edit':       ("Edit a supplier",              'action',    'sup:viewDetail'),
    'sup:delete':     ("Delete a supplier",            'action',    'sup:viewDetail'),
    'sup:export':     ("Export suppliers",             'action',    'sup:viewList'),
    'sup:archive':    ("Archive a supplier",           'action',    'sup:viewDetail'),

    # ── Fabricants ───────────────────────────────────────────────────────────
    'man:viewList':   ("View the list of manufacturers",   'affichage', None),
    'man:viewDetail': ("View manufacturer details",        'affichage', 'man:viewList'),
    'man:create':     ("Create a manufacturer",            'action',    'man:viewList'),
    'man:edit':       ("Edit a manufacturer",              'action',    'man:viewDetail'),
    'man:delete':     ("Delete a manufacturer",            'action',    'man:viewDetail'),
    'man:export':     ("Export manufacturers",             'action',    'man:viewList'),
    'man:archive':    ("Archive a manufacturer",           'action',    'man:viewDetail'),

    # ── Modèles d'équipement ─────────────────────────────────────────────────
    'eqmod:viewList':   ("View the list of equipment models",   'affichage', None),
    'eqmod:viewDetail': ("View equipment model details",        'affichage', 'eqmod:viewList'),
    'eqmod:create':     ("Create an equipment model",           'action',    'eqmod:viewList'),
    'eqmod:edit':       ("Edit an equipment model",             'action',    'eqmod:viewDetail'),
    'eqmod:delete':     ("Delete an equipment model",           'action',    'eqmod:viewDetail'),
    'eqmod:export':     ("Export equipment models",             'action',    'eqmod:viewList'),
    'eqmod:archive':    ("Archive an equipment model",          'action',    'eqmod:viewDetail'),

    # ── Export global ────────────────────────────────────────────────────────
    'export:view': ("Access data exports", 'affichage', None),
    'export:eq': ("Export equipment", 'action', 'export:view'),
    'export:eqstatus': ("Export equipment statuses", 'action', 'export:view'),
    'export:bt': ("Export work orders", 'action', 'export:view'),
    'export:di': ("Export intervention requests", 'action', 'export:view'),
    'export:cons': ("Export consumables", 'action', 'export:view'),
    'export:histcons': ("Export consumable purchase history", 'action', 'export:view'),
    'export:stockmag': ("Export warehouse stock", 'action', 'export:view'),
    'export:mag': ("Export warehouses", 'action', 'export:view'),
    'export:histmag': ("Export warehouse issue history", 'action', 'export:view'),
    'export:logs': ("Export log history", 'action', 'export:view'),
    'export:sup': ("Export suppliers", 'action', 'export:view'),
    'export:man': ("Export manufacturers", 'action', 'export:view'),
    'export:eqmod': ("Export equipment models", 'action', 'export:view'),
    'export:lieu': ("Export locations", 'action', 'export:view'),
    'export:cp': ("Export numerical counters", 'action', 'export:view'),
    'export:seuils': ("Export counter thresholds", 'action', 'export:view'),
    'export:periodicites': ("Export periodicities", 'action', 'export:view'),
    'export:user': ("Export users", 'action', 'export:view'),

    # ── Menu ─────────────────────────────────────────────────────────────────
    'menu:view':           ("Access the navigation menu",         'affichage', None),
    'menu:dataManagement': ("Access the Data Management menu",    'affichage', None),
    'menu:calendar':       ("Access the calendar",                'affichage', None),

    # ── Dashboard ────────────────────────────────────────────────────────────
    'dash:display.di':         ("Display intervention requests on the dashboard", 'affichage', None),
    'dash:display.diCreated':  ("Display own intervention requests on the dashboard", 'affichage', None),
    'dash:display.bt':         ("Display work orders on the dashboard",         'affichage', None),
    'dash:display.btAssigned': ("Display assigned work orders on the dashboard",'affichage', None),
    'dash:display.eq':         ("Display equipment on the dashboard",           'affichage', None),
    'dash:display.mag':        ("Display warehouses on the dashboard",          'affichage', None),
    'dash:display.vertical':   ("Display the dashboard in vertical mode",       'affichage', None),
    'dash:stats.full':         ("View all statistics",                          'affichage', None),
    'dash:stats.bt':           ("View work order statistics",                   'affichage', None),
    'dash:stats.di':           ("View intervention request statistics",         'affichage', None),

    # ── SmartHospital (QR, AI assistant, predictive maintenance) ────────────
    'sh:qr.view':         ("View QR equipment labels",                          'affichage', 'eq:viewList'),
    'sh:qr.scan':         ("Scan QR codes and view equipment profile",          'affichage', 'eq:viewDetail'),
    'sh:assistant.use':   ("Use the AI Maintenance Assistant",                   'action',    'eq:viewList'),
    'sh:prediction.view': ("View predictive maintenance analytics",             'affichage', 'eq:viewList'),
    'sh:prediction.run':  ("Run predictive maintenance analysis",               'action',    'sh:prediction.view'),
    'sh:prediction.ack':  ("Acknowledge predictive recommendations",            'action',    'sh:prediction.view'),
}

perms_map = {
    "Responsable GMAO": [
        perm for perm in perms.keys() if perm not in [
            'dash:display.vertical', 'dash:display.eq', 'dash:display.mag',
            'dash:display.btAssigned', 'dash:display.diCreated',
        ]
    ],

    "Technicien prod": [
        'sh:qr.view', 'sh:qr.scan', 'sh:assistant.use', 'sh:prediction.view',
        'di:viewList', 'di:viewDetail', 'di:create', 'di:editCreated',
        'bt:viewList', 'bt:viewDetail', 'bt:start', 'bt:end', 'bt:editAssigned',
        'eq:viewList', 'eq:viewDetail', 'eq:edit', 'eq:document.add',
        'cp:viewList', 'cp:viewDetail', 'cp:edit',
        'mp:viewList', 'mp:viewDetail',
        'stock:view',
        'menu:view',
        'dash:display.eq', 'dash:display.btAssigned', 'dash:stats.bt',
    ],

    "Technicien maintenance": [
        'sh:qr.view', 'sh:qr.scan', 'sh:assistant.use', 'sh:prediction.view', 'sh:prediction.ack',
        'di:viewList', 'di:viewDetail', 'di:create', 'di:editCreated',
        'bt:viewList', 'bt:viewDetail', 'bt:start', 'bt:end', 'bt:editAssigned',
        'eq:viewList', 'eq:viewDetail', 'eq:edit', 'eq:document.add',
        'eq:view.calendar',
        'cp:viewList', 'cp:viewDetail', 'cp:edit',
        'mp:viewList', 'mp:viewDetail', 'mp:create', 'mp:edit',
        'stock:view',
        'menu:view',
        'dash:display.eq', 'dash:display.btAssigned', 'dash:stats.bt',
    ],

    "Opérateur prod": [
        'sh:qr.scan', 'sh:assistant.use',
        'di:viewList', 'di:viewDetail', 'di:create', 'di:editCreated',
        'bt:viewList', 'bt:viewDetail',
        'eq:viewList', 'eq:viewDetail',
        'dash:display.diCreated', 'dash:display.eq', 'dash:stats.di','dash:display.vertical',
    ],

    "Magasinier": [
        'bt:viewList', 'bt:viewDetail', 'bt:acceptConsumableRequest',
        'stock:view', 'stock:export', 'stock:viewReservations', 'stock:addPurchase', 'stock:transfer',
        'cons:viewDetail', 'cons:create', 'cons:edit', 'cons:delete', 'cons:export',
        'mag:viewList', 'mag:viewDetail', 'mag:create', 'mag:edit', 'mag:delete', 'mag:export',
        'dash:display.mag',
    ],
}
