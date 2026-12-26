"""AI Biomedical Maintenance Assistant API views (Stage 2)."""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from smart_hospital.models import AssistantConversation, AssistantMessage
from smart_hospital.permissions import audit_event, get_api_user, require_permissions
from smart_hospital.services.ai import answer_question, provider_status
from smart_hospital.services.retrieval import index_all_documents


class AssistantStatusView(APIView):
    @require_permissions('sh:assistant.use')
    def get(self, request):
        return Response(provider_status())


class ConversationListView(APIView):
    @require_permissions('sh:assistant.use')
    def get(self, request):
        user = get_api_user(request)
        conversations = AssistantConversation.objects.filter(user=user).order_by('-updated_at')[:30]
        return Response({
            'results': [
                {'id': c.id, 'title': c.title, 'created_at': c.created_at, 'updated_at': c.updated_at}
                for c in conversations
            ]
        })

    @require_permissions('sh:assistant.use')
    def post(self, request):
        user = get_api_user(request)
        title = str(request.data.get('title') or 'New conversation').strip()[:200]
        conversation = AssistantConversation.objects.create(user=user, title=title or 'New conversation')
        return Response({'id': conversation.id, 'title': conversation.title}, status=status.HTTP_201_CREATED)


class ConversationMessagesView(APIView):
    @require_permissions('sh:assistant.use')
    def get(self, request, conversation_id):
        user = get_api_user(request)
        conversation = AssistantConversation.objects.filter(id=conversation_id, user=user).first()
        if conversation is None:
            return Response({'detail': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        messages = conversation.messages.order_by('created_at')
        return Response({
            'conversation_id': conversation.id,
            'results': [
                {
                    'id': m.id, 'role': m.role, 'content': m.content,
                    'citations': m.citations, 'provider': m.provider, 'created_at': m.created_at,
                }
                for m in messages
            ],
        })


class AssistantQueryView(APIView):
    @require_permissions('sh:assistant.use')
    def post(self, request):
        user = get_api_user(request)
        question = str(request.data.get('question') or '').strip()
        if not question or len(question) > 2000:
            return Response(
                {'detail': 'Question must be between 1 and 2000 characters.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        conversation = None
        conv_id = request.data.get('conversation_id')
        if conv_id:
            conversation = AssistantConversation.objects.filter(id=conv_id, user=user).first()
            if conversation is None:
                return Response({'detail': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        if conversation is None:
            conversation = AssistantConversation.objects.create(user=user, title=question[:100])

        equipment_id = request.data.get('equipment_id')
        try:
            equipment_id = int(equipment_id) if equipment_id not in (None, '', 'null') else None
        except (ValueError, TypeError):
            return Response({'detail': 'Invalid equipment_id.'}, status=status.HTTP_400_BAD_REQUEST)

        history = list(conversation.messages.order_by('-created_at')[:6])[::-1]
        try:
            result = answer_question(user, question, equipment_id=equipment_id, history=history)
        except PermissionError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        AssistantMessage.objects.create(
            conversation=conversation, role='user', content=question,
        )
        AssistantMessage.objects.create(
            conversation=conversation, role='assistant',
            content=result['answer'], citations=result['citations'], provider=result['provider'],
        )
        conversation.save(update_fields=['updated_at'])
        audit_event(user, 'ai_query', 'assistant_conversation', conversation.id, {
            'provider': result['provider'], 'equipment_id': equipment_id,
            'citation_count': len(result['citations']),
        })
        return Response({
            'conversation_id': conversation.id,
            'answer': result['answer'],
            'citations': result['citations'],
            'provider': result['provider'],
            'model': result['model'],
            'fallback_reason': result['fallback_reason'],
        })


class DocumentIndexView(APIView):
    @require_permissions('sh:assistant.use')
    def post(self, request):
        user = get_api_user(request)
        summary = index_all_documents(user)
        audit_event(user, 'ai_documents_indexed', details=summary)
        return Response(summary)
