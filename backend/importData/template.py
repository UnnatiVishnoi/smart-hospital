"""
Génération du classeur Excel "modèle" que l'utilisateur télécharge, remplit
avec ses propres données, puis réimporte via `EquipementImportView`.

Le classeur contient un onglet par type de donnée, avec les colonnes déjà
nommées comme attendu par `importers.EquipementImporter`, et une ligne
d'exemple pré-remplie sous les en-têtes pour montrer le format attendu.
Cette ligne d'exemple est marquée par le suffixe "(EXEMPLE)" : l'import
l'ignore automatiquement (voir `importers._rows`), même si l'utilisateur
oublie de la supprimer avant d'importer son fichier.
"""

import openpyxl
from django.http import HttpResponse
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from equipement.models import Equipement, StatutEquipement

EXEMPLE_MARQUEUR = "(EXAMPLE)"

# (nom_onglet, en_tetes, ligne_exemple)
SHEET_DEFINITIONS = [
    (
        "Locations",
        ["Name *", "Location type", "Parent location", "Floor plan link"],
        [f"Mechanical Workshop {EXEMPLE_MARQUEUR}", "Workshop", "", ""],
    ),
    (
        "Manufacturers",
        [
            "Name *",
            "Email",
            "Phone",
            "After-sales service (Yes/No)",
            "Street number",
            "Street",
            "City",
            "Postal code",
            "Country",
            "Additional address info",
        ],
        [
            f"Siemens AG {EXEMPLE_MARQUEUR}", "contact@siemens.fr", "0100000000", "Yes",
            "12", "Industry Street", "Anglet", "64600", "France", "",
        ],
    ),
    (
        "Suppliers",
        [
            "Name *",
            "Email",
            "Phone",
            "After-sales service (Yes/No)",
            "Street number",
            "Street",
            "City",
            "Postal code",
            "Country",
            "Additional address info",
        ],
        [
            f"Distrelec {EXEMPLE_MARQUEUR}", "contact@distrelec.fr", "0200000000", "No",
            "5", "Suppliers Avenue", "Bayonne", "64100", "France", "",
        ],
    ),
    (
        "Families",
        ["Name *", "Parent family"],
        [f"Electric Motors {EXEMPLE_MARQUEUR}", f"Electrical Equipment {EXEMPLE_MARQUEUR}"],
    ),
    (
        "Models",
        ["Name *", "Manufacturer *"],
        [f"S7-1200 {EXEMPLE_MARQUEUR}", f"Siemens AG {EXEMPLE_MARQUEUR}"],
    ),
    (
        "Equipment",
        [
            "GMAO Code *",
            "Designation *",
            "Type",
            "Status *",
            "Location *",
            "Manufacturer",
            "Supplier",
            "Family",
            "Model",
            "Commissioning date (DD/MM/YYYY)",
            "Purchase price",
            "Serial number",
        ],
        [
            f"EQ-001 {EXEMPLE_MARQUEUR}",
            f"Column Drill {EXEMPLE_MARQUEUR}",
            "MECANIQUE",
            "EN_FONCTIONNEMENT",
            f"Mechanical Workshop {EXEMPLE_MARQUEUR}",
            f"Siemens AG {EXEMPLE_MARQUEUR}",
            f"Distrelec {EXEMPLE_MARQUEUR}",
            f"Electrical Equipment {EXEMPLE_MARQUEUR}",
            f"S7-1200 {EXEMPLE_MARQUEUR}",
            "15/03/2023",
            "1250.50",
            "FR-000123",
        ],
    ),
]


def _build_instructions_sheet(workbook):
    sheet = workbook.create_sheet(title="Instructions", index=0)
    bold = Font(bold=True)

    sheet.cell(row=1, column=1, value="How to fill in this file").font = Font(bold=True, size=14)

    regles = [
        "1. Fill in one sheet per data type (Locations, Manufacturers, Suppliers, Families, Models, Equipment).",
        "2. Columns marked with an asterisk (*) are required; all others are optional.",
        "3. If a location, manufacturer, supplier, or family listed in the Equipment sheet does not exist "
        "yet, it will be created automatically during the import.",
        "4. Do not add, rename, or delete any sheets or columns.",
        f"5. Possible values for the Type column (Equipment sheet): "
        f"{', '.join(code for code, _ in Equipement.TYPE_CHOICES)}.",
        f"6. Possible values for the Status column (Equipment sheet): "
        f"{', '.join(code for code, _ in StatutEquipement.STATUTS_CHOICES)}.",
        "7. The GMAO Code uniquely identifies each piece of equipment: re-importing a file with the same "
        "GMAO codes will not create duplicates (existing rows are ignored).",
        "8. Dates must be in DD/MM/YYYY format.",
        "9. Each sheet contains an example row (EXAMPLE) showing the expected format: "
        "it is ignored automatically during the import, even if you forget to delete it.",
        "10. For After-sales service, use Yes or No (No by default if left blank).",
        "11. The address (Street number, Street, City, Postal code, Country, Additional address info) is optional for "
        "a manufacturer or supplier: it is saved only if at least one of these fields is filled in.",
        "12. Equipment photos and associated consumables are NOT handled by this import "
        "(one is an image, the other requires quantities): add them manually afterward on the equipment record "
        "once it has been created.",
        "13. Once filled in, import this file from the Equipment page using the 'Import from Excel' button.",
    ]
    row = 3
    for ligne in regles:
        sheet.cell(row=row, column=1, value=ligne)
        row += 1

    # Tableau de référence : une ligne par colonne attendue, avec son exemple
    row += 1
    headers = ["Sheet", "Column", "Required", "Example"]
    for col_idx, header in enumerate(headers, start=1):
        cell = sheet.cell(row=row, column=col_idx, value=header)
        cell.font = bold
    row += 1

    for sheet_name, sheet_headers, exemple_row in SHEET_DEFINITIONS:
        for header, exemple_valeur in zip(sheet_headers, exemple_row):
            obligatoire = "Yes" if header.strip().endswith("*") else "No"
            colonne = header.replace("*", "").strip()
            valeur_affichee = str(exemple_valeur).replace(EXEMPLE_MARQUEUR, "").strip()
            sheet.cell(row=row, column=1, value=sheet_name)
            sheet.cell(row=row, column=2, value=colonne)
            sheet.cell(row=row, column=3, value=obligatoire)
            sheet.cell(row=row, column=4, value=valeur_affichee)
            row += 1

    for col_letter, width in (("A", 22), ("B", 40), ("C", 14), ("D", 30)):
        sheet.column_dimensions[col_letter].width = width


def generate_equipement_template():
    """Retourne une HttpResponse contenant le classeur .xlsx modèle."""
    workbook = openpyxl.Workbook()
    workbook.remove(workbook.active)  # on retire l'onglet vide créé par défaut

    header_font = Font(bold=True)
    exemple_font = Font(italic=True, color="808080")
    exemple_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

    for sheet_name, headers, exemple_row in SHEET_DEFINITIONS:
        sheet = workbook.create_sheet(title=sheet_name)
        sheet.append(headers)
        for col_idx, header in enumerate(headers, start=1):
            cell = sheet.cell(row=1, column=col_idx)
            cell.font = header_font
            sheet.column_dimensions[get_column_letter(col_idx)].width = max(len(header) + 2, 22)

        sheet.append(exemple_row)
        for col_idx in range(1, len(headers) + 1):
            cell = sheet.cell(row=2, column=col_idx)
            cell.font = exemple_font
            cell.fill = exemple_fill

    _build_instructions_sheet(workbook)

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="equipment_import_template.xlsx"'
    workbook.save(response)
    return response
