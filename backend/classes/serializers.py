from rest_framework import serializers
from .models import Class, ClassTeacher, ClassStudent, TimetableEntry
from schools.models import School
from accounts.models import User, StudentProfile, TeacherProfile

class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ['id', 'name']

class TeacherProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherProfile
        fields = ['name', 'subject', 'profile_photo']

class UserTeacherSerializer(serializers.ModelSerializer):
    teacher_profile = TeacherProfileSerializer()
    class Meta:
        model = User
        fields = ['id', 'email', 'teacher_profile']

class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = ['name', 'roll_number']

class UserStudentSerializer(serializers.ModelSerializer):
    student_profile = StudentProfileSerializer()
    class Meta:
        model = User
        fields = ['id', 'email', 'student_profile']

class ClassSerializer(serializers.ModelSerializer):
    school = SchoolSerializer()
    teachers = serializers.SerializerMethodField()
    student_count = serializers.IntegerField(source='students.count', read_only=True)

    class Meta:
        model = Class
        fields = ['id', 'name', 'grade', 'section', 'school', 'teachers', 'student_count']

    def get_teachers(self, obj):
        # Optimized fetching done in ViewSet
        teachers = [ct.teacher for ct in obj.teachers.all()]
        return UserTeacherSerializer(teachers, many=True).data

class StudentInClassSerializer(serializers.ModelSerializer):
    # This serializer is used when listing students of a class
    student = UserStudentSerializer()
    class Meta:
        model = ClassStudent
        fields = ['enrolled_at', 'student']

class TimetableSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.teacher_profile.name', read_only=True)
    
    class Meta:
        model = TimetableEntry
        fields = ['id', 'day', 'period_number', 'subject', 'room', 'teacher_name']
