from django.db import models
from django.conf import settings

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    bio = models.TextField()
    symbol = models.ImageField(upload_to='candidate_symbols/', blank=True, null=True)

    def __str__(self):
        return self.name

class Vote(models.Model):
    voter = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    video = models.FileField(upload_to='vote_videos/', blank=True, null=True)

    def __str__(self):
        return f"{self.voter.username} voted for {self.candidate.name}"
