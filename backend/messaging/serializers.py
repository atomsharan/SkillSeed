from rest_framework import serializers
from .models import Conversation, Message
from accounts.models import User

class UserSimpleSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'name', 'role']

    def get_name(self, obj):
        if hasattr(obj, 'teacher_profile'):
            return obj.teacher_profile.name
        elif hasattr(obj, 'student_profile'):
            return obj.student_profile.name
        return obj.username

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSimpleSerializer(read_only=True)
    is_me = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'message', 'sent_at', 'read_at', 'is_me']

    def get_is_me(self, obj):
        request = self.context.get('request')
        if request and request.user:
            return obj.sender == request.user
        return False

class ConversationSerializer(serializers.ModelSerializer):
    last_message = serializers.SerializerMethodField()
    other_member = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'cls', 'created_at', 'last_message', 'other_member']

    def get_last_message(self, obj):
        msg = obj.messages.last()
        if msg:
            return MessageSerializer(msg, context=self.context).data
        return None

    def get_other_member(self, obj):
        request = self.context.get('request')
        if not request:
            return None
        # Find member that isn't me
        other = obj.members.exclude(user=request.user).first()
        if other:
            return UserSimpleSerializer(other.user).data
        return None
