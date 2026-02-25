from django.db import models
import uuid

class School(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Class(models.Model):  # This is Grade/Class like "Class 1A"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    school = models.ForeignKey(School, on_delete=models.PROTECT)
    name = models.CharField(max_length=50)  # "1A"
    grade = models.PositiveIntegerField()  # 1
    section = models.CharField(max_length=2)  # A
    
    class Meta:
        unique_together = ['school', 'grade', 'section']
        indexes = [models.Index(fields=['school', 'grade'])]

    def __str__(self):
        return f"{self.name} ({self.school.name})"
