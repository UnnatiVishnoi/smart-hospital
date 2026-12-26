"""Retrieval-based question answering over uploaded equipment/maintenance documents.

Only text from documents linked to equipment visible to the requesting user is
indexed and searched. No entire-database dump is ever sent to an external provider.
"""
import json
import os
import re

from django.db.models import Q

from smart_hospital.models import DocumentIndex
from smart_hospital.permissions import effective_permissions

STOPWORDS = {
    'the', 'and', 'for', 'with', 'that', 'this', 'from', 'are', 'was', 'were',
    'what', 'which', 'when', 'where', 'how', 'does', 'about', 'have', 'has',
    'can', 'you', 'your', 'please', 'show', 'give', 'find', 'list', 'summarize',
    'les', 'des', 'une', 'pour', 'dans', 'sur', 'avec', 'est', 'sont', 'que',
    'qui', 'comment', 'quels', 'quelles', 'quel', 'quelle', 'du', 'de', 'la', 'le',
}

TEXT_EXTENSIONS = {'.txt', '.md', '.csv', '.json', '.log', '.xml', '.html', '.htm'}
MAX_FILE_CHARS = 200000


def tokenize(text):
    return [
        w for w in re.findall(r'[a-z0-9]{3,}', (text or '').lower())
        if w not in STOPWORDS
    ]


def extract_document_text(document):
    """Return (text, note) from an uploaded document, or ('', reason) if unsupported."""
    try:
        field = document.cheminAcces
        name = (field.name or '').lower()
        ext = os.path.splitext(name)[1]
        with field.open('rb') as fh:
            raw = fh.read(5 * 1024 * 1024)  # 5 MiB cap per document
        if ext in TEXT_EXTENSIONS:
            text = raw.decode('utf-8', errors='replace')
            return text[:MAX_FILE_CHARS], ''
        if ext == '.pdf':
            try:
                from io import BytesIO
                from pypdf import PdfReader
                reader = PdfReader(BytesIO(raw))
                pages = [page.extract_text() or '' for page in reader.pages[:50]]
                return '\n'.join(pages)[:MAX_FILE_CHARS], ''
            except Exception:
                return '', 'PDF text extraction failed; citation is metadata-only.'
        return '', f'Text extraction unavailable for {ext or "this file type"}; citation is metadata-only.'
    except Exception:
        return '', 'File content unavailable; citation is metadata-only.'


def chunk_text(text, chunk_size=900, overlap=150):
    """Split text into overlapping chunks on word boundaries."""
    words = (text or '').split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(' '.join(words[start:end]))
        if end >= len(words):
            break
        start = max(0, end - overlap)
    return chunks


def get_or_index_document(document):
    """Return (chunks, note), caching extracted text in DocumentIndex."""
    index = getattr(document, 'smart_index', None)
    if index is None:
        text, note = extract_document_text(document)
        index, _ = DocumentIndex.objects.update_or_create(
            document=document,
            defaults={'extracted_text': text, 'chunk_count': len(chunk_text(text))},
        )
    else:
        note = '' if index.extracted_text else 'No extractable text indexed; citation is metadata-only.'
    chunks = chunk_text(index.extracted_text)
    return chunks, note


def visible_documents(user):
    """Return documents linked to equipment the user is allowed to see."""
    from donnees.models import Document
    from equipement.models import DocumentEquipement
    from maintenance.models import BonTravailDocument, PlanMaintenanceDocument

    perms = effective_permissions(user)
    if not ({'eq:viewList', 'eq:viewDetail'} & perms):
        return []

    eq_ids = set()
    doc_to_equipment = {}

    for link in DocumentEquipement.objects.select_related('equipement', 'document', 'document__typeDocument').filter(
        equipement__archive=False
    ):
        eq_ids.add(link.equipement_id)
        doc_to_equipment.setdefault(link.document_id, link.equipement)

    if 'mp:viewList' in perms or 'bt:viewList' in perms:
        for link in PlanMaintenanceDocument.objects.select_related(
            'plan_maintenance__equipement', 'document'
        ).filter(plan_maintenance__equipement__archive=False):
            eq = link.plan_maintenance.equipement
            eq_ids.add(eq.id)
            doc_to_equipment.setdefault(link.document_id, eq)
        for link in BonTravailDocument.objects.select_related(
            'bon_travail__demande_intervention__equipement', 'document'
        ).filter(bon_travail__archive=False):
            eq = link.bon_travail.demande_intervention.equipement
            eq_ids.add(eq.id)
            doc_to_equipment.setdefault(link.document_id, eq)

    # Users with only assistant permission but not equipment detail still see
    # document metadata; text retrieval is limited to their permitted equipment.
    return [
        (doc, doc_to_equipment.get(doc.id))
        for doc in Document.objects.filter(id__in=doc_to_equipment.keys()).select_related('typeDocument')
    ]


def retrieve_documents(question, user, top_k=3):
    """Return ranked document excerpts with citation metadata for the given question."""
    q_terms = set(tokenize(question))
    if not q_terms:
        return []
    scored = []
    for doc, equipment in visible_documents(user):
        chunks, note = get_or_index_document(doc)
        name_terms = set(tokenize(doc.nomDocument))
        name_bonus = 2.0 * len(q_terms & name_terms)
        if not chunks:
            if name_bonus > 0:
                scored.append((name_bonus, {
                    'type': 'document',
                    'id': doc.id,
                    'label': doc.nomDocument,
                    'document_type': doc.typeDocument.nomTypeDocument if doc.typeDocument_id else '',
                    'equipment_id': equipment.id if equipment else None,
                    'equipment_designation': equipment.designation if equipment else None,
                    'url': f'/media/{doc.cheminAcces.name}' if doc.cheminAcces else None,
                    'snippet': note or 'No extractable text for this file.',
                    'score': round(name_bonus, 2),
                }))
            continue
        for idx, chunk in enumerate(chunks, 1):
            terms = set(tokenize(chunk))
            overlap = q_terms & terms
            if not overlap:
                continue
            score = len(overlap) + name_bonus
            scored.append((score, {
                'type': 'document',
                'id': doc.id,
                'label': doc.nomDocument,
                'document_type': doc.typeDocument.nomTypeDocument if doc.typeDocument_id else '',
                'equipment_id': equipment.id if equipment else None,
                'equipment_designation': equipment.designation if equipment else None,
                'url': f'/media/{doc.cheminAcces.name}' if doc.cheminAcces else None,
                'chunk': idx,
                'snippet': chunk[:400],
                'score': round(score, 2),
            }))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:top_k]]


def build_context_documents(user, max_docs=6):
    """Small permission-scoped document excerpt bundle for the AI prompt."""
    docs = retrieve_documents('equipment maintenance manual procedure calibration', user, top_k=max_docs)
    return [
        {
            'document': d['label'],
            'equipment': d.get('equipment_designation'),
            'excerpt': d['snippet'][:600],
        }
        for d in docs
    ]


def index_all_documents(user):
    """Index all visible documents and return a count summary."""
    docs = visible_documents(user)
    indexed = 0
    failed = 0
    for doc, _ in docs:
        try:
            text, _ = extract_document_text(doc)
            DocumentIndex.objects.update_or_create(
                document=doc,
                defaults={'extracted_text': text, 'chunk_count': len(chunk_text(text))},
            )
            indexed += 1
        except Exception:
            failed += 1
    return {'documents_seen': len(docs), 'indexed': indexed, 'failed': failed}
