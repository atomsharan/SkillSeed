from django.db import models
import uuid
from schools.models import Class

class ClassTeacher(models.Model):
    """M:N between Class and Teacher"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cls = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='teachers')
    teacher = models.ForeignKey('accounts.User', on_delete=models.CASCADE, limit_choices_to={'role': 'TEACHER'})
    
    class Meta:
        unique_together = ['cls', 'teacher']
        indexes = [models.Index(fields=['cls', 'teacher'])]

    def __str__(self):
        return f"{self.teacher} -> {self.cls}"

class ClassStudent(models.Model):
    """Explicit enrollment for fast queries"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cls = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='students')
    student = models.ForeignKey('accounts.User', on_delete=models.CASCADE, limit_choices_to={'role': 'STUDENT'})
    enrolled_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['cls', 'student']
        indexes = [models.Index(fields=['cls', 'student'])]

    def __str__(self):
        return f"{self.student} in {self.cls}"

class TimetableEntry(models.Model):
    DAYS = [
        ('MON', 'Monday'), ('TUE', 'Tuesday'), ('WED', 'Wednesday'),
        ('THU', 'Thursday'), ('FRI', 'Friday'), ('SAT', 'Saturday'), ('SUN', 'Sunday')
    ]
    
    cls = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='timetables')
    day = models.CharField(max_length=3, choices=DAYS)
    period_number = models.PositiveIntegerField()
    subject = models.CharField(max_length=100)
    teacher = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    room = models.CharField(max_length=10, blank=True)
    
    class Meta:
        unique_together = ['cls', 'day', 'period_number']
        indexes = [models.Index(fields=['cls', 'day'])]

    def __str__(self):
        return f"{self.cls} - {self.day} {self.period_number}: {self.subject}"
