from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Prefetch, Q
from .models import Conversation, Message, ConversationMember
from . import serializers
from core.permissions import CanMessageInClass
from classes.models import ClassTeacher, ClassStudent, Class

class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = serializers.ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Conversations where user is a member
        return Conversation.objects.filter(members__user=self.request.user).distinct()

    @action(detail=False, methods=['post'])
    def start(self, request):
        """Start conversation with a student (Teacher only)"""
        user = request.user
        if user.role != 'TEACHER':
            return Response({'error': 'Only teachers can start conversations'}, status=status.HTTP_403_FORBIDDEN)
        
        target_student_id = request.data.get('student_id')
        class_id = request.data.get('class_id')
        
        if not target_student_id or not class_id:
            return Response({'error': 'Missing student_id or class_id'}, status=status.HTTP_400_BAD_REQUEST)
            
        # Verify permissions (Teacher must teach class, Student must be in class)
        if not ClassTeacher.objects.filter(cls_id=class_id, teacher=user).exists():
             return Response({'error': 'You do not teach this class'}, status=status.HTTP_403_FORBIDDEN)
             
        # Check if conversation exists
        existing = Conversation.objects.filter(
            cls_id=class_id,
            members__user=user
        ).filter(
            members__user_id=target_student_id
        ).first()
        
        if existing:
            return Response(serializers.ConversationSerializer(existing, context={'request': request}).data)
            
        # Create new
        conv = Conversation.objects.create(cls_id=class_id)
        ConversationMember.objects.create(conversation=conv, user=user)
        ConversationMember.objects.create(conversation=conv, user_id=target_student_id)
        
        return Response(serializers.ConversationSerializer(conv, context={'request': request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get', 'post'])
    def messages(self, request, pk=None):
        conv = self.get_object()
        
        if request.method == 'GET':
            messages = conv.messages.all().select_related('sender')
            page = self.paginate_queryset(messages)
            if page is not None:
                serializer = serializers.MessageSerializer(page, many=True, context={'request': request})
                return self.get_paginated_response(serializer.data)
            serializer = serializers.MessageSerializer(messages, many=True, context={'request': request})
            return Response(serializer.data)
            
        elif request.method == 'POST':
            content = request.data.get('message')
            if not content:
                 return Response({'error': 'Message cannot be empty'}, status=status.HTTP_400_BAD_REQUEST)
                 
            msg = Message.objects.create(
                conversation=conv,
                sender=request.user,
                message=content
            )
            return Response(serializers.MessageSerializer(msg, context={'request': request}).data)
