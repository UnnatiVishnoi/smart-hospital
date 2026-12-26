import json
import datetime
from decimal import Decimal
from django.db.models import Prefetch
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from django.db import transaction
from django.utils import timezone
from django.shortcuts import get_object_or_404

# Models
from maintenance.models import DemandeIntervention, BonTravail
from donnees.models import Document
from stock.models import Consommable
from equipement.models import *
from utilisateur.models import Utilisateur, Log

# Serializers
from equipement.api.serializers import (
    EquipementSerializer,
    StatutEquipementSerializer,
    ConstituerSerializer,
    ModeleEquipementSerializer,
    CompteurSerializer,
    FamilleEquipementSerializer,
    EquipementAffichageSerializer,
    EquipementCreateSerializer,
    DeclenchementSerializer
)

from maintenance.models import (
    PlanMaintenance,
    PlanMaintenanceConsommable,
    PlanMaintenanceDocument,
    DemandeInterventionDocument,
    BonTravailDocument,
)
from donnees.models import Lieu, Document, Fabricant, Fournisseur
from gimao.viewsets import GimaoModelViewSet
from gimao.mixins import ArchivableViewSetMixin
from gimao.pagination import LargePagination


class EquipementListPagination(LargePagination):
    pass


class EquipementViewSet(ArchivableViewSetMixin, GimaoModelViewSet):
    """
    CRUD sur les équipements physiques avec filtrage avancé.

    Filtres disponibles (query params) :
        lieu_ids   — liste d'IDs séparés par des virgules (ex: lieu_ids=1,2,3).
        search     — recherche sur reference, designation, numSerie, lieu, modele.

    Actions custom :
        PATCH /api/equipements/{id}/set-archive/      — archive l'équipement et clôture tous ses BT/DI associés.
        GET   /api/equipements/{id}/historique_statuts/ — historique chronologique des changements de statut.
        GET   /api/equipements/{id}/kpi/              — indicateurs MTBF, MTTR, nombre de pannes.
        POST  /api/equipements/{id}/add_document/     — attache un fichier à l'équipement.
    """
    queryset = Equipement.objects.select_related("lieu", "modele").prefetch_related(
        Prefetch(
            "documents",
            queryset=Document.objects.only("id"),
        ),
        Prefetch(
            "statuts",
            queryset=StatutEquipement.objects.only(
                "id",
                "statut",
                "dateChangement",
                "equipement_id",
            ).order_by("-dateChangement"),
            to_attr="prefetched_statuts",
        )
    )
    pagination_class = EquipementListPagination
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["reference", "designation", "numSerie", "lieu__nomLieu", "modele__nom"]
    ordering_fields = ["id", "reference", "designation", "dateCreation"]
    ordering = ["designation", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()

        lieu_ids = self.request.query_params.get("lieu_ids")
        if lieu_ids:
            ids = [int(value) for value in lieu_ids.split(",") if value.strip().isdigit()]
            if ids:
                queryset = queryset.filter(lieu_id__in=ids)

        modele_ids = self.request.query_params.get("modele_ids")
        if modele_ids:
            ids = [int(value) for value in modele_ids.split(",") if value.strip().isdigit()]
            if ids:
                queryset = queryset.filter(modele_id__in=ids)

        return queryset

    def get_serializer_class(self):
        if self.action == 'create':
            return EquipementCreateSerializer
        return EquipementSerializer

    @action(detail=True, methods=['patch'], url_path='set-archive')
    @transaction.atomic
    def set_archive(self, request, pk=None):
        """Surcharge pour clôturer tous les bons de travail liés lors de l'archivage"""
        response = super().set_archive(request, pk=pk)
        print(f"Archiving")
        
        if response.status_code == status.HTTP_200_OK:
            instance = self.get_object()
            if instance.archive:
                print(f"Instance: {instance}")
                from maintenance.models import BonTravail, DemandeIntervention
                from django.utils import timezone
                
                # Archiver toutes les demandes d'interventions liées
                dis_a_archiver = DemandeIntervention.objects.filter(equipement=instance)
                for di in dis_a_archiver:
                    di.archive = True
                    di.save(update_fields=['archive'])

                # Tous les bons de travail liés (via les demandes d'intervention) prennent le statut 'TERMINE'
                bons_a_terminer = BonTravail.objects.filter(
                    demande_intervention__equipement=instance
                )
                
                for bt in bons_a_terminer:
                    bt.statut = 'TERMINE' if bt.statut != 'CLOTURE' else bt.statut
                    bt.date_fin = timezone.now()
                    bt.archive = True
                    bt.save(update_fields=['statut', 'date_fin', 'archive'])
                
        return response

    @action(detail=True, methods=['get'], url_path='historique_statuts')
    def historique_statuts(self, request, pk=None):
        """
        Retourne l'historique chronologique des statuts d'un équipement.
        Chaque entrée contient le statut et sa date de changement.
        Le frontend calcule ensuite les plages (du statut N au statut N+1).
        """
        equipement = self.get_object()
        statuts = (
            StatutEquipement.objects
            .filter(equipement=equipement)
            .order_by('dateChangement')
            .values('statut', 'dateChangement')
        )
        return Response(list(statuts))

    @action(detail=True, methods=['get'])
    def kpi(self, request, pk=None):
        """
        Calcule les indicateurs de maintenance corrective pour un équipement :
        - Nombre de pannes (DI confirmées)
        - MTBF en heures (temps moyen entre deux pannes)
        - MTTR en heures (temps moyen de réparation)
        """
        equipement = self.get_object()
        today = timezone.now()

        # ── Nombre de pannes ────────────────────────────────────────────────
        # On considère qu'une panne est confirmée dès que la DI est ACCEPTEE
        # ou TRANSFORMEE (transformée en BT correctif).
        pannes = DemandeIntervention.objects.filter(
            equipement=equipement,
            statut__in=['ACCEPTEE', 'TRANSFORMEE'],
            archive=False
        ).order_by('date_creation')

        nombre_pannes = pannes.count()

        # ── MTBF (Mean Time Between Failures) ───────────────────────────────
        # Formule : durée totale observée ÷ nombre de pannes, exprimée en heures
        # Point de départ : dateMiseEnService, ou à défaut la première DI
        mtbf_heures = None
        if nombre_pannes > 0:
            date_debut_observation = (
                equipement.dateMiseEnService
                or pannes.first().date_creation
            )
            duree_totale_heures = (today - date_debut_observation).total_seconds() / 3600
            if duree_totale_heures > 0:
                mtbf_heures = round(duree_totale_heures / nombre_pannes, 1)

        # ── MTTR (Mean Time To Repair) ───────────────────────────────────────
        # Formule : moyenne de (date_fin - date_debut) sur les BT correctifs terminés,
        # exprimée en heures. On ignore les BT sans date_debut ou date_fin.
        mttr_heures = None
        bts_termines = BonTravail.objects.filter(
            demande_intervention__equipement=equipement,
            type='CORRECTIF',
            statut__in=['TERMINE', 'CLOTURE'],
            date_debut__isnull=False,
            date_fin__isnull=False,
            archive=False
        )

        if bts_termines.exists():
            durees = [
                (bt.date_fin - bt.date_debut).total_seconds() / 3600
                for bt in bts_termines
                if bt.date_fin >= bt.date_debut
            ]
            if durees:
                mttr_heures = round(sum(durees) / len(durees), 1)

        return Response({
            'nombre_pannes': nombre_pannes,
            'mtbf_heures':   mtbf_heures,
            'mttr_heures':   mttr_heures,
        })

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def add_document(self, request, pk=None):
        """Ajoute un document directement lié à l'équipement"""
        equipement = self.get_object()
        uploaded_file = request.FILES.get('file')
        nom = request.data.get('nomDocument', '').strip()
        type_id = request.data.get('typeDocument_id')

        if not uploaded_file:
            return Response({'error': 'File required'}, status=status.HTTP_400_BAD_REQUEST)
        if not type_id:
            return Response({'error': 'Document type required'}, status=status.HTTP_400_BAD_REQUEST)

        document = Document.objects.create(
            nomDocument=nom or uploaded_file.name,
            typeDocument_id=type_id,
            cheminAcces=uploaded_file
        )
        DocumentEquipement.objects.create(equipement=equipement, document=document)

        return Response({'id': document.id, 'nomDocument': document.nomDocument}, status=status.HTTP_201_CREATED)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Création d'un nouvel équipement"""
        data = dict(request.data)
        print('Equipment creation request data:')
        print(data)
        
        # Extraire les valeurs uniques des listes
        for key, value in data.items():
            if isinstance(value, list) and len(value) == 1:
                data[key] = value[0]

        # Normalisation
        if "lieu" in data:
            lieu_value = data["lieu"]
            if isinstance(lieu_value, str):
                try:
                    lieu_obj = json.loads(lieu_value)
                    data["lieu"] = lieu_obj["id"]
                except (TypeError, ValueError, KeyError):
                    pass
            elif isinstance(lieu_value, dict):
                data["lieu"] = lieu_value["id"]

        for field in ["consommables", "compteurs", "plansMaintenance"]:
            if field in data and isinstance(data[field], str):
                data[field] = json.loads(data[field])

        # Validation serializer
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)

        # Récupération de l'utilisateur créateur
        utilisateur = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            try:
                utilisateur = Utilisateur.objects.filter(nomUtilisateur=request.user.username).first()
                if not utilisateur and hasattr(request.user, 'utilisateur'):
                     utilisateur = request.user.utilisateur
            except:
                pass
        
        if not utilisateur and "createurEquipement" in data and data["createurEquipement"]:
            try:
                utilisateur = Utilisateur.objects.get(id=data["createurEquipement"])
            except Utilisateur.DoesNotExist:
                utilisateur = None
        
        if not utilisateur:
            return Response(
                {"error": "User not authenticated or not found"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Récupération des dépendances
        modele_id = data.get("modeleEquipement")
        modele = ModeleEquipement.objects.get(id=modele_id) if modele_id else None
        fabricant = Fabricant.objects.get(id=data["fabricant"])
        fournisseur = Fournisseur.objects.get(id=data["fournisseur"])
        famille = FamilleEquipement.objects.get(id=data["famille"])
        lieu = Lieu.objects.get(id=data["lieu"])

        # Création de l'équipement
        equipement = Equipement.objects.create(
            reference=data["reference"],
            designation=data["designation"],
            dateMiseEnService=data.get("dateMiseEnService"),
            prixAchat=data.get("prixAchat", 0),
            createurEquipement=utilisateur,
            lieu=lieu,
            modele=modele,
            famille=famille,
            fournisseur=fournisseur,
            fabricant=fabricant,
            numSerie=data.get("numSerie", ""),
            type=data.get("type") or None,
            lienImage=data.get("lienImageEquipement")
        )

        # Statut
        statut = data.get("statut") 
        if statut:
            StatutEquipement.objects.create(
                equipement=equipement,
                statut=statut,
                dateChangement=timezone.now()
            )

        # Consommables
        for consommable_id in data.get("consommables", []):
            Constituer.objects.create(
                equipement=equipement,
                consommable_id=consommable_id
            )

        # Créer les compteurs (sans les plans de maintenance)
        compteurs_crees = []
        for cp in data.get("compteurs", []):
            compteur = Compteur.objects.create(
                equipement=equipement,
                nomCompteur=cp["nom"],
                valeurCourante=cp.get("valeurCourante", 0),
                unite=cp.get("unite", "heures"),
                estPrincipal=cp.get("estPrincipal", False),
                type=cp.get("type", "Numérique")
            )
            compteurs_crees.append(compteur)

        # Créer les plans de maintenance (qui référencent les compteurs par index)
        for pm_index, pm_data in enumerate(data.get("plansMaintenance", [])):
            compteur_index = pm_data.get("compteurIndex")
            if compteur_index is None or compteur_index >= len(compteurs_crees):
                continue
            
            compteur = compteurs_crees[compteur_index]
            
            # Créer le plan de maintenance
            plan = PlanMaintenance.objects.create(
                equipement=equipement,
                nom=pm_data.get("nom", f"Plan {compteur.nomCompteur}"),
                type_plan_maintenance_id=pm_data.get("type_id"),
                commentaire=pm_data.get("description", ""),
                necessiteHabilitationElectrique=pm_data.get("necessiteHabilitationElectrique", False),
                necessitePermisFeu=pm_data.get("necessitePermisFeu", False)
            )

            # Créer le lien Declencher entre le compteur et le plan
            seuil = pm_data.get("seuil", {})
            self.create_declencher(compteur, plan, seuil)

            # Consommables du plan
            for consommable_data in pm_data.get("consommables", []):
                # Support pour nouveau format {consommable_id, quantite_necessaire}
                if isinstance(consommable_data, dict):
                    consommable_id = consommable_data.get('consommable_id')
                    quantite = consommable_data.get('quantite_necessaire', 1)
                else:
                    # Format ancien (simple ID)
                    consommable_id = consommable_data
                    quantite = 1
                
                if consommable_id:
                    PlanMaintenanceConsommable.objects.create(
                        plan_maintenance=plan,
                        consommable_id=consommable_id,
                        quantite_necessaire=quantite
                    )

            # Documents du plan (upload via FormData)
            documents_data = pm_data.get("documents", []) or []
            for doc_index, doc_data in enumerate(documents_data):
                file_key = f"pm_{pm_index}_document_{doc_index}"
                uploaded_file = request.FILES.get(file_key)
                if not uploaded_file:
                    return Response(
                        {"error": f"Missing file for document #{doc_index + 1} (expected key: {file_key})"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                doc_data = doc_data or {}

                nom_document = doc_data.get("titre")
                if not nom_document:
                    # fallback minimal : nom réel du fichier uploadé
                    nom_document = uploaded_file.name

                type_document_id = doc_data.get("type")
                try:
                    type_document_id = int(type_document_id)
                except (TypeError, ValueError):
                    return Response(
                        {"error": f"Invalid document type for document '{nom_document}'"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                document = Document.objects.create(
                    nomDocument=nom_document,
                    typeDocument_id=type_document_id,
                    cheminAcces=uploaded_file
                )

                PlanMaintenanceDocument.objects.create(
                    plan_maintenance=plan,
                    document=document
                )

        return Response(
            EquipementSerializer(equipement).data,
            status=status.HTTP_201_CREATED
        )


    def getFormattedCounterValue(self, counter):
        if counter["type"] == "Calendaire":
            return self.formatFromDateToDays(counter["valeurCourante"])
        else:
            try:
                return float(counter["valeurCourante"])
            except ValueError:
                return 0

    
    def create_declencher(self, compteur, plan, seuil_data):

        est_glissant = seuil_data.get("estGlissant", False)

        ecart = float(seuil_data.get("ecartInterventions", 0))
        if compteur.type == 'Calendaire':
            print("Creating a calendar threshold")
            # Dates en jours
            derniere = self.formatFromDateToDays(
                seuil_data.get("derniereIntervention")
            )

            prochaine = self.formatFromDateToDays(
                seuil_data.get("prochaineMaintenance")
            )


        else:
            derniere = float(seuil_data.get("derniereIntervention", 0))
            prochaine = derniere + ecart

        Declencher.objects.create(
            compteur=compteur,
            planMaintenance=plan,
            derniereIntervention=derniere,
            prochaineMaintenance=prochaine,
            ecartInterventions=ecart,
            estGlissant=est_glissant
        )


    def formatFromDateToDays(self, date_str):
        try:
            date_value = datetime.datetime.strptime(date_str, '%Y-%m-%d')
            base_date = datetime.datetime(1, 1, 1)  # Date de référence
            delta = date_value - base_date
            print(f"Converting date {date_str} to days: {delta.days}")
            return delta.days
        except Exception:
            print(f"Error converting date {date_str}, returning 0")
            return 0
    
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        """
        Mise à jour d'un équipement - seulement les changements sont envoyés
        """
        equipement = self.get_object()
        
        # -------------------------
        # Récupération des données
        # -------------------------
        data = dict(request.data)
        
        # Extraire les valeurs uniques des listes
        for key, value in data.items():
            if isinstance(value, list) and len(value) == 1:
                data[key] = value[0]

        # Récupérer les changements
        changes_data = data.get("changes")
        if not changes_data:
            return Response(
                {"error": "No change data provided"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            changes = json.loads(changes_data)
        except json.JSONDecodeError:
            return Response(
                {"error": "Invalid JSON format for changes"},
                status=status.HTTP_400_BAD_REQUEST
            )

        print('Request data:')
        print(f"  Changes: {changes}")
        print(f"  Files: {list(request.FILES.keys())}")

        # -------------------------
        # Traitement des modifications
        # -------------------------

        # 1. Mise à jour des champs simples de l'équipement
        simple_fields = ['numSerie', 'reference', 'designation', 'dateMiseEnService',
                        'prixAchat', 'modeleEquipement', 'fournisseur', 'fabricant',
                        'famille', 'lieu', 'statut', 'type']
        
        has_updates = False

        for field in simple_fields:
            if field in changes:
                modification = changes[field]
                nouveau = modification.get('nouvelle')
                
                if field == 'lieu' and isinstance(nouveau, dict):
                    nouveau = nouveau.get('id')
                
                # Appliquer la modification
                if field == 'lieu' and nouveau:
                    try:
                        equipement.lieu = Lieu.objects.get(id=nouveau)
                        has_updates = True
                    except Lieu.DoesNotExist:
                        pass
                
                elif field == 'statut' and nouveau:
                    dernier_statut = equipement.statuts.order_by('-dateChangement').first()
                    ancien_statut = dernier_statut.statut if dernier_statut else None
                    
                    if ancien_statut != nouveau:
                        StatutEquipement.objects.create(
                            equipement=equipement,
                            statut=nouveau,
                            dateChangement=timezone.now()
                        )
                
                elif field == 'modeleEquipement' and nouveau:
                    try:
                        equipement.modele = ModeleEquipement.objects.get(id=nouveau)
                        has_updates = True
                    except ModeleEquipement.DoesNotExist:
                        pass
                
                elif field == 'fabricant' and nouveau:
                    try:
                        equipement.fabricant = Fabricant.objects.get(id=nouveau)
                        has_updates = True
                    except Fabricant.DoesNotExist:
                        pass
                
                elif field == 'fournisseur' and nouveau:
                    try:
                        equipement.fournisseur = Fournisseur.objects.get(id=nouveau)
                        has_updates = True
                    except Fournisseur.DoesNotExist:
                        pass
                
                elif field == 'famille' and nouveau:
                    try:
                        equipement.famille = FamilleEquipement.objects.get(id=nouveau)
                        has_updates = True
                    except FamilleEquipement.DoesNotExist:
                        pass
                
                elif field in ['numSerie', 'reference', 'designation', 'dateMiseEnService', 'prixAchat', 'type']:
                    ancien_val = getattr(equipement, field, None)
                    if str(ancien_val) != str(nouveau):
                        setattr(equipement, field, nouveau)
                        has_updates = True

        # 2. Consommables
        if 'consommables' in changes:
            modification = changes['consommables']
            
            # Détecter les ajouts et suppressions
            ajoutes = modification.get('ajoutes', [])
            retires = modification.get('retires', [])
            
            if ajoutes or retires:
                if retires:
                    equipement.constituer_set.filter(consommable_id__in=retires).delete()
                
                for consommable_id in ajoutes:
                    Constituer.objects.create(
                        equipement=equipement,
                        consommable_id=consommable_id
                    )

        # 3. Image
        if 'lienImageEquipement' in request.FILES:
            uploaded_file = request.FILES['lienImageEquipement']
            if equipement.lienImage:
                try:
                    equipement.lienImage.delete(save=False)
                except:
                    pass
            equipement.lienImage = uploaded_file
            has_updates = True

        if has_updates:
            equipement.save()

        return Response(
            EquipementSerializer(equipement).data,
            status=status.HTTP_200_OK
        )

    def _update_compteur_from_changes(self, compteur, modifications, request):
        """Met à jour un compteur existant"""
        print(f"Updating counter {compteur.id} with changes: {modifications}")
        
        # Mapping des champs du frontend vers le modèle Compteur
        field_mapping = {
            'nom': 'nomCompteur',
            'valeurCourante': 'valeurCourante',
            'unite': 'unite',
            'estPrincipal': 'estPrincipal',
            'type': 'type'
        }
        
        # Mise à jour des champs simples du compteur
        for field, model_field in field_mapping.items():
            if field in modifications:
                field_data = modifications[field]
                nouvelle_valeur = field_data.get('nouvelle')
                if nouvelle_valeur is not None:
                    old_value = getattr(compteur, model_field)
                    if str(old_value) != str(nouvelle_valeur):
                        setattr(compteur, model_field, nouvelle_valeur)
                        print(f"  {field}: {old_value} -> {nouvelle_valeur}")
        
        compteur.save()
        
        # Gérer les modifications du seuil (Declencher)
        seuil_fields = ['derniereIntervention', 'intervalle', 'estGlissant']
        if any(f in modifications for f in seuil_fields):
            print(f"  Threshold change detected")
            self._update_declencher_from_changes(compteur, modifications, request)
        
        # Gérer le plan de maintenance si présent dans les modifications
        plan_keys = [k for k in modifications.keys() if k.startswith('planMaintenance') or k in ['habElec', 'permisFeu', 'description']]
        if plan_keys:
            print(f"  Maintenance plan change: {plan_keys}")
            self._update_plan_maintenance_from_changes(compteur, modifications, request)

    def _update_declencher_from_changes(self, compteur, modifications, request):
        """Met à jour le seuil Declencher d'un compteur"""
        print(f"Updating threshold for counter {compteur.id}")

        def to_float(value, default=0.0):
            try:
                return float(value)
            except (TypeError, ValueError):
                return default

        def to_int(value, default=0):
            try:
                return int(float(value))
            except (TypeError, ValueError):
                return default
        
        # Récupérer le premier Declencher (normalement il n'y en a qu'un par compteur)
        declencher = compteur.declenchements.first()
        
        if not declencher:
            print("  No threshold found, creating a new one")
            # Si pas de Declencher, en créer un
            declencher = Declencher.objects.create(
                compteur=compteur,
                derniereIntervention=0,
                ecartInterventions=0,
                prochaineMaintenance=0,
                estGlissant=False
            )
        
        # Mise à jour des champs du Declencher
        if 'derniereIntervention' in modifications:
            nouvelle_valeur = modifications['derniereIntervention'].get('nouvelle')
            if nouvelle_valeur is not None:
                declencher.derniereIntervention = to_int(nouvelle_valeur)
                print(f"  derniereIntervention: -> {nouvelle_valeur}")
        
        ecart_key = 'intervalle' if 'intervalle' in modifications else 'ecartInterventions' if 'ecartInterventions' in modifications else None
        if ecart_key:
            nouvelle_valeur = modifications[ecart_key].get('nouvelle')
            if nouvelle_valeur is not None:
                declencher.ecartInterventions = to_float(nouvelle_valeur)
                print(f"  ecartInterventions: -> {nouvelle_valeur}")
        
        if 'estGlissant' in modifications:
            nouvelle_valeur = modifications['estGlissant'].get('nouvelle')
            if nouvelle_valeur is not None:
                declencher.estGlissant = bool(nouvelle_valeur)
                print(f"  estGlissant: -> {nouvelle_valeur}")
        
        # Recalculer la prochaine maintenance
        declencher.prochaineMaintenance = to_float(declencher.derniereIntervention) + to_float(declencher.ecartInterventions)
        print(f"  prochaineMaintenance calculated: {declencher.prochaineMaintenance}")
        
        declencher.save()

    def _update_plan_maintenance_from_changes(self, compteur, modifications, request):
        """Met à jour le plan de maintenance d'un compteur"""
        print(f"Processing maintenance plan for counter {compteur.id}")
        
        # Récupérer le Declencher pour trouver le PlanMaintenance associé
        declencher = compteur.declenchements.first()
        
        if not declencher or not declencher.planMaintenance:
            print("  No maintenance plan found, creating a new one")
            # Créer un nouveau plan de maintenance
            plan = PlanMaintenance.objects.create(
                equipement=compteur.equipement,
                nom="New plan",
                type_plan_maintenance_id=1  # Type par défaut, à ajuster selon vos besoins
            )
            
            # Créer ou mettre à jour le Declencher pour lier le compteur au plan
            if not declencher:
                Declencher.objects.create(
                    compteur=compteur,
                    planMaintenance=plan,
                    derniereIntervention=0,
                    ecartInterventions=0,
                    prochaineMaintenance=0,
                    estGlissant=False
                )
            else:
                declencher.planMaintenance = plan
                declencher.save()
        else:
            plan = declencher.planMaintenance
        
        # Mise à jour du nom
        if 'planMaintenance.nom' in modifications:
            new_name = modifications['planMaintenance.nom'].get('nouvelle')
            if new_name and plan.nom != new_name:
                print(f"  Plan name: {plan.nom} -> {new_name}")
                plan.nom = new_name
        
        # Mise à jour du type
        if 'planMaintenance.type' in modifications:
            new_type = modifications['planMaintenance.type'].get('nouvelle')
            if new_type and plan.type_plan_maintenance_id != new_type:
                print(f"  Plan type: {plan.type_plan_maintenance_id} -> {new_type}")
                plan.type_plan_maintenance_id = new_type
        
        # Mise à jour du commentaire (description)
        if 'description' in modifications:
            new_desc = modifications['description'].get('nouvelle')
            if new_desc is not None:
                print(f"  Comment: {plan.commentaire} -> {new_desc}")
                plan.commentaire = new_desc
        
        # Mise à jour de l'habilitation électrique
        if 'habElec' in modifications:
            new_val = modifications['habElec'].get('nouvelle')
            if new_val is not None:
                print(f"  Electrical certification: {plan.necessiteHabilitationElectrique} -> {new_val}")
                plan.necessiteHabilitationElectrique = bool(new_val)
        
        # Mise à jour du permis feu
        if 'permisFeu' in modifications:
            new_val = modifications['permisFeu'].get('nouvelle')
            if new_val is not None:
                print(f"  Fire permit: {plan.necessitePermisFeu} -> {new_val}")
                plan.necessitePermisFeu = bool(new_val)
        
        # Mise à jour des consommables
        if 'planMaintenance.consommables' in modifications:
            consommables_data = modifications['planMaintenance.consommables']
            nouveaux_consommables = consommables_data.get('nouvelle', [])
            ajoutes = consommables_data.get('ajoutes', [])
            retires = consommables_data.get('retires', [])
            
            print(f"  Consumables: {len(nouveaux_consommables)} total, {len(ajoutes)} added, {len(retires)} removed")
            
            # Supprimer les consommables retirés
            if retires:
                plan.planmaintenanceconsommable_set.filter(consommable_id__in=retires).delete()
            
            # Ajouter les nouveaux consommables
            for consommable_id in ajoutes:
                # Chercher la quantité dans les données complètes
                quantite = 1  # Valeur par défaut
                for conso in nouveaux_consommables:
                    # Support pour nouveau format {consommable_id, quantite_necessaire}
                    if isinstance(conso, dict):
                        conso_id = conso.get('consommable_id') or conso.get('consommable')
                        if conso_id == consommable_id:
                            quantite = conso.get('quantite_necessaire') or conso.get('quantite', 1)
                            break
                
                PlanMaintenanceConsommable.objects.create(
                    plan_maintenance=plan,
                    consommable_id=consommable_id,
                    quantite_necessaire=quantite
                )
        
        # Mise à jour des documents
        if 'planMaintenance.documents' in modifications:
            documents_data = modifications['planMaintenance.documents']
            nouveaux_documents = documents_data.get('nouvelle', [])
            anciens_documents = documents_data.get('ancienne', [])
            
            print(f"  Documents: {len(nouveaux_documents)} new, {len(anciens_documents)} old")
            
            # Créer un mapping pour trouver les fichiers
            file_mapping = {}
            for key, file in request.FILES.items():
                if key.startswith('document_'):
                    # Extraire les métadonnées
                    meta_key = f"{key}_meta"
                    if meta_key in request.data:
                        try:
                            meta = json.loads(request.data[meta_key])
                            compteur_id = meta.get('compteurId')
                            doc_index = meta.get('documentIndex')
                            
                            if compteur_id == compteur.id:
                                file_mapping[doc_index] = file
                        except json.JSONDecodeError:
                            continue
            
            # Pour chaque nouveau document
            for i, doc_data in enumerate(nouveaux_documents):
                if not isinstance(doc_data, dict):
                    continue
                
                # Vérifier si c'est un document existant qui a un fichier à mettre à jour
                file_to_use = file_mapping.get(i)
                
                if file_to_use:
                    # Créer un nouveau document avec le fichier
                    document = Document.objects.create(
                        nomDocument=doc_data.get('titre', file_to_use.name),
                        cheminAcces=file_to_use,
                        typeDocument_id=doc_data.get('type', 1)
                    )
                    
                    # Lier au plan de maintenance
                    PlanMaintenanceDocument.objects.create(
                        plan_maintenance=plan,
                        document=document
                    )
                    print(f"  Document added: {document.nomDocument}")
                
                elif 'titre' in doc_data and 'type' in doc_data:
                    # Document sans fichier (métadonnées seulement)
                    # C'est peut-être un document qui existait déjà
                    print(f"Metadata-only document: {doc_data.get('titre')}")
        
        plan.save()



class StatutEquipementViewSet(GimaoModelViewSet):
    """Enregistrement des changements de statut d'un équipement. Utilisé en lecture pour construire la timeline."""
    queryset = StatutEquipement.objects.all()
    serializer_class = StatutEquipementSerializer


class ConstituerViewSet(GimaoModelViewSet):
    """Liaison équipement–consommable : déclare qu'un consommable est utilisé par un équipement."""
    queryset = Constituer.objects.all()
    serializer_class = ConstituerSerializer


class ModeleEquipementViewSet(GimaoModelViewSet):
    """CRUD sur les modèles d'équipements. La création gère l'association avec le fabricant."""
    queryset = ModeleEquipement.objects.all()
    serializer_class = ModeleEquipementSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Création d'un nouveau modèle d'équipement"""
        data = request.data
        print(f"Data received for model creation: {data}")
        
        # Extraire le nom et le fabricant_id
        nom = data.get('nom')
        fabricant_id = data.get('fabricant')
        
        if not nom:
            return Response(
                {"error": "Model name is required"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not fabricant_id:
            return Response(
                {"error": "Manufacturer is required"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Créer le modèle
        try:
            modele = ModeleEquipement.objects.create(
                nom=nom,
                fabricant_id=fabricant_id
            )
            
            # Retourner le modèle créé avec le serializer
            serializer = self.get_serializer(modele)
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            print(f"Error creating model: {str(e)}")
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        """Mise à jour d'un modèle d'équipement - gère aussi les consommables associés"""
        modele = self.get_object()
        data = request.data
        print(f"Data received: {data}")
        
        changes = data
        print(f"Changes: {changes}")
        
        
        # Mise à jour des champs du modèle
        if 'nom' in changes:
            field_data = changes['nom']
            nouvelle_valeur = field_data.get('nouvelle')
            ancienne_valeur = field_data.get('ancienne')
                        
            if nouvelle_valeur is not None:
                old_value = modele.nom
                
                if str(old_value) != str(nouvelle_valeur):
                    modele.nom = nouvelle_valeur

        
        if 'fabricant' in changes:
            field_data = changes['fabricant']
            nouvelle_valeur = field_data.get('nouvelle')
            ancienne_valeur = field_data.get('ancienne')
                        
            if nouvelle_valeur is not None:
                old_value = modele.fabricant_id
                
                if old_value != nouvelle_valeur:
                    modele.fabricant_id = nouvelle_valeur
        
        # Vérifier s'il y a eu des changements (excluant 'user')
        has_changes = any(key in changes for key in ['nom', 'fabricant'])
        
        if has_changes:
            modele.save()

        return Response(
            ModeleEquipementSerializer(modele).data,
            status=status.HTTP_200_OK
        )


class CompteurViewSet(GimaoModelViewSet):
    """
    CRUD sur les compteurs de maintenance d'un équipement.

    La création accepte un payload JSON imbriqué (``compteur`` + ``plan_maintenance`` + ``seuil``
    optionnel) pour créer en une seule requête le compteur, son plan de maintenance et son seuil
    de déclenchement. Les compteurs de type ``Calendaire`` stockent leurs valeurs comme numéros
    de jour ordinaux Python (``date.toordinal()``).
    """
    queryset = Compteur.objects.all()
    serializer_class = CompteurSerializer

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """Création d'un nouveau compteur avec plan de maintenance optionnel"""
        try:
            # Parser les données JSON du compteur
            compteur_data = json.loads(request.data.get('compteur', '{}'))

            print(f"Data received for counter creation: {compteur_data}")
            
            # Vérifier que l'équipement est fourni
            equipement_id = compteur_data.get('equipement')
            if not equipement_id:
                return Response(
                    {"error": "Equipment ID is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Récupérer l'équipement
            try:
                equipement = Equipement.objects.get(id=equipement_id)
            except Equipement.DoesNotExist:
                return Response(
                    {"error": "Equipment not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Traiter le cas ou on a une date
            if compteur_data.get('type') == 'Calendaire' and 'valeurCourante' in compteur_data:
                valeurCourante = self.formatFromDateToDays(compteur_data.get('valeurCourante'))
            else:
                # sinon convertir en nombre
                try:
                    valeurCourante = float(compteur_data.get('valeurCourante', 0))
                except (ValueError, TypeError):
                    valeurCourante = 0


            
            # Créer le compteur
            compteur = Compteur.objects.create(
                equipement=equipement,
                nomCompteur=compteur_data.get('nom', ''),
                valeurCourante=valeurCourante,
                unite=compteur_data.get('unite', 'heures'),
                estPrincipal=compteur_data.get('estPrincipal', False),
                type=compteur_data.get('type', 'Numérique')
            )

            
            # Retourner le compteur créé
            serializer = CompteurSerializer(compteur)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except json.JSONDecodeError:
            return Response(
                {"error": "Invalid JSON format"},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def formatFromDateToDays(self, date_str):
        try:
            date_value = datetime.datetime.strptime(date_str, '%Y-%m-%d')
            base_date = datetime.datetime(1, 1, 1)  # Date de référence
            delta = date_value - base_date
            print(f"Converting date {date_str} to days: {delta.days}")
            return delta.days
        except Exception:
            print(f"Error converting date {date_str}, returning 0")
            return 0

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        """ Mise à jour d'un compteur """      
        changes = request.data
        compteur = self.get_object()
        print(f"Data received for updating counter {compteur.id}: {changes}")    

        if len(changes.keys()) == 0:
            return Response(
                {"message": "No changes detected."},
                status=status.HTTP_200_OK
            )

        # Mettre à jour les champs du compteur
        field_mapping = {
            'nomCompteur': 'nomCompteur',
            'valeurCourante': 'valeurCourante',
            'unite': 'unite',
            'estPrincipal': 'estPrincipal',
            'type': 'type'
        }

        for field, model_field in field_mapping.items():
            if field in changes:
                field_data = changes[field]
                nouvelle_valeur = field_data.get('nouveau')
                ancienne_valeur = field_data.get('ancien')
                
                if nouvelle_valeur is not None:
                    old_value = getattr(compteur, model_field)
                    if field == 'valeurCourante' and compteur.type == 'Calendaire':
                            # Convertir la date en jours
                            nouvelle_valeur = self.formatFromDateToDays(nouvelle_valeur)
                    
                    if str(old_value) != str(nouvelle_valeur):                       

                        setattr(compteur, model_field, nouvelle_valeur)
                        

        compteur.save()
        return Response(
            CompteurSerializer(compteur).data,
            status=status.HTTP_200_OK
        )
    


class FamilleEquipementViewSet(GimaoModelViewSet):
    """CRUD sur les familles d'équipements. Supporte une hiérarchie parent–enfant via ``familleParente``."""
    queryset = FamilleEquipement.objects.all()
    serializer_class = FamilleEquipementSerializer


class EquipementAffichageViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour l'affichage détaillé des équipements"""
    serializer_class = EquipementAffichageSerializer
    lookup_field = 'id'

    def get_queryset(self):
        return Equipement.objects.select_related(
            'lieu', 'modele__fabricant', 'famille'
        ).prefetch_related(
            'statuts',
            'compteurs',
            'documents'
        )




class DeclenchementViewSet(GimaoModelViewSet):
    """ ViewSet pour les seuils (declenchement): création/modification """

    queryset = Declencher.objects.all()
    serializer_class = DeclenchementSerializer


    @transaction.atomic
    def create(self, request, *args, **kwargs):
        """ Creation d'un Seuil avec PM & compteur """
        # Récupération et normalisation des données
        data = dict(request.data)

        print(f"Data received for threshold creation: {data}")

        # Extraire les valeurs uniques des listes (compatibilité FormData)
        for key, value in list(data.items()):
            if isinstance(value, list) and len(value) == 1:
                data[key] = value[0]

        # Parser les objets JSON s'ils sont envoyés en tant que chaînes
        plan_data = data.get('planMaintenance') or {}
        if isinstance(plan_data, str):
            try:
                plan_data = json.loads(plan_data)
            except json.JSONDecodeError:
                plan_data = {}

        seuil = data.get('seuil') or {}
        if isinstance(seuil, str):
            try:
                seuil = json.loads(seuil)
            except json.JSONDecodeError:
                seuil = {}

        # Récupérer le compteur existant ou créer un compteur minimal si on fournit un equipmentId
        compteur_id = data.get('compteur') or data.get('compteurId')
        equipment_id = data.get('equipmentId') or data.get('equipement') or data.get('equipmentId')

        compteur = None
        if compteur_id:
            try:
                compteur = Compteur.objects.get(id=compteur_id)
            except Compteur.DoesNotExist:
                return Response({'error': 'Counter not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            if not equipment_id:
                return Response({'error': 'Either "compteur" or "equipmentId" must be provided'}, status=status.HTTP_400_BAD_REQUEST)
            try:
                equipment = Equipement.objects.get(id=equipment_id)
            except Equipement.DoesNotExist:
                return Response({'error': 'Equipment not found'}, status=status.HTTP_404_NOT_FOUND)

            # Créer un compteur par défaut lié à l'équipement
            compteur = Compteur.objects.create(
                equipement=equipment,
                nomCompteur=plan_data.get('nom', f"Counter for {equipment.id}"),
                valeurCourante=0,
                unite=plan_data.get('unite', 'heures'),
                estPrincipal=False,
                type=plan_data.get('type', 'Général')
            )

        pm_id = plan_data.get('id') or plan_data.get('planMaintenanceId')
        plan = None
        if pm_id:
            try:
                plan = PlanMaintenance.objects.get(id=pm_id)
            except PlanMaintenance.DoesNotExist:
                return Response({'error': 'Maintenance plan not found'}, status=status.HTTP_404_NOT_FOUND)
        
        else :
            # Créer le plan de maintenance
            plan = PlanMaintenance.objects.create(
                equipement=compteur.equipement,
                nom=plan_data.get('nom') or f"Plan {compteur.nomCompteur}",
                type_plan_maintenance_id=plan_data.get('type_id') or plan_data.get('type'),
                commentaire=plan_data.get('description') or plan_data.get('commentaire', ''),
                necessiteHabilitationElectrique=bool(plan_data.get('necessiteHabilitationElectrique', False)),
                necessitePermisFeu=bool(plan_data.get('necessitePermisFeu', False))
            )

        # Créer le déclencheur (seuil)
        derniere = seuil.get('derniereIntervention') or seuil.get('derniereintervention') or 0
        prochaine = seuil.get('prochaineMaintenance') or seuil.get('prochainemaintenance') or 0
        ecart = seuil.get('ecartInterventions') or seuil.get('intervalle') or 0
        est_glissant = seuil.get('estGlissant', False)

        # Détection calendaire : par type OU par nature des données (ISO string)
        is_calendaire = (
            compteur.type == 'Calendaire' or
            compteur.unite == 'date' or
            isinstance(derniere, str) and '-' in str(derniere)
        )

        if is_calendaire:
            # Convertir en ordinal
            derniere = self.date_to_days(derniere) if isinstance(derniere, str) else int(derniere or 0)
            prochaine = self.date_to_days(prochaine) if isinstance(prochaine, str) else int(prochaine or 0)
            # Garder ecart tel quel (timestamp MS)
            ecart = int(ecart) if isinstance(ecart, str) else int(ecart or 0)
        else:
            try:
                prochaine = float(derniere or 0) + float(ecart or 0)
            except (TypeError, ValueError):
                prochaine = float(ecart or 0)

        anticipation = data.get('anticipationJours')
        anticipation_val = int(anticipation) if anticipation else None

        declencher = Declencher.objects.create(
            compteur=compteur,
            planMaintenance=plan,
            derniereIntervention=derniere,
            ecartInterventions=ecart,
            prochaineMaintenance=prochaine,
            estGlissant=bool(est_glissant),
            anticipationJours=anticipation_val
        )

        # Consommables pour le plan
        for conso in plan_data.get('consommables', []) or []:
            if isinstance(conso, dict):
                consommable_id = conso.get('consommable_id') or conso.get('consommable')
                quantite = conso.get('quantite_necessaire') or conso.get('quantite') or 1
            else:
                consommable_id = conso
                quantite = 1

            if consommable_id:
                PlanMaintenanceConsommable.objects.create(
                    plan_maintenance=plan,
                    consommable_id=consommable_id,
                    quantite_necessaire=quantite
                )

        # Documents pour le plan
        documents = plan_data.get('documents', []) or []
        for doc_index, doc_data in enumerate(documents):
            # Récupérer le fichier uploadé depuis FormData
            file_key = f'document_{doc_index}'
            uploaded_file = request.FILES.get(file_key)

            if uploaded_file:
                # Créer le document
                document = Document.objects.create(
                    nomDocument=doc_data.get('titre', uploaded_file.name),
                    cheminAcces=uploaded_file,
                    typeDocument_id=doc_data.get('type')
                )

                # Lier le document au plan
                PlanMaintenanceDocument.objects.create(
                    plan_maintenance=plan,
                    document=document
                )

        serializer = DeclenchementSerializer(declencher)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def date_to_days(self, date_str: str) -> int:
        """
        Convertit 'YYYY-MM-DD' → nombre de jours depuis 0001-01-01
        """
        try:
            date_value = datetime.datetime.strptime(date_str, '%Y-%m-%d')
            base_date = datetime.datetime(1, 1, 1)  # Date de référence
            delta = date_value - base_date
            print(f"Converting date {date_str} to days: {delta.days}")
            return delta.days
        except Exception:
            print(f"Error converting date {date_str}, returning 0")
            return 0
        
        

    @transaction.atomic
    def partial_update(self, request, pk=None):
        declenchement = get_object_or_404(Declencher, pk=pk)
        utilisateur = request.user if request.user.is_authenticated else None

        seuil_diff = json.loads(request.data.get('seuil_diff', '{}'))
        pm_diff = json.loads(request.data.get('planMaintenance_diff', '{}'))

        logs = []

        # ============================
        # 1. MISE À JOUR DU SEUIL
        # ============================
        if seuil_diff:
            def to_float(value, default=0.0):
                try:
                    return float(value)
                except (TypeError, ValueError):
                    return default

            def to_int(value, default=0):
                try:
                    return int(float(value))
                except (TypeError, ValueError):
                    return default

            for champ, valeurs in seuil_diff.items():
                if champ in ['derniereIntervention', 'prochaineMaintenance', 'ecartInterventions']:
                    # Si c'est un champ de date, convertir en jours
                    if champ in ['derniereIntervention', 'prochaineMaintenance'] and declenchement.compteur.type == 'Calendaire':
                        nouvelle_valeur = self.date_to_days(valeurs.get('nouveau'))
                        setattr(declenchement, champ, nouvelle_valeur)
                    else:
                        nouvelle_valeur = valeurs.get('nouveau')
                        if champ == 'derniereIntervention':
                            setattr(declenchement, champ, to_int(nouvelle_valeur))
                        else:
                            setattr(declenchement, champ, to_float(nouvelle_valeur))

                elif hasattr(declenchement, champ):
                    setattr(declenchement, champ, valeurs.get('nouveau'))

            declenchement.save()

            logs.append(Log(
                type="modification",
                nomTable="gimao_declencher",
                idCible={"id": declenchement.id},
                champsModifies=seuil_diff,
                utilisateur=utilisateur
            ))

        # ============================
        # 2. MISE À JOUR PLAN MAINTENANCE
        # ============================
        plan = declenchement.planMaintenance

        if plan and pm_diff:
            for champ, valeurs in pm_diff.items():

                # Champs simples
                if champ in [
                    "nom",
                    "commentaire",
                    "necessiteHabilitationElectrique",
                    "necessitePermisFeu"
                ]:
                    setattr(plan, champ, valeurs.get("nouveau"))

                # Type de PM
                elif champ == "type_id":
                    plan.type_plan_maintenance_id = valeurs.get("nouveau")

                # Consommables
                elif champ == "consommables":
                    PlanMaintenanceConsommable.objects.filter(
                        plan_maintenance=plan
                    ).delete()

                    for c in valeurs.get("nouveau", []):
                        PlanMaintenanceConsommable.objects.create(
                            plan_maintenance=plan,
                            consommable_id=c.get("consommable_id"),
                            quantite_necessaire=c.get("quantite_necessaire", 1)
                        )

                # Documents
                elif champ == "documents":
                    old_doc_ids = list(
                        plan.planmaintenancedocument_set.values_list(
                            "document_id", flat=True
                        )
                    )

                    PlanMaintenanceDocument.objects.filter(plan_maintenance=plan).delete()

                    kept_doc_ids = set()
                    for index, doc in enumerate(valeurs.get("nouveau", [])):
                        file_key = f"document_{index}"
                        uploaded_file = request.FILES.get(file_key)

                        # Front attendu: {nom, type_id, document_id}. Fallback minimal: {titre, type} / {id}
                        titre_value = (doc.get("nom") or doc.get("titre") or "")
                        type_document_id = (doc.get("type_id") or doc.get("type") or None)
                        existing_document_id = (doc.get("document_id") or doc.get("id"))

                        if isinstance(type_document_id, str) and type_document_id.isdigit():
                            type_document_id = int(type_document_id)

                        # 1) Réutiliser / mettre à jour un document existant
                        if existing_document_id:
                            try:
                                document = Document.objects.get(id=existing_document_id)
                            except Document.DoesNotExist:
                                return Response(
                                    {"error": f"Document not found (id={existing_document_id})"},
                                    status=status.HTTP_400_BAD_REQUEST,
                                )

                            if uploaded_file is not None:
                                if type_document_id in (None, ""):
                                    return Response(
                                        {
                                            "error": f"Missing type for document #{index + 1}"
                                        },
                                        status=status.HTTP_400_BAD_REQUEST,
                                    )

                                # Remplacement du fichier: supprimer l'ancien fichier physique
                                try:
                                    if document.cheminAcces:
                                        document.cheminAcces.delete(save=False)
                                except Exception:
                                    # Ne pas casser une mise à jour si le fichier est déjà manquant
                                    pass

                                document.nomDocument = titre_value or uploaded_file.name
                                document.typeDocument_id = type_document_id
                                document.cheminAcces = uploaded_file
                                document.save()

                            kept_doc_ids.add(document.id)
                            PlanMaintenanceDocument.objects.create(
                                plan_maintenance=plan,
                                document=document,
                            )
                            continue

                        # 2) Création d'un nouveau document (nécessite un fichier)
                        if uploaded_file is None:
                            # Pas d'id + pas de fichier => rien à créer / lier
                            continue

                        if type_document_id in (None, ""):
                            return Response(
                                {"error": f"Missing type for document #{index + 1}"},
                                status=status.HTTP_400_BAD_REQUEST,
                            )

                        document = Document.objects.create(
                            nomDocument=titre_value or uploaded_file.name,
                            typeDocument_id=type_document_id,
                            cheminAcces=uploaded_file,
                        )
                        kept_doc_ids.add(document.id)
                        PlanMaintenanceDocument.objects.create(
                            plan_maintenance=plan,
                            document=document,
                        )

                    # Nettoyage: supprimer les documents retirés si non référencés ailleurs
                    removed_doc_ids = set(old_doc_ids) - kept_doc_ids
                    for removed_id in removed_doc_ids:
                        # Si le doc est encore lié ailleurs, ne pas le supprimer
                        still_used = (
                            PlanMaintenanceDocument.objects.filter(document_id=removed_id).exists()
                            or DemandeInterventionDocument.objects.filter(
                                document_id=removed_id
                            ).exists()
                            or BonTravailDocument.objects.filter(document_id=removed_id).exists()
                            or DocumentEquipement.objects.filter(document_id=removed_id).exists()
                        )
                        if still_used:
                            continue

                        try:
                            doc_obj = Document.objects.get(id=removed_id)
                        except Document.DoesNotExist:
                            continue

                        try:
                            if doc_obj.cheminAcces:
                                doc_obj.cheminAcces.delete(save=False)
                        except Exception:
                            pass
                        doc_obj.delete()

            plan.save()

            logs.append(Log(
                type="modification",
                nomTable="gimao_plan_maintenance",
                idCible={"id": plan.id},
                champsModifies=pm_diff,
                utilisateur=utilisateur
            ))

        # ============================
        # 3. LOGS
        # ============================
        if logs:
            Log.objects.bulk_create(logs)

        return Response(
            {"detail": "Changes applied successfully"},
            status=status.HTTP_200_OK
        )
