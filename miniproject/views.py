from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile, WorkoutLog, Workout,  UserOTP
from .forms import UserProfileForm
from django.utils import timezone
import pyotp
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.views.decorators.csrf import csrf_exempt
import json
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from datetime import datetime, timedelta
import pytz
from functools import wraps


def anonymous_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('index')  
        return view_func(request, *args, **kwargs)
    return wrapped

def home(request):
    return render(request, 'index.html')


@anonymous_required
def user_register(request):
    if request.method == 'POST':
        username = request.POST['name']
        password = request.POST['password']
        email = request.POST['email']
        phone = request.POST['Phone']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already in use')
            return render(request, 'register.html')

        user = User.objects.create_user(username=username, password=password, email=email)
        user.save()
        return redirect('login')
    return render(request, 'register.html')
@login_required
def update_profile(request):
    user_profile = UserProfile.objects.get(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            return redirect('profile') 
    else:
        form = UserProfileForm(instance=user_profile)

    return render(request, 'update_profile.html', {'form': form})

@anonymous_required
def user_login(request):
    if request.method == 'GET':
        return render(request, 'login.html')

    if request.method == 'POST':
        username_or_email = request.POST.get('email')
        password = request.POST.get('password')
        
        if '@' in username_or_email:
            try:
                user = User.objects.get(email=username_or_email)
                username = user.username
            except User.DoesNotExist:
                messages.error(request, 'Invalid email or password')
                return render(request, 'login.html')
        else:
            username = username_or_email

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
           
            request.session.set_expiry(3600)  
            return redirect('user_info')
        else:
            messages.error(request, 'Invalid email or password')
            return render(request, 'login.html')



def user_logout(request):
    if request.user.is_authenticated:
        request.session.flush()
        logout(request)
        return redirect('login')
    return redirect('index')  

def about(request):
    return render(request, 'about.html')

def user_profile(request):
    return render(request, 'profile.html')

def services(request):
    return render(request, 'services.html')


@anonymous_required
def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            
            
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
      
            reset_link = f"http://{request.get_host()}/reset_password/{uid}/{token}/"
            
           
            subject = 'Password Reset Request'
            message = f'''
            Hello {user.username},
            
            You requested a password reset. Please click the link below to reset your password:
            
            {reset_link}
            
            If you didn't request this, please ignore this email.
            
            Thanks,
            BalancedNutrifit Team
            '''
            
            try:
                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False,
                )
                messages.success(request, 'Password reset link has been sent to your email.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Error sending email: {str(e)}')
                return render(request, 'forgot-password.html')
                
        except User.DoesNotExist:
            messages.error(request, 'No user found with this email address.')
            return render(request, 'forgot-password.html')
    
    return render(request, 'forgot-password.html')

def reset_password(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))  
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if request.method == 'POST':
        new_password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if user is not None and default_token_generator.check_token(user, token):
            if new_password == confirm_password:
                user.set_password(new_password)
                user.save()
                messages.success(request, 'Your password has been reset successfully.')
                return redirect('login') 
        else:
            messages.error(request, 'The password reset link is invalid.')

    return render(request, 'reset_password.html', {'uidb64': uidb64, 'token': token})

@login_required
def user_info(request):
   
    if hasattr(request.user, 'userprofile'):
        return redirect('index') 

    if request.method == 'POST':
        age = request.POST['age']
        weight = request.POST['weight']
        height = request.POST['height']
        fitness_goal = request.POST['fitness_goal']
        activity_level = request.POST['activity_level']
        personality_type = request.POST['personality']

       
        UserProfile.objects.create(
            user=request.user,
            age=age,
            weight=weight,
            height=height,
            fitness_goal=fitness_goal,
            activity_level=activity_level,
            personality_type=personality_type
        )
        return redirect('index')  

    return render(request, 'user_info.html')
def fitness_recomender():
    if request.user.is_authenticated:
        return render(request, 'fitness_recomender.html')
    else:
        return redirect('login')


@login_required
def workout(request):
    user_profile = UserProfile.objects.get(user=request.user)
    workouts = Workout.objects.filter(fitness_goal=user_profile.fitness_goal)

    if not workouts.exists():
        workouts = Workout.objects.all()  

    return render(request, 'workout.html', {'workouts': workouts})

import logging

logger = logging.getLogger(__name__)

@login_required
def workout(request):
    user_profile = UserProfile.objects.get(user=request.user)
    logger.info(f"User  Profile: {user_profile}")

    workouts = Workout.objects.filter(fitness_goal=user_profile.fitness_goal)
    logger.info(f"Recommended Workouts: {workouts}")

    return render(request, 'workout.html', {'workouts': workouts})

@login_required
def log_workout(request, workout_id):
    workout = Workout.objects.get(id=workout_id)
    workout.last_performed = timezone.now()
    workout.save()
    return redirect('dashboard')



@login_required
def expert(request):
    if request.method == 'POST':
        # Match the names from your HTML form
        full_name = request.POST.get('full-name')  # Note the hyphen
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        date = request.POST.get('date')
        time = request.POST.get('time')
        message = request.POST.get('message')

        # Send confirmation email
        subject = 'Appointment Confirmation'
        appointment_details = f'''
        Hello {full_name},

        Your appointment has been booked for {date} at {time}.

        Additional Information:
        Phone: {phone}
        Message: {message}

        Thank you for choosing Balanced Nutrifit!

        Best Regards,
        Balanced Nutrifit Team
        '''
        
        try:
            send_mail(
                subject,
                appointment_details,
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )
            messages.success(request, 'Your appointment has been booked successfully! A confirmation email has been sent to you.')
            return redirect('index') 
        except Exception as e:
            messages.error(request, f'Error sending email: {str(e)}')
            return redirect('expert') 

    return render(request, 'expert.html')


    
def dashboard(request):
  
    workout_logs = WorkoutLog.objects.filter(user=request.user).order_by('-completed_at')
    
   
    ist_timezone = pytz.timezone('Asia/Kolkata')
    for log in workout_logs:
        log.completed_at = log.completed_at.astimezone(ist_timezone)
    
    
    context = {
        'workout_logs': workout_logs,
       
    }
    return render(request, 'dashboard.html', context)


@login_required
@csrf_exempt
def save_workout(request):
    if request.method == 'POST':
        try:
            workout_name = request.POST.get('workout_name')
            workout_type = request.POST.get('workout_type')
            duration = float(request.POST.get('duration'))
            calories_burned = int(request.POST.get('calories_burned'))
            
            # Create new workout log entry
            workout_log = WorkoutLog.objects.create(
                user=request.user,
                workout_name=workout_name,
                workout_type=workout_type,
                duration=duration,
                calories_burned=calories_burned
            )
            
            return JsonResponse({
                'status': 'success',
                'message': 'Workout saved successfully',
                'workout_id': workout_log.id
            })
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            }, status=400)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request method'
    }, status=405)


@login_required
def reset_workout_data(request):
    if request.method == 'POST':
        try:
            # Get today's date in user's timezone
            today = timezone.now().date()
            
            # Delete all workout logs for the current user from today
            WorkoutLog.objects.filter(
                user=request.user,
                completed_at__date=today
            ).delete()
            
            # Redirect back to dashboard
            return HttpResponseRedirect(reverse('dashboard'))
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    else:
        # If not a POST request, redirect to dashboard
        return HttpResponseRedirect(reverse('dashboard'))


@login_required
def diet_recommender(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        
        # Calculate BMI
        weight = float(user_profile.weight)
        height = float(user_profile.height) / 100  # Convert cm to meters
        bmi = round(weight / (height * height), 1)
        
        # Calculate daily calorie needs
        age = int(user_profile.age)
        bmr = 10 * weight + 6.25 * height * 100 - 5 * age + 5
        
        activity_multipliers = {
            'sedentary': 1.2,
            'lightly active': 1.375,
            'moderately active': 1.55,
            'very active': 1.725,
            'extra active': 1.9
        }
        
        activity_level = user_profile.activity_level.lower()
        activity_multiplier = activity_multipliers.get(activity_level, 1.2)
        
        tdee = round(bmr * activity_multiplier)
        
        fitness_goal = user_profile.fitness_goal.lower()
        if fitness_goal == 'weight loss':
            calories_needed = tdee - 500  # Caloric deficit
        elif fitness_goal == 'muscle gain':
            calories_needed = tdee + 300  # Caloric surplus
        else:
            calories_needed = tdee  # Maintenance
        
        # Get recent workout data for additional context
        recent_workouts = WorkoutLog.objects.filter(user=request.user).order_by('-completed_at')[:5]
        avg_calories_burned = 0
        
        if recent_workouts:
            total_calories = sum(workout.calories_burned for workout in recent_workouts)
            avg_calories_burned = total_calories / len(recent_workouts)
        
        # Debugging output
        print(f"BMI: {bmi}, Calories Needed: {calories_needed}, Avg Calories Burned: {avg_calories_burned}")
        
        # Call the function with the required arguments
        recommendations = generate_diet_recommendations(user_profile, bmi, calories_needed, avg_calories_burned)
        
        context = {
            'user_profile': user_profile,
            'bmi': bmi,
            'calories_needed': calories_needed,
            'avg_calories_burned': round(avg_calories_burned),
            'recommendations': recommendations
        }
        
        return render(request, 'diet.html', context)
        
    except UserProfile.DoesNotExist:
        messages.error(request, 'Please complete your profile information first')
        return redirect('user_info')
    except Exception as e:
        messages.error(request, f'Error generating recommendations: {str(e)}')
        return redirect('dashboard')


def generate_diet_recommendations(user_profile, bmi, calories_needed, avg_calories_burned):
    """
    Generate personalized diet recommendations based on user profile and fitness data.
    
    Args:
        user_profile: UserProfile object with user's profile information
        bmi: Calculated Body Mass Index
        calories_needed: Daily calorie needs based on profile data
        avg_calories_burned: Average calories burned during recent workouts
        
    Returns:
        Dictionary containing recommended meals and macronutrient targets
    """
    # Calculate macronutrient distribution based on fitness goal
    fitness_goal = user_profile.fitness_goal.lower()
    
    if fitness_goal == 'weight loss':
        protein_percentage = 0.35  # Higher protein for satiety and muscle preservation
        carbs_percentage = 0.40
        fats_percentage = 0.25
    elif fitness_goal == 'muscle gain' or fitness_goal == 'bulk':
        protein_percentage = 0.30  # High protein for muscle building
        carbs_percentage = 0.50  # Higher carbs for energy and workout performance
        fats_percentage = 0.20
    elif fitness_goal == 'endurance':
        protein_percentage = 0.20
        carbs_percentage = 0.60  # Higher carbs for endurance activities
        fats_percentage = 0.20
    else:  # Maintenance or general fitness
        protein_percentage = 0.25
        carbs_percentage = 0.50
        fats_percentage = 0.25
    
    # Calculate grams of each macronutrient
    protein_calories = calories_needed * protein_percentage
    carbs_calories = calories_needed * carbs_percentage
    fats_calories = calories_needed * fats_percentage
    
    # Convert calories to grams (4 cal/g for protein, 4 cal/g for carbs, 9 cal/g for fat)
    protein_amount = round(protein_calories / 4)
    carbs_amount = round(carbs_calories / 4)
    fats_amount = round(fats_calories / 9)
    
    # Generate meal recommendations based on fitness goal and preferences
    # These would typically come from a database, but we'll use sample data for demonstration
    
    # Sample meal data - in a real app, these would be from a food database
    breakfast_options = [
        {
            'name': 'Protein Oatmeal with Berries',
            'calories': 350,
            'protein': 20,
            'carbs': 45,
            'fats': 10,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Greek Yogurt with Nuts and Honey',
            'calories': 320,
            'protein': 22,
            'carbs': 30,
            'fats': 12,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Egg White Omelet with Vegetables',
            'calories': 280,
            'protein': 25,
            'carbs': 15,
            'fats': 8,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Protein Smoothie with Banana and Spinach',
            'calories': 300,
            'protein': 24,
            'carbs': 40,
            'fats': 5,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Turkey and Egg Breakfast Wrap',
            'calories': 380,
            'protein': 30,
            'carbs': 35,
            'fats': 12,
            'diet_type': 'non-vegetarian'
        }
    ]
    
    lunch_options = [
        {
            'name': 'Grilled Chicken Salad with Avocado',
            'calories': 450,
            'protein': 35,
            'carbs': 20,
            'fats': 25,
            'diet_type': 'non-vegetarian'
        },
        {
            'name': 'Quinoa Bowl with Roasted Vegetables',
            'calories': 420,
            'protein': 15,
            'carbs': 65,
            'fats': 12,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Lentil Soup with Whole Grain Bread',
            'calories': 380,
            'protein': 18,
            'carbs': 60,
            'fats': 8,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Tuna Salad Sandwich on Whole Grain',
            'calories': 430,
            'protein': 28,
            'carbs': 45,
            'fats': 15,
            'diet_type': 'non-vegetarian'
        },
        {
            'name': 'Cottage Cheese with Fresh Fruit and Nuts',
            'calories': 350,
            'protein': 25,
            'carbs': 30,
            'fats': 14,
            'diet_type': 'vegetarian'
        }
    ]
    
    dinner_options = [
        {
            'name': 'Salmon with Sweet Potato and Broccoli',
            'calories': 480,
            'protein': 32,
            'carbs': 40,
            'fats': 18,
            'diet_type': 'non-vegetarian'
        },
        {
            'name': 'Bean and Vegetable Curry with Brown Rice',
            'calories': 450,
            'protein': 18,
            'carbs': 70,
            'fats': 10,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Grilled Tofu with Quinoa and Roasted Vegetables',
            'calories': 420,
            'protein': 22,
            'carbs': 55,
            'fats': 12,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Lean Beef Stir Fry with Brown Rice',
            'calories': 520,
            'protein': 35,
            'carbs': 60,
            'fats': 15,
            'diet_type': 'non-vegetarian'
        },
        {
            'name': 'Baked Chicken with Roasted Vegetables',
            'calories': 430,
            'protein': 38,
            'carbs': 30,
            'fats': 14,
            'diet_type': 'non-vegetarian'
        }
    ]
    
    snack_options = [
        {
            'name': 'Protein Bar',
            'calories': 200,
            'protein': 15,
            'carbs': 20,
            'fats': 8,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Apple with Almond Butter',
            'calories': 180,
            'protein': 5,
            'carbs': 25,
            'fats': 8,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Hummus with Carrots and Celery',
            'calories': 150,
            'protein': 6,
            'carbs': 15,
            'fats': 7,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Greek Yogurt with Berries',
            'calories': 140,
            'protein': 12,
            'carbs': 15,
            'fats': 3,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Hard-Boiled Eggs',
            'calories': 140,
            'protein': 12,
            'carbs': 1,
            'fats': 10,
            'diet_type': 'vegetarian'
        },
        {
            'name': 'Trail Mix with Nuts and Dried Fruit',
            'calories': 200,
            'protein': 6,
            'carbs': 20,
            'fats': 12,
            'diet_type': 'vegetarian'
        }
    ]
    
    # Customize recommendations based on fitness goal
    if fitness_goal == 'weight loss':
        # For weight loss, prioritize higher protein options and lower calorie meals
        breakfast_options = sorted(breakfast_options, key=lambda x: (x['protein'], -x['calories']), reverse=True)
        lunch_options = sorted(lunch_options, key=lambda x: (x['protein'], -x['calories']), reverse=True)
        dinner_options = sorted(dinner_options, key=lambda x: (x['protein'], -x['calories']), reverse=True)
        snack_options = sorted(snack_options, key=lambda x: (x['protein'], -x['calories']), reverse=True)
    elif fitness_goal == 'muscle gain' or fitness_goal == 'bulk':
        # For muscle gain, prioritize higher protein and higher calorie options
        breakfast_options = sorted(breakfast_options, key=lambda x: (x['protein'], x['calories']), reverse=True)
        lunch_options = sorted(lunch_options, key=lambda x: (x['protein'], x['calories']), reverse=True)
        dinner_options = sorted(dinner_options, key=lambda x: (x['protein'], x['calories']), reverse=True)
        snack_options = sorted(snack_options, key=lambda x: (x['protein'], x['calories']), reverse=True)
    elif fitness_goal == 'endurance':
        # For endurance, prioritize higher carb options
        breakfast_options = sorted(breakfast_options, key=lambda x: x['carbs'], reverse=True)
        lunch_options = sorted(lunch_options, key=lambda x: x['carbs'], reverse=True)
        dinner_options = sorted(dinner_options, key=lambda x: x['carbs'], reverse=True)
        snack_options = sorted(snack_options, key=lambda x: x['carbs'], reverse=True)
    
    return {
        'protein_amount': protein_amount,
        'carbs_amount': carbs_amount,
        'fats_amount': fats_amount,
        'breakfast': breakfast_options,
        'lunch': lunch_options,
        'dinner': dinner_options,
        'snacks': snack_options
    }

