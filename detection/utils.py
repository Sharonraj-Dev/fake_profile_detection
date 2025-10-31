import re
import requests
from bs4 import BeautifulSoup
from textblob import TextBlob
import nltk
from urllib.parse import urlparse
import time
import zipfile


# Download required NLTK data
def download_nltk_data():
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')
download_nltk_data()
def download_nltk_data():
    try:
        nltk.data.find('tokenizers/punkt')
    except (LookupError, zipfile.BadZipFile):
        nltk.download('punkt', quiet=True)

download_nltk_data()
class ProfileAnalyzer:
    @staticmethod
    def extract_features(profile_data):
        """Extract features from profile data for ML model"""
        features = {}
        
        # Basic counts
        features['followers_count'] = profile_data.get('followers_count', 0)
        features['following_count'] = profile_data.get('following_count', 0)
        features['posts_count'] = profile_data.get('posts_count', 0)
        features['account_age_days'] = profile_data.get('account_age_days', 0)
        
        # Derived features
        features['followers_following_ratio'] = (
            features['followers_count'] / (features['following_count'] + 1)
        )
        features['posts_per_day'] = (
            features['posts_count'] / (features['account_age_days'] + 1)
        )
        
        # Boolean features
        features['profile_picture'] = 1 if profile_data.get('profile_picture') else 0
        features['verified'] = 1 if profile_data.get('verified') else 0
        
        # Text-based features
        features['bio_length'] = len(profile_data.get('bio', ''))
        features['name_similarity'] = ProfileAnalyzer.calculate_name_similarity(
            profile_data.get('username', ''),
            profile_data.get('full_name', '')
        )
        
        return features
    
    @staticmethod
    def calculate_name_similarity(username, full_name):
        """Calculate similarity between username and full name"""
        if not username or not full_name:
            return 0.0
        
        username_lower = username.lower()
        full_name_lower = full_name.lower()
        
        # Check if username contains parts of full name
        name_parts = full_name_lower.split()
        matches = 0
        
        for part in name_parts:
            if len(part) > 2 and part in username_lower:
                matches += 1
        
        similarity = matches / len(name_parts) if name_parts else 0
        return similarity
    
    @staticmethod
    def analyze_bio_sentiment(bio):
        """Analyze sentiment of bio text"""
        if not bio:
            return 0.0
        
        analysis = TextBlob(bio)
        return analysis.sentiment.polarity
    
    @staticmethod
    def validate_email(email):
        """Validate email format and common patterns"""
        if not email:
            return False
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))

class SocialMediaScraper:
    @staticmethod
    def simulate_profile_data(username, platform='generic'):
        """Simulate fetching profile data (in real project, integrate with actual APIs)"""
        # This is a simulation - replace with actual API calls
        import random
        
        # Different patterns for fake vs real profiles
        if random.random() < 0.3:  # 30% chance of fake profile
            return {
                'username': username,
                'full_name': f"User{random.randint(1000, 9999)}",
                'followers_count': random.randint(0, 100),
                'following_count': random.randint(500, 5000),
                'posts_count': random.randint(0, 10),
                'bio': random.choice(['', 'Hello world!', 'Follow me!']),
                'profile_picture': random.choice([True, False]),
                'verified': False,
                'account_age_days': random.randint(1, 30),
            }
        else:  # Real profile
            return {
                'username': username,
                'full_name': f"Real User {random.randint(1, 100)}",
                'followers_count': random.randint(100, 10000),
                'following_count': random.randint(50, 500),
                'posts_count': random.randint(50, 1000),
                'bio': random.choice([
                    'Software engineer passionate about technology',
                    'Digital marketer and content creator',
                    'Travel enthusiast and photographer'
                ]),
                'profile_picture': True,
                'verified': random.choice([True, False]),
                'account_age_days': random.randint(365, 2000),
            }