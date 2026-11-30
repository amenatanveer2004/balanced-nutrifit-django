from django.contrib import admin
from .models import UserProfile

class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'weight', 'height', 'fitness_goal', 'activity_level', 'personality_type')

admin.site.register(UserProfile, UserProfileAdmin)

