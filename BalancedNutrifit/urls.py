"""
URL configuration for BalancedNutrifit project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from miniproject import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home, name='index'),
    path('login/',views.user_login, name='login'),
    path('register/',views.user_register,name='register'),
    path('logout/',views.user_logout,name='logout'),
    path('about/',views.about,name='about'),
    path('profile/',views.user_profile,name='profile'),
    path('services/',views.services,name='services'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('reset_password/<uidb64>/<token>/', views.reset_password, name='reset_password'),
    path('workout/', views.workout, name='workout'),
    path('user_info/',views.user_info,name='user_info'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path('log_workout/<int:workout_id>/', views.log_workout, name='log_workout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('save-workout/', views.save_workout, name='save_workout'),
    path('reset-workout-data/', views.reset_workout_data, name='reset_workout_data'),
    path('diet_recommendations/',views.diet_recommender,name='diet_recommend'),
    path('expert/',views.expert,name='expert')
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)