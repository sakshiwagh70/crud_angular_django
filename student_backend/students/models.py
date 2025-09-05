# students/models.py
from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=50)
    address = models.TextField()
    birth_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Subject(models.Model):
    student = models.ForeignKey(Student, related_name='subjects', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    marks = models.FloatField(default=0)
    out_of = models.FloatField(default=100)
    percentage = models.FloatField(default=0)

    def save(self, *args, **kwargs):
        # Auto calculate percentage before saving
        if self.out_of > 0:
            self.percentage = round((self.marks / self.out_of) * 100, 2)
        else:
            self.percentage = 0
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.student.name})"
