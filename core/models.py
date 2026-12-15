from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

class Owned(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    class Meta:
        abstract = True

class Subject(Owned):
    name = models.CharField(max_length=60)
    def __str__(self):
        return self.name

class StudySession(Owned):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    date = models.DateField()
    start_time = models.TimeField()
    duration = models.PositiveIntegerField("Duration (minutes)", validators=[MinValueValidator(5)])
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    class Meta:
        ordering = ["date", "start_time"]

class Mark(Owned):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    exam_name = models.CharField(max_length=80)
    obtained = models.DecimalField("Marks obtained", max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    total = models.DecimalField("Total marks", max_digits=6, decimal_places=2, validators=[MinValueValidator(1)])
    date = models.DateField("Exam date")
    class Meta:
        ordering = ["-date"]
    def clean(self):
        if self.obtained is not None and self.total is not None and self.obtained > self.total:
            raise ValidationError("Marks obtained cannot be more than total marks.")
    @property
    def percentage(self):
        return round(float(self.obtained / self.total) * 100, 1)

class StudyActivity(Owned):
    date = models.DateField()
    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "date"], name="one_per_day")]
