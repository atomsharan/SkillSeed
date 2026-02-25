from django.db import models
from accounts.models import User
from schools.models import ClassRoom

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=50, unique=True)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.SET_NULL, null=True, related_name='students')
    roll_no = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.student_id


class StudentProgress(models.Model):
    student = models.OneToOneField(StudentProfile, on_delete=models.CASCADE, related_name='progress')
    academic_score = models.PositiveIntegerField(default=0)
    life_skills_score = models.PositiveIntegerField(default=0)
    career_score = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

