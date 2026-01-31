from django.db import models
import os

class Dataset(models.Model):
    file = models.FileField(upload_to='datasets/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    filename = models.CharField(max_length=255, blank=True)

    def save(self, *args, **kwargs):
        if self.file:
            self.filename = self.file.name
        super().save(*args, **kwargs)
        
    def __str__(self):
        return f"{self.filename} ({self.uploaded_at})"

class Equipment(models.Model):
    dataset = models.ForeignKey(Dataset, related_name='equipment', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    flowrate = models.FloatField()
    pressure = models.FloatField()
    temperature = models.FloatField()

    def __str__(self):
        return f"{self.name} - {self.type}"
