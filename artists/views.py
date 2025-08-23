from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
from django import forms
import json
import base64

from .models import Artwork, ArtistProfile, Comment
from .forms import ArtworkForm, ArtistProfileForm, CommentForm


# Custom User Registration Form
class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


def home(request):
    featured_artworks = Artwork.objects.all()[:6]
    recent_artworks = Artwork.objects.all()[:8]
    context = {
        'featured_artworks': featured_artworks,
        'recent_artworks': recent_artworks,
    }
    return render(request, 'artists/home.html', context)


def artwork_gallery(request):
    artworks = Artwork.objects.all()
    art_form_filter = request.GET.get('art_form')
    search_query = request.GET.get('search')
    
    if art_form_filter:
        artworks = artworks.filter(art_form=art_form_filter)
    
    if search_query:
        artworks = artworks.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query) |
            Q(artist__user__first_name__icontains=search_query)
        )
    
    context = {
        'artworks': artworks,
        'art_form_choices': Artwork.FOLK_ART_CHOICES,
        'current_filter': art_form_filter,
        'search_query': search_query,
    }
    return render(request, 'artists/gallery.html', context)


def artwork_detail(request, pk):
    artwork = get_object_or_404(Artwork, pk=pk)
    artwork.views += 1
    artwork.save()
    
    comments = artwork.comments.all()
    comment_form = CommentForm()
    
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.artwork = artwork
            comment.user = request.user
            comment.save()
            messages.success(request, 'Your comment has been added!')
            return redirect('artwork_detail', pk=pk)
    
    context = {
        'artwork': artwork,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'artists/artwork_detail.html', context)


def artist_profile(request, pk):
    artist = get_object_or_404(ArtistProfile, pk=pk)
    artworks = artist.artworks.all()
    context = {
        'artist': artist,
        'artworks': artworks,
    }
    return render(request, 'artists/artist_profile.html', context)


@login_required
def upload_artwork(request):
    if request.method == 'POST':
        form = ArtworkForm(request.POST, request.FILES)
        if form.is_valid():
            artwork = form.save(commit=False)
            artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
            artwork.artist = artist_profile
            artwork.save()
            messages.success(request, 'Your artwork has been uploaded successfully!')
            return redirect('artwork_detail', pk=artwork.pk)
    else:
        form = ArtworkForm()
    
    return render(request, 'artists/upload_artwork.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Folk Art Platform, {user.first_name}!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def art_creator(request):
    return render(request, 'artists/art_creator.html')


@csrf_exempt
def save_canvas_art(request):
    if request.method == 'POST' and request.user.is_authenticated:
        data = json.loads(request.body)
        image_data = data['image_data']
        title = data['title']
        
        # Convert base64 to image file
        format, imgstr = image_data.split(';base64,')
        ext = format.split('/')[-1]
        image_file = ContentFile(base64.b64decode(imgstr), name=f'{title}.{ext}')
        
        # Create artwork
        artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
        artwork = Artwork.objects.create(
            artist=artist_profile,
            title=title,
            description="Created with Folk Art Creator",
            art_form='other',
            image=image_file
        )
        
        return JsonResponse({'success': True, 'artwork_id': artwork.id})
    
    return JsonResponse({'success': False})


def discover_art(request):
    # Simple recommendation logic for now (will improve with ML later)
    if request.user.is_authenticated:
        # Get art forms from user's uploaded artworks
        artist_profile = ArtistProfile.objects.filter(user=request.user).first()
        if artist_profile:
            user_art_forms = artist_profile.artworks.values_list('art_form', flat=True)
            if user_art_forms:
                recommended_artworks = Artwork.objects.filter(
                    art_form__in=user_art_forms
                ).exclude(artist__user=request.user)[:6]
            else:
                recommended_artworks = Artwork.objects.order_by('-views')[:6]
        else:
            recommended_artworks = Artwork.objects.order_by('-views')[:6]
    else:
        recommended_artworks = Artwork.objects.order_by('-views')[:6]
    
    trending_artworks = Artwork.objects.order_by('-views')[:6]
    
    context = {
        'recommended_artworks': recommended_artworks,
        'trending_artworks': trending_artworks,
    }
    return render(request, 'artists/discover.html', context)


@login_required
def profile(request):
    artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile_form = ArtistProfileForm(request.POST, request.FILES, instance=artist_profile)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        profile_form = ArtistProfileForm(instance=artist_profile)
    
    context = {
        'artist_profile': artist_profile,
        'profile_form': profile_form,
    }
    return render(request, 'artists/profile.html', context)


@login_required
def my_artworks(request):
    artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
    artworks = artist_profile.artworks.all()
    
    # Get some basic stats
    total_artworks = artworks.count()
    total_views = sum(artwork.views for artwork in artworks)
    total_comments = sum(artwork.comments.count() for artwork in artworks)
    
    context = {
        'artworks': artworks,
        'total_artworks': total_artworks,
        'total_views': total_views,
        'total_comments': total_comments,
    }
    return render(request, 'artists/my_artworks.html', context)


@login_required
def edit_artwork(request, pk):
    artwork = get_object_or_404(Artwork, pk=pk, artist__user=request.user)
    
    if request.method == 'POST':
        form = ArtworkForm(request.POST, request.FILES, instance=artwork)
        if form.is_valid():
            form.save()
            messages.success(request, 'Artwork updated successfully!')
            return redirect('artwork_detail', pk=artwork.pk)
    else:
        form = ArtworkForm(instance=artwork)
    
    return render(request, 'artists/edit_artwork.html', {'form': form, 'artwork': artwork})


@login_required
def delete_artwork(request, pk):
    artwork = get_object_or_404(Artwork, pk=pk, artist__user=request.user)
    
    if request.method == 'POST':
        artwork.delete()
        messages.success(request, 'Artwork deleted successfully!')
        return redirect('my_artworks')
    
    return render(request, 'artists/delete_artwork.html', {'artwork': artwork})
