from rest_framework.permissions import BasePermission

class IsTeacherForClass(BasePermission):
    """Teacher can only access their assigned classes"""
    def has_object_permission(self, request, view, obj):
        if request.user.role != 'TEACHER':
            return False
        return obj.teachers.filter(teacher=request.user).exists()

class IsTeacherOrStudentInClass(BasePermission):
    """Both teachers and enrolled students can view class"""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'TEACHER':
            return obj.teachers.filter(teacher=request.user).exists()
        elif request.user.role == 'STUDENT':
            return obj.students.filter(student=request.user).exists()
        return False

class CanMessageInClass(BasePermission):
    """Messaging scoped to class relationships"""
    def has_object_permission(self, request, view, obj):
        # Teacher <-> their students only
        return (request.user.role == 'TEACHER' and 
                obj.conversations.filter(
                    members=request.user
                ).exists())
