from django.apps import AppConfig

class DetectionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'detection'
    
    def ready(self):
        # Import and train ML model when app is ready
        try:
            from .ml_model import FakeProfileDetector
            detector = FakeProfileDetector()
            detector.load_model()  # This will train if no model exists
        except Exception as e:
            print(f"Error initializing ML model: {e}")