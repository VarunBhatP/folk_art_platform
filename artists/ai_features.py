import requests
import base64
from django.conf import settings
from django.core.files.base import ContentFile
import io
from PIL import Image

def apply_art_style(image_file, style='warli'):
    """
    Simple style transfer using DeepAI API (free tier available)
    """
    try:
        # Convert image to base64
        img = Image.open(image_file)
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        # DeepAI API call (you'll need to get free API key)
        response = requests.post(
            "https://api.deepai.org/api/neural-style",
            data={
                'content': f'data:image/jpeg;base64,{img_base64}',
                'style': get_style_url(style)
            },
            headers={'api-key': settings.DEEPAI_API_KEY}  # Add this to settings
        )
        
        if response.status_code == 200:
            result_url = response.json()['output_url']
            return result_url
        return None
    except Exception as e:
        print(f"Style transfer error: {e}")
        return None

def get_style_url(style):
    """Map folk art styles to reference images"""
    style_map = {
        'warli': 'https://example.com/warli-reference.jpg',
        'madhubani': 'https://example.com/madhubani-reference.jpg',
        'pithora': 'https://example.com/pithora-reference.jpg'
    }
    return style_map.get(style, style_map['warli'])
