from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Prefetch
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from .models import Class, ClassStudent
from . import serializers
from core import permissions
from accounts.models import User, TeacherProfile, StudentProfile

class ClassViewSet(viewsets.ModelViewSet):
    # queryset optimized as per design
    queryset = Class.objects.select_related('school').prefetch_related(
        Prefetch('teachers', queryset=Class.teachers.field.related_model.objects.select_related('teacher__teacher_profile')),
        'students'
    )
    serializer_class = serializers.ClassSerializer
    permission_classes = [IsAuthenticated, permissions.IsTeacherForClass]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['school', 'grade']
    
    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """Teacher selects Class 1A -> GET students"""
        cls = self.get_object()
        # Optimize query for students in this class
        students = ClassStudent.objects.filter(cls=cls).select_related('student__student_profile')
        serializer = serializers.StudentInClassSerializer(students, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def timetable(self, request, pk=None):
        """Class timetable - cached in production using decorators"""
        cls = self.get_object()
        timetable = cls.timetables.select_related('teacher__teacher_profile').all().order_by('day', 'period_number')
        return Response(serializers.TimetableSerializer(timetable, many=True))

class StudentProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """
    View to retrieve specific student details, scoped by class permission.
    URL: /classes/{class_pk}/students/{student_pk}/
    """
    permission_classes = [IsAuthenticated, permissions.IsTeacherForClass]
    serializer_class = serializers.UserStudentSerializer # Reusing user serializer which has profile

    def get_queryset(self):
        class_pk = self.kwargs['class_pk']
        cls = get_object_or_404(Class, id=class_pk)
        
        # Check if requesting user has permission for this class
        self.check_object_permission(self.request, cls)
        
        return User.objects.filter(
            id__in=cls.students.values('student_id')
        ).select_related('student_profile')
