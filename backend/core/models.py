from django.db import models


class AdminBootstrapState(models.Model):
    key = models.CharField(max_length=40, primary_key=True)
    completed_at = models.DateTimeField(auto_now_add=True)
