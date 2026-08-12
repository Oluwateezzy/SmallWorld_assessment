from django.db import models

# Create your models here.
from django.db import models

class Reward(models.Model):
    status = models.CharField(max_length=50)
    claimed_at = models.DateTimeField()
    expires_at = models.DateTimeField(null=True, blank=True)
    reward_type = models.CharField(max_length=50)

    def __str__(self):
        return f"Reward {self.id} ({self.reward_type}) - {self.status}"
