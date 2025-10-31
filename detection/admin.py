from django.contrib import admin
from .models import ProfileAnalysis, AnalysisFeature, MLModel

class AnalysisFeatureInline(admin.TabularInline):
    model = AnalysisFeature
    extra = 0

@admin.register(ProfileAnalysis)
class ProfileAnalysisAdmin(admin.ModelAdmin):
    list_display = ['username', 'status', 'fake_probability', 'confidence_score', 'created_at']
    list_filter = ['status', 'verified', 'profile_picture', 'created_at']
    search_fields = ['username', 'full_name', 'profile_url']
    readonly_fields = ['created_at', 'analyzed_at']
    inlines = [AnalysisFeatureInline]

@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'version', 'accuracy', 'is_active', 'created_at']
    list_editable = ['is_active']
    readonly_fields = ['created_at']

admin.site.register(AnalysisFeature)