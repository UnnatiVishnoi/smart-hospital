#!/usr/bin/env python3
"""Report likely remaining French user-facing text in GIMAO sources.

Usage: python3 scripts/check_english.py
Only reports candidate lines; comments, docstrings, migrations, seed data and
known database values are ignored.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR_ACCENT = re.compile(r"[éèêëàâäçôöûüùîïÉÈÊÀÇÔÛÙÎÏ]")
FR_WORDS = re.compile(
    r"\b(?:Demandes?|Bons?\s+de\s+travail|Connexion|Déconnexion|Enregistrer|"
    r"Annuler|Supprimer|Modifier|Ajouter|Créer|Rechercher|Filtrer|Quantité|"
    r"Utilisateurs?|Mot\s+de\s+passe|Valider|Refuser|Accepter|Clôturer|Terminer|"
    r"Afficher|Veuillez|Aucun|Lieux|Fabricant|Fournisseur|Consommable|"
    r"Planification|Magasin)\b"
)
ALLOWED_DB_VALUES = (
    "Responsable GMAO", "Technicien prod", "Technicien maintenance",
    "Magasinier", "Opérateur prod", "En fonctionnement", "À l'arrêt",
    "A l'arrêt", "Dégradé", "Hors service", "En attente", "Acceptée",
    "Refusée", "Transformée", "En cours", "Terminé", "En retard",
    "Clôturé", "Préventif", "Correctif", "Pédagogique", "Mécanique",
    "Électrique", "Hydraulique", "Pluritechnique", "Compteur sans nom",
    "Général",
)


def strip_code_comments(text, is_py):
    # Remove block comments and line comments only (approximate but safe for scanning).
    if is_py:
        text = re.sub(r'("""|\'\'\')[\s\S]*?\1', '""', text)
        text = re.sub(r'^[ \t]*#.*$', '', text, flags=re.M)
    else:
        text = re.sub(r"<!--[\s\S]*?-->", "", text)
        text = re.sub(r"/\*[\s\S]*?\*/", "", text)
        text = re.sub(r"^[ \t]*//.*$", "", text, flags=re.M)
    return text


def candidate(line):
    if not (FR_ACCENT.search(line) or FR_WORDS.search(line)):
        return False
    clean = line
    for term in ALLOWED_DB_VALUES:
        clean = clean.replace(term, "")
    # Ignore pure identifier/code lines with no string literal or template text.
    if '"' not in clean and "'" not in clean and "`" not in clean and "<" not in clean:
        return False
    return bool(FR_ACCENT.search(clean) or FR_WORDS.search(clean))


def main():
    results = []
    for base, exts, is_py in [
        ("frontend/src", (".vue", ".js"), False),
        ("backend", (".py",), True),
    ]:
        for dp, dns, fns in os.walk(os.path.join(ROOT, base)):
            dns[:] = [d for d in dns if d not in ("__tests__", "migrations", "node_modules")]
            for fn in fns:
                if not fn.endswith(exts):
                    continue
                if fn in ("seed_tp_data.py", "check_english.py"):
                    continue
                path = os.path.join(dp, fn)
                text = strip_code_comments(open(path, encoding="utf-8", errors="ignore").read(), is_py)
                for i, line in enumerate(text.splitlines(), 1):
                    if candidate(line):
                        results.append((os.path.relpath(path, ROOT), i, line.strip()[:180]))
    print(f"candidate_lines={len(results)} files={len({r[0] for r in results})}")
    for path, line, text in results[:200]:
        print(f"{path}:{line}: {text}")
    if len(results) > 200:
        print(f"... {len(results) - 200} more lines")


if __name__ == "__main__":
    main()
