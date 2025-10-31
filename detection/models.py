from django.db import models
from django.contrib.auth.models import User

class ProfileAnalysis(models.Model):
    FAKE = 'fake'
    REAL = 'real'
    UNCERTAIN = 'uncertain'
    
    STATUS_CHOICES = [
        (FAKE, 'Fake'),
        (REAL, 'Real'),
        (UNCERTAIN, 'Uncertain'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    profile_url = models.URLField(max_length=500, blank=True)
    username = models.CharField(max_length=255)
    full_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True)
    bio = models.TextField(blank=True)
    followers_count = models.IntegerField(default=0)
    following_count = models.IntegerField(default=0)
    posts_count = models.IntegerField(default=0)
    profile_picture = models.BooleanField(default=False)
    verified = models.BooleanField(default=False)
    account_age_days = models.IntegerField(default=0)
    
    # Analysis results
    fake_probability = models.FloatField(default=0.0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=UNCERTAIN)
    confidence_score = models.FloatField(default=0.0)
    
    # Features for ML
    followers_following_ratio = models.FloatField(default=0.0)
    posts_per_day = models.FloatField(default=0.0)
    bio_length = models.IntegerField(default=0)
    name_similarity = models.FloatField(default=0.0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    analyzed_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} - {self.status}"

class AnalysisFeature(models.Model):
    analysis = models.ForeignKey(ProfileAnalysis, on_delete=models.CASCADE)
    feature_name = models.CharField(max_length=100)
    feature_value = models.FloatField()
    importance = models.FloatField(default=0.0)
    
    def __str__(self):
        return f"{self.analysis.username} - {self.feature_name}"

class MLModel(models.Model):
    name = models.CharField(max_length=100)
    version = models.CharField(max_length=20)
    accuracy = models.FloatField()
    precision = models.FloatField()
    recall = models.FloatField()
    f1_score = models.FloatField()
    model_file = models.FileField(upload_to='models/')
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} v{self.version}"