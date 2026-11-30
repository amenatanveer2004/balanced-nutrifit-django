from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserOTP(models.Model):
    user = models.OneToOneField(User, on_delete = models.CASCADE)
    secret = models.CharField(max_length=16, default='')

    def __str__(self):
        return self.user.username


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField(null=True, blank=True)
    weight = models.FloatField(null=True, blank=True)
    height = models.FloatField(null=True, blank=True)
    fitness_goal = models.CharField(max_length=100, null=True, blank=True)
    activity_level = models.CharField(max_length=100, null=True, blank=True)
    personality_type = models.CharField(max_length=100, null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)

    def __str__(self):
        return self.user.username

class WorkoutLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    workout_name = models.CharField(max_length=100)
    workout_type = models.CharField(max_length=50)
    duration = models.FloatField()  # in minutes
    calories_burned = models.IntegerField()
    completed_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - {self.workout_name} ({self.completed_at.strftime('%Y-%m-%d')})"

class Workout(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    fitness_goal = models.CharField(max_length=100)

    def __str__(self):
        return self.name
