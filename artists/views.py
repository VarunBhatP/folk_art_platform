from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import Q
from .models import Artwork, ArtistProfile, Comment
from .forms import ArtworkForm, ArtistProfileForm, CommentForm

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
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
