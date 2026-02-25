from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20, 
        choices=[('TEACHER', 'Teacher'), ('STUDENT', 'Student'), ('ADMIN', 'Admin')],
        default='STUDENT'
    )
    school = models.ForeignKey('schools.School', on_delete=models.PROTECT, null=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role', 'school']),
        ]

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    name = models.CharField(max_length=255)
    subject = models.CharField(max_length=100)
    profile_photo = models.URLField(blank=True)
    settings = models.JSONField(default=dict)

    def __str__(self):
        return f"Teacher: {self.name}"

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    name = models.CharField(max_length=255)
    roll_number = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"Student: {self.name}"
