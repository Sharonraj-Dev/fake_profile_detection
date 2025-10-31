# check_templates.py
import os
from django.template import Template, TemplateSyntaxError
from django.conf import settings

def check_template(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try to compile the template
        Template(content)
        print(f"✓ Template is valid: {file_path}")
        return True
    except TemplateSyntaxError as e:
        print(f"✗ Template error in {file_path}: {e}")
        return False
    except Exception as e:
        print(f"✗ Other error in {file_path}: {e}")
        return False

# Check all templates
template_files = [
    'detection/templates/detection/base.html',
    'detection/templates/detection/home.html', 
    'detection/templates/detection/analyze_profile.html',
    'detection/templates/detection/result.html',
    'detection/templates/detection/dashboard.html',
    'detection/templates/detection/about.html'
]

for template_file in template_files:
    if os.path.exists(template_file):
        check_template(template_file)
    else:
        print(f"✗ File not found: {template_file}")