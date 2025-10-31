from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from .models import ProfileAnalysis, AnalysisFeature
from .forms import ProfileAnalysisForm
from .ml_model import FakeProfileDetector
from .utils import ProfileAnalyzer, SocialMediaScraper

# Initialize ML model
detector = FakeProfileDetector()


def home(request):
    """Home page view"""
    try:
        recent_analyses = ProfileAnalysis.objects.all()[:5]
    except Exception as e:
        # If table doesn't exist yet, show empty list
        print(f"Database error: {e}")
        recent_analyses = []

    context = {
        'recent_analyses': recent_analyses,
    }
    return render(request, 'detection/home.html', context)


def analyze_profile(request):
    """Analyze social media profile"""
    if request.method == 'POST':
        form = ProfileAnalysisForm(request.POST)
        if form.is_valid():
            profile_url = form.cleaned_data.get('profile_url')
            username = form.cleaned_data.get('username')
            platform = form.cleaned_data.get('platform')

            try:
                # Simulate profile data
                profile_data = SocialMediaScraper.simulate_profile_data(username, platform)

                # Extract features for ML model
                features = ProfileAnalyzer.extract_features(profile_data)

                # Predict using ML model
                prediction = detector.predict_profile(features)

                # Save analysis result in DB
                analysis = ProfileAnalysis(
                    user=request.user if request.user.is_authenticated else None,
                    profile_url=profile_url or '',
                    username=username,
                    full_name=profile_data.get('full_name', ''),
                    followers_count=profile_data.get('followers_count', 0),
                    following_count=profile_data.get('following_count', 0),
                    posts_count=profile_data.get('posts_count', 0),
                    profile_picture=profile_data.get('profile_picture', False),
                    verified=profile_data.get('verified', False),
                    account_age_days=profile_data.get('account_age_days', 0),
                    followers_following_ratio=features['followers_following_ratio'],
                    posts_per_day=features['posts_per_day'],
                    bio_length=features['bio_length'],
                    name_similarity=features['name_similarity'],
                    fake_probability=prediction['fake_probability'],
                    status='fake' if prediction['is_fake'] else 'real',
                    confidence_score=prediction['confidence_score'],
                )
                analysis.save()

                # Save feature importance values
                for feature_name, importance in prediction['feature_importance'].items():
                    AnalysisFeature.objects.create(
                        analysis=analysis,
                        feature_name=feature_name,
                        feature_value=features.get(feature_name, 0),
                        importance=importance
                    )

                # Success message
                messages.success(request, 'Profile analysis completed successfully!')

                # Redirect to result page
                return redirect('detection:result', analysis_id=analysis.id)

            except Exception as e:
                messages.error(request, f'Error analyzing profile: {str(e)}')
    else:
        form = ProfileAnalysisForm()

    context = {'form': form}
    return render(request, 'detection/analyze_profile.html', context)


def analysis_result(request, analysis_id):
    """Display analysis results"""
    analysis = get_object_or_404(ProfileAnalysis, id=analysis_id)
    features = AnalysisFeature.objects.filter(analysis=analysis)

    context = {
        'analysis': analysis,
        'features': features,
    }
    return render(request, 'detection/result.html', context)


@login_required
def dashboard(request):
    """User dashboard"""
    user_analyses = ProfileAnalysis.objects.filter(user=request.user)

    # Statistics
    total_analyses = user_analyses.count()
    fake_count = user_analyses.filter(status='fake').count()
    real_count = user_analyses.filter(status='real').count()

    context = {
        'analyses': user_analyses,
        'total_analyses': total_analyses,
        'fake_count': fake_count,
        'real_count': real_count,
    }
    return render(request, 'detection/dashboard.html', context)


def about(request):
    """About page"""
    return render(request, 'detection/about.html')


@csrf_exempt
def api_analyze_profile(request):
    """API endpoint for profile analysis (JSON)"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')

            if not username:
                return JsonResponse({'error': 'Username is required'}, status=400)

            # Simulate profile and run analysis
            profile_data = SocialMediaScraper.simulate_profile_data(username)
            features = ProfileAnalyzer.extract_features(profile_data)
            prediction = detector.predict_profile(features)

            response_data = {
                'username': username,
                'is_fake': prediction['is_fake'],
                'fake_probability': prediction['fake_probability'],
                'confidence_score': prediction['confidence_score'],
                'features': features,
                'feature_importance': prediction['feature_importance']
            }

            return JsonResponse(response_data)

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)
