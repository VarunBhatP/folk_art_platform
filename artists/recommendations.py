from django.db.models import Count, Q
from .models import Artwork, ArtworkInteraction
from collections import Counter

def get_recommended_artworks(user, limit=6):
    """Simple recommendation based on user interactions"""
    if not user.is_authenticated:
        return Artwork.objects.order_by('-views')[:limit]
    
    # Get user's interaction history
    user_interactions = ArtworkInteraction.objects.filter(user=user)
    
    if not user_interactions.exists():
        return Artwork.objects.order_by('-views')[:limit]
    
    # Get art forms user has interacted with
    preferred_forms = user_interactions.values_list('artwork__art_form', flat=True)
    form_counts = Counter(preferred_forms)
    top_forms = [form for form, count in form_counts.most_common(2)]
    
    # Recommend similar art forms
    recommendations = Artwork.objects.filter(
        art_form__in=top_forms
    ).exclude(
        id__in=user_interactions.values_list('artwork_id', flat=True)
    ).order_by('-views', '-created_at')[:limit]
    
    return recommendations
