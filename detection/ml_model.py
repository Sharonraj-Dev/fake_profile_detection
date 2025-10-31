import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
import os
from django.conf import settings
def save_model(self):
    """Save the trained model"""
    models_dir = os.path.join(settings.BASE_DIR, 'data', 'trained_models')
    os.makedirs('data/trained_models', exist_ok=True)
# This will not raise an error if the directory exists

    model_path = os.path.join(models_dir, 'fake_profile_detector.joblib')
    scaler_path = os.path.join(models_dir, 'scaler.joblib')

    joblib.dump(self.model, model_path)
    joblib.dump(self.scaler, scaler_path)

    print(f"Model saved to {model_path}")
class FakeProfileDetector:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.features = [
            'followers_count', 'following_count', 'posts_count',
            'followers_following_ratio', 'posts_per_day', 'account_age_days',
            'profile_picture', 'verified', 'bio_length', 'name_similarity'
        ]
        
    def create_sample_data(self):
        """Create sample training data for demonstration"""
        np.random.seed(42)
        n_samples = 1000
        
        data = {
            'followers_count': np.concatenate([
                np.random.randint(0, 100, n_samples//2),  # Fake profiles
                np.random.randint(100, 10000, n_samples//2)  # Real profiles
            ]),
            'following_count': np.concatenate([
                np.random.randint(100, 5000, n_samples//2),  # Fake profiles
                np.random.randint(0, 1000, n_samples//2)  # Real profiles
            ]),
            'posts_count': np.concatenate([
                np.random.randint(0, 10, n_samples//2),  # Fake profiles
                np.random.randint(10, 1000, n_samples//2)  # Real profiles
            ]),
            'account_age_days': np.concatenate([
                np.random.randint(1, 30, n_samples//2),  # Fake profiles
                np.random.randint(100, 2000, n_samples//2)  # Real profiles
            ]),
            'profile_picture': np.concatenate([
                np.random.choice([0, 1], n_samples//2, p=[0.3, 0.7]),  # Fake profiles
                np.random.choice([0, 1], n_samples//2, p=[0.05, 0.95])  # Real profiles
            ]),
            'verified': np.concatenate([
                np.zeros(n_samples//2),  # Fake profiles
                np.random.choice([0, 1], n_samples//2, p=[0.8, 0.2])  # Real profiles
            ]),
        }
        
        df = pd.DataFrame(data)
        
        # Calculate derived features
        df['followers_following_ratio'] = df['followers_count'] / (df['following_count'] + 1)
        df['posts_per_day'] = df['posts_count'] / (df['account_age_days'] + 1)
        df['bio_length'] = np.concatenate([
            np.random.randint(0, 50, n_samples//2),  # Fake profiles
            np.random.randint(20, 200, n_samples//2)  # Real profiles
        ])
        df['name_similarity'] = np.concatenate([
            np.random.uniform(0, 0.3, n_samples//2),  # Fake profiles
            np.random.uniform(0.4, 0.9, n_samples//2)  # Real profiles
        ])
        
        # Target variable (1 for fake, 0 for real)
        df['is_fake'] = np.concatenate([np.ones(n_samples//2), np.zeros(n_samples//2)])
        
        return df
    
    def train_model(self):
        """Train the fake profile detection model"""
        # Create sample data
        df = self.create_sample_data()
        
        # Prepare features and target
        X = df[self.features]
        y = df['is_fake']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model trained with accuracy: {accuracy:.4f}")
        print(classification_report(y_test, y_pred))
        
        return accuracy
    
    def predict_profile(self, profile_data):
        """Predict if a profile is fake"""
        if self.model is None:
            self.load_model()
        
        # Prepare features
        features = np.array([[
            profile_data.get('followers_count', 0),
            profile_data.get('following_count', 0),
            profile_data.get('posts_count', 0),
            profile_data.get('followers_following_ratio', 0),
            profile_data.get('posts_per_day', 0),
            profile_data.get('account_age_days', 0),
            profile_data.get('profile_picture', 0),
            profile_data.get('verified', 0),
            profile_data.get('bio_length', 0),
            profile_data.get('name_similarity', 0),
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Make prediction
        probability = self.model.predict_proba(features_scaled)[0][1]
        prediction = self.model.predict(features_scaled)[0]
        
        # Get feature importance
        feature_importance = dict(zip(self.features, self.model.feature_importances_))
        
        return {
            'is_fake': bool(prediction),
            'fake_probability': float(probability),
            'confidence_score': float(max(probability, 1 - probability)),
            'feature_importance': feature_importance
        }
    
    def save_model(self):
        """Save the trained model"""
        models_dir = os.path.join(settings.BASE_DIR, 'data', 'trained_models')
        os.makedirs('data/trained_models', exist_ok=True)

        
        model_path = os.path.join(models_dir, 'fake_profile_detector.joblib')
        scaler_path = os.path.join(models_dir, 'scaler.joblib')
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
        
        print(f"Model saved to {model_path}")
    
    def load_model(self):
        """Load the trained model"""
        try:
            models_dir = os.path.join(settings.BASE_DIR, 'data', 'trained_models')
            model_path = os.path.join(models_dir, 'fake_profile_detector.joblib')
            scaler_path = os.path.join(models_dir, 'scaler.joblib')
            
            self.model = joblib.load(model_path)
            self.scaler = joblib.load(scaler_path)
            print("Model loaded successfully")
        except FileNotFoundError:
            print("No trained model found. Training new model...")
            self.train_model()
            self.save_model()