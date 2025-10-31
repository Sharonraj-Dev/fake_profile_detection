from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import ProfileAnalysis, AnalysisFeature, MLModel
from .forms import ProfileAnalysisForm
from .ml_model import FakeProfileDetector
from .utils import ProfileAnalyzer, SocialMediaScraper
import json

class ModelTests(TestCase):
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        
        self.analysis = ProfileAnalysis.objects.create(
            user=self.user,
            username='testprofile',
            full_name='Test User',
            followers_count=100,
            following_count=50,
            posts_count=10,
            profile_picture=True,
            verified=False,
            account_age_days=365,
            fake_probability=0.85,
            status='fake',
            confidence_score=0.92
        )
        
        self.feature = AnalysisFeature.objects.create(
            analysis=self.analysis,
            feature_name='followers_following_ratio',
            feature_value=2.0,
            importance=0.15
        )

    def test_profile_analysis_creation(self):
        """Test ProfileAnalysis model creation"""
        self.assertEqual(self.analysis.username, 'testprofile')
        self.assertEqual(self.analysis.status, 'fake')
        self.assertEqual(self.analysis.fake_probability, 0.85)
        self.assertTrue(self.analysis.profile_picture)
        self.assertFalse(self.analysis.verified)

    def test_analysis_feature_creation(self):
        """Test AnalysisFeature model creation"""
        self.assertEqual(self.feature.feature_name, 'followers_following_ratio')
        self.assertEqual(self.feature.feature_value, 2.0)
        self.assertEqual(self.feature.importance, 0.15)
        self.assertEqual(self.feature.analysis, self.analysis)

    def test_profile_analysis_str_method(self):
        """Test ProfileAnalysis string representation"""
        expected_str = f"{self.analysis.username} - {self.analysis.status}"
        self.assertEqual(str(self.analysis), expected_str)

    def test_analysis_feature_str_method(self):
        """Test AnalysisFeature string representation"""
        expected_str = f"{self.analysis.username} - {self.feature.feature_name}"
        self.assertEqual(str(self.feature), expected_str)

    def test_ml_model_creation(self):
        """Test MLModel creation"""
        ml_model = MLModel.objects.create(
            name='Random Forest',
            version='1.0',
            accuracy=0.95,
            precision=0.94,
            recall=0.93,
            f1_score=0.935,
            is_active=True
        )
        self.assertEqual(ml_model.name, 'Random Forest')
        self.assertEqual(ml_model.version, '1.0')
        self.assertEqual(ml_model.accuracy, 0.95)
        self.assertTrue(ml_model.is_active)


class FormTests(TestCase):
    def test_profile_analysis_form_valid_data(self):
        """Test ProfileAnalysisForm with valid data"""
        form_data = {
            'platform': 'generic',
            'username': 'testuser',
            'profile_url': 'https://example.com/testuser'
        }
        form = ProfileAnalysisForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_profile_analysis_form_missing_username(self):
        """Test ProfileAnalysisForm with missing username"""
        form_data = {
            'platform': 'generic',
            'profile_url': ''
        }
        form = ProfileAnalysisForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)

    def test_profile_analysis_form_empty_data(self):
        """Test ProfileAnalysisForm with empty data"""
        form_data = {
            'platform': 'generic',
            'username': '',
            'profile_url': ''
        }
        form = ProfileAnalysisForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)


class ViewTests(TestCase):
    def setUp(self):
        """Set up test client and data"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.analysis = ProfileAnalysis.objects.create(
            username='testprofile',
            status='real',
            fake_probability=0.15,
            confidence_score=0.89
        )

    def test_home_view(self):
        """Test home page view"""
        response = self.client.get(reverse('detection:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detection/home.html')
        self.assertContains(response, 'Fake Profile Detector')

    def test_analyze_profile_view_get(self):
        """Test analyze profile view GET request"""
        response = self.client.get(reverse('detection:analyze_profile'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detection/analyze_profile.html')
        self.assertIsInstance(response.context['form'], ProfileAnalysisForm)

    def test_analyze_profile_view_post_valid(self):
        """Test analyze profile view POST with valid data"""
        form_data = {
            'platform': 'generic',
            'username': 'testuser123',
            'profile_url': 'https://example.com/testuser123'
        }
        response = self.client.post(reverse('detection:analyze_profile'), form_data)
        
        # Should redirect to result page
        self.assertEqual(response.status_code, 302)
        
        # Check that analysis was created
        analysis = ProfileAnalysis.objects.get(username='testuser123')
        self.assertIsNotNone(analysis)

    def test_analysis_result_view(self):
        """Test analysis result view"""
        response = self.client.get(reverse('detection:result', args=[self.analysis.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detection/result.html')
        self.assertEqual(response.context['analysis'], self.analysis)

    def test_analysis_result_view_invalid_id(self):
        """Test analysis result view with invalid ID"""
        response = self.client.get(reverse('detection:result', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_dashboard_view_authenticated(self):
        """Test dashboard view for authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('detection:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detection/dashboard.html')

    def test_dashboard_view_unauthenticated(self):
        """Test dashboard view for unauthenticated user"""
        response = self.client.get(reverse('detection:dashboard'))
        # Should redirect to login
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/admin/login/'))

    def test_about_view(self):
        """Test about page view"""
        response = self.client.get(reverse('detection:about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detection/about.html')

    def test_api_analyze_profile_post(self):
        """Test API analyze profile endpoint"""
        data = {
            'username': 'apitestuser'
        }
        response = self.client.post(
            reverse('detection:api_analyze'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        response_data = response.json()
        self.assertIn('username', response_data)
        self.assertIn('is_fake', response_data)
        self.assertIn('fake_probability', response_data)

    def test_api_analyze_profile_post_missing_username(self):
        """Test API analyze profile with missing username"""
        data = {}
        response = self.client.post(
            reverse('detection:api_analyze'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        response_data = response.json()
        self.assertIn('error', response_data)

    def test_api_analyze_profile_get(self):
        """Test API analyze profile with GET method (should fail)"""
        response = self.client.get(reverse('detection:api_analyze'))
        self.assertEqual(response.status_code, 405)


class MLModelTests(TestCase):
    def setUp(self):
        """Set up ML model for testing"""
        self.detector = FakeProfileDetector()

    def test_create_sample_data(self):
        """Test sample data creation"""
        df = self.detector.create_sample_data()
        self.assertEqual(len(df), 1000)
        self.assertIn('is_fake', df.columns)
        self.assertIn('followers_count', df.columns)
        self.assertIn('following_count', df.columns)
        
        # Check that we have both fake and real profiles
        fake_count = df['is_fake'].sum()
        real_count = len(df) - fake_count
        self.assertEqual(fake_count, 500)
        self.assertEqual(real_count, 500)

    def test_model_training(self):
        """Test model training"""
        accuracy = self.detector.train_model()
        self.assertIsNotNone(accuracy)
        self.assertGreater(accuracy, 0.5)  # Should be better than random

    def test_model_prediction(self):
        """Test model prediction"""
        # Train model first
        self.detector.train_model()
        
        # Test prediction with sample data
        profile_data = {
            'followers_count': 10,
            'following_count': 500,
            'posts_count': 2,
            'followers_following_ratio': 0.02,
            'posts_per_day': 0.1,
            'account_age_days': 20,
            'profile_picture': 0,
            'verified': 0,
            'bio_length': 5,
            'name_similarity': 0.1,
        }
        
        prediction = self.detector.predict_profile(profile_data)
        
        self.assertIn('is_fake', prediction)
        self.assertIn('fake_probability', prediction)
        self.assertIn('confidence_score', prediction)
        self.assertIn('feature_importance', prediction)
        
        self.assertIsInstance(prediction['is_fake'], bool)
        self.assertIsInstance(prediction['fake_probability'], float)
        self.assertIsInstance(prediction['confidence_score'], float)
        self.assertIsInstance(prediction['feature_importance'], dict)

    def test_model_save_load(self):
        """Test model saving and loading"""
        # Train and save model
        self.detector.train_model()
        self.detector.save_model()
        
        # Create new detector and load model
        new_detector = FakeProfileDetector()
        new_detector.load_model()
        
        # Should be able to make predictions
        profile_data = {
            'followers_count': 100,
            'following_count': 50,
            'posts_count': 10,
            'followers_following_ratio': 2.0,
            'posts_per_day': 0.5,
            'account_age_days': 365,
            'profile_picture': 1,
            'verified': 0,
            'bio_length': 50,
            'name_similarity': 0.8,
        }
        
        prediction = new_detector.predict_profile(profile_data)
        self.assertIn('is_fake', prediction)


class UtilityTests(TestCase):
    def test_profile_analyzer_extract_features(self):
        """Test feature extraction from profile data"""
        profile_data = {
            'followers_count': 100,
            'following_count': 50,
            'posts_count': 10,
            'account_age_days': 365,
            'profile_picture': True,
            'verified': False,
            'bio': 'This is a test bio',
            'username': 'testuser',
            'full_name': 'Test User'
        }
        
        features = ProfileAnalyzer.extract_features(profile_data)
        
        expected_features = [
            'followers_count', 'following_count', 'posts_count',
            'followers_following_ratio', 'posts_per_day', 'account_age_days',
            'profile_picture', 'verified', 'bio_length', 'name_similarity'
        ]
        
        for feature in expected_features:
            self.assertIn(feature, features)

    def test_calculate_name_similarity(self):
        """Test name similarity calculation"""
        # Test with similar names
        similarity = ProfileAnalyzer.calculate_name_similarity('johnsmith', 'John Smith')
        self.assertGreater(similarity, 0.5)
        
        # Test with dissimilar names
        similarity = ProfileAnalyzer.calculate_name_similarity('user123', 'John Smith')
        self.assertEqual(similarity, 0.0)
        
        # Test with empty names
        similarity = ProfileAnalyzer.calculate_name_similarity('', 'John Smith')
        self.assertEqual(similarity, 0.0)

    def test_analyze_bio_sentiment(self):
        """Test bio sentiment analysis"""
        # Positive sentiment
        sentiment = ProfileAnalyzer.analyze_bio_sentiment('I love this amazing platform!')
        self.assertGreater(sentiment, 0)
        
        # Negative sentiment
        sentiment = ProfileAnalyzer.analyze_bio_sentiment('I hate this terrible platform!')
        self.assertLess(sentiment, 0)
        
        # Neutral sentiment
        sentiment = ProfileAnalyzer.analyze_bio_sentiment('This is a test bio.')
        self.assertEqual(sentiment, 0.0)
        
        # Empty bio
        sentiment = ProfileAnalyzer.analyze_bio_sentiment('')
        self.assertEqual(sentiment, 0.0)

    def test_validate_email(self):
        """Test email validation"""
        # Valid emails
        self.assertTrue(ProfileAnalyzer.validate_email('test@example.com'))
        self.assertTrue(ProfileAnalyzer.validate_email('user.name@domain.co.uk'))
        
        # Invalid emails
        self.assertFalse(ProfileAnalyzer.validate_email('invalid-email'))
        self.assertFalse(ProfileAnalyzer.validate_email('@domain.com'))
        self.assertFalse(ProfileAnalyzer.validate_email('user@'))

    def test_social_media_scraper_simulate_data(self):
        """Test social media data simulation"""
        profile_data = SocialMediaScraper.simulate_profile_data('testuser')
        
        expected_fields = [
            'username', 'full_name', 'followers_count', 'following_count',
            'posts_count', 'bio', 'profile_picture', 'verified', 'account_age_days'
        ]
        
        for field in expected_fields:
            self.assertIn(field, profile_data)


class IntegrationTests(TestCase):
    def test_complete_analysis_flow(self):
        """Test complete analysis flow from form to result"""
        # Create user and login
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.login(username='testuser', password='testpass123')
        
        # Submit analysis form
        form_data = {
            'platform': 'generic',
            'username': 'integrationtest',
            'profile_url': 'https://example.com/integrationtest'
        }
        
        response = self.client.post(reverse('detection:analyze_profile'), form_data)
        
        # Should redirect to result page
        self.assertEqual(response.status_code, 302)
        
        # Get the created analysis
        analysis = ProfileAnalysis.objects.get(username='integrationtest')
        
        # Check analysis details
        self.assertIsNotNone(analysis)
        self.assertIn(analysis.status, ['fake', 'real'])
        self.assertGreaterEqual(analysis.fake_probability, 0.0)
        self.assertLessEqual(analysis.fake_probability, 1.0)
        
        # Check that features were created
        features = AnalysisFeature.objects.filter(analysis=analysis)
        self.assertGreater(features.count(), 0)

    def test_dashboard_statistics(self):
        """Test dashboard statistics calculation"""
        user = User.objects.create_user(username='testuser', password='testpass123')
        
        # Create test analyses
        ProfileAnalysis.objects.create(
            user=user, username='fake1', status='fake', fake_probability=0.9
        )
        ProfileAnalysis.objects.create(
            user=user, username='real1', status='real', fake_probability=0.1
        )
        ProfileAnalysis.objects.create(
            user=user, username='fake2', status='fake', fake_probability=0.8
        )
        
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('detection:dashboard'))
        
        self.assertEqual(response.status_code, 200)
        
        # Check context data
        self.assertEqual(response.context['total_analyses'], 3)
        self.assertEqual(response.context['fake_count'], 2)
        self.assertEqual(response.context['real_count'], 1)


class ErrorHandlingTests(TestCase):
    def test_ml_model_error_handling(self):
        """Test ML model error handling"""
        detector = FakeProfileDetector()
        
        # Test prediction without training
        profile_data = {
            'followers_count': 100,
            'following_count': 50,
            'posts_count': 10,
        }
        
        # This should trigger model training
        prediction = detector.predict_profile(profile_data)
        self.assertIsNotNone(prediction)

    def test_form_validation_errors(self):
        """Test form validation error messages"""
        form_data = {
            'platform': 'generic',
            'username': '',
            'profile_url': ''
        }
        
        form = ProfileAnalysisForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Please provide either a profile URL or username.', str(form.errors))


# Run specific test
if __name__ == '__main__':
    # You can run specific test classes like this:
    # python manage.py test detection.tests.ModelTests
    # python manage.py test detection.tests.ViewTests.test_home_view
    pass