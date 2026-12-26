"""
Script pour mettre à jour les compteurs calendaires avec la date du jour.
Les dates calendaires sont stockées sous forme de nombre de jours depuis 1/1/1.
"""

import datetime
from equipement.models import Compteur


def update_calendar_counters():
    """
    Met à jour tous les compteurs de type 'Calendaire' avec la date du jour
    au même format de stockage (nombre de jours depuis 1/1/1).
    """
    # Récupérer tous les compteurs calendaires
    compteurs_calendaires = Compteur.objects.filter(type='Calendaire', equipement__archive=False)
    
    if not compteurs_calendaires.exists():
        print("No calendar counters found.")
        return
    
    # Calculer le nombre de jours depuis 1/1/1 jusqu'à aujourd'hui
    base_date = datetime.datetime(1, 1, 1)
    aujourd_hui = datetime.datetime.now()
    jours_ecoules = (aujourd_hui - base_date).days
    
    print(f"Base date: {base_date}")
    print(f"Today: {aujourd_hui}")
    print(f"Days elapsed: {jours_ecoules}")
    print(f"Number of counters to update: {compteurs_calendaires.count()}")
    print("-" * 60)
    
    # Mettre à jour chaque compteur
    compteurs_updates = []
    for compteur in compteurs_calendaires:
        ancien_val = compteur.valeurCourante
        compteur.valeurCourante = jours_ecoules
        compteurs_updates.append(compteur)
        
        print(f"Counter {compteur.id} ({compteur.nomCompteur}) - {compteur.equipement.designation}")
        print(f"  Old value: {ancien_val}")
        print(f"  New value: {jours_ecoules}")
    
    # Sauvegarder tous les compteurs
    Compteur.objects.bulk_update(compteurs_updates, ['valeurCourante'], batch_size=100)
    
    print("-" * 60)
    print(f"✓ {len(compteurs_updates)} calendar counter(s) updated successfully!")
    print("-" * 60)



if __name__ == '__main__':
    update_calendar_counters()
