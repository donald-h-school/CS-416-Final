from django.db import models

# Create your models here.

class Review(models.Model):
    review_id = models.AutoField(primary_key=True)
    event_id = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} - {self.event_id} - {self.rating}"