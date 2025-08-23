from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
from django.views import View
import json
import base64

from .models import Artwork, ArtistProfile, Comment, Cart, CartItem, Order, OrderItem
from .forms import ArtworkForm, ArtistProfileForm, CommentForm, CustomUserCreationForm

# Custom login view
def custom_login(request):
    print(f"=== LOGIN VIEW ===")
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            print(f"✅ USER LOGGED IN! Username: {username}")
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('home')
        else:
            print(f"❌ LOGIN FAILED! Username: {username}")
            messages.error(request, 'Invalid username or password.')
    return render(request, 'registration/login.html')

# Custom logout view
class CustomLogoutView(View):
    def dispatch(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, 'You have been logged out successfully!')
        return redirect('home')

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
    print(f"=== UPLOAD ARTWORK VIEW ===")
    print(f"Method: {request.method}")
    print(f"User: {request.user}")

    if request.method == 'POST':
        print("POST request received!")
        print(f"POST data: {dict(request.POST)}")
        print(f"FILES data: {dict(request.FILES)}")

        form = ArtworkForm(request.POST, request.FILES)
        if form.is_valid():
            print("Form is valid!")
            artwork = form.save(commit=False)
            artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
            artwork.artist = artist_profile
            artwork.save()
            print(f"✅ ARTWORK SAVED! ID: {artwork.id}, Title: {artwork.title}")
            messages.success(request, f'Artwork \"{artwork.title}\" uploaded successfully!')
            return redirect('artwork_detail', pk=artwork.pk)
        else:
            print(f"❌ Form errors: {form.errors}")
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ArtworkForm()
    return render(request, 'artists/upload_artwork.html', {'form': form})

def register(request):
    print(f"=== REGISTER VIEW ===")
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            ArtistProfile.objects.create(user=user)
            login(request, user)
            print(f"✅ USER REGISTERED! Username: {user.username}")
            messages.success(request, f'Welcome to Folk Art Platform, {user.first_name}!')
            return redirect('home')
        else:
            print(f"❌ Registration errors: {form.errors}")
            messages.error(request, 'Please correct the errors below.')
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
        format, imgstr = image_data.split(';base64,')
        ext = format.split('/')[-1]
        # Ensure the image is saved inside the "artworks/" directory within MEDIA_ROOT so Django can serve it correctly.
        safe_title = "_".join(title.split())[:50]  # rudimentary slugify to avoid unsafe characters
        image_file = ContentFile(base64.b64decode(imgstr), name=f'artworks/{safe_title}.{ext}')
        artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
        artwork = Artwork.objects.create(
            artist=artist_profile,
            title=title,
            description="Created with Folk Art Creator",
            art_form='other',
            image=image_file,
            price=0.00
        )
        return JsonResponse({'success': True, 'artwork_id': artwork.id})
    return JsonResponse({'success': False})

def discover_art(request):
    if request.user.is_authenticated:
        try:
            artist_profile = ArtistProfile.objects.get(user=request.user)
            user_art_forms = artist_profile.artworks.values_list('art_form', flat=True)
            if user_art_forms:
                recommended_artworks = Artwork.objects.filter(
                    art_form__in=user_art_forms
                ).exclude(artist__user=request.user)[:6]
            else:
                recommended_artworks = Artwork.objects.order_by('-views')[:6]
        except ArtistProfile.DoesNotExist:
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
    print(f"=== PROFILE VIEW ===")
    artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        profile_form = ArtistProfileForm(request.POST, request.FILES, instance=artist_profile)
        if profile_form.is_valid():
            profile_form.save()
            print(f"✅ PROFILE UPDATED! User: {request.user.username}")
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
        else:
            print(f"❌ Profile errors: {profile_form.errors}")
            messages.error(request, 'Please correct the errors below.')
    else:
        profile_form = ArtistProfileForm(instance=artist_profile)
    context = {
        'artist_profile': artist_profile,
        'profile_form': profile_form,
    }
    return render(request, 'artists/profile.html', context)

@login_required
def my_artworks(request):
    try:
        artist_profile = ArtistProfile.objects.get(user=request.user)
        artworks = artist_profile.artworks.all()
        total_views = sum(artwork.views for artwork in artworks)
        total_comments = sum(artwork.comments.count() for artwork in artworks)
    except ArtistProfile.DoesNotExist:
        artworks = []
        total_views = 0
        total_comments = 0
    context = {
        'artworks': artworks,
        'total_artworks': len(artworks),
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
    context = {
        'form': form,
        'artwork': artwork,
    }
    return render(request, 'artists/edit_artwork.html', context)

@login_required
def delete_artwork(request, pk):
    artwork = get_object_or_404(Artwork, pk=pk, artist__user=request.user)
    if request.method == 'POST':
        artwork_title = artwork.title
        artwork.delete()
        messages.success(request, f'Artwork \"{artwork_title}\" has been deleted successfully!')
        return redirect('my_artworks')
    context = {'artwork': artwork}
    return render(request, 'artists/delete_artwork.html', context)

@login_required
def export_compliance(request):
    artist_profile, created = ArtistProfile.objects.get_or_create(user=request.user)
    checklist = [
        {
            'item': 'Product Quality Standards',
            'description': 'Ensure your handicrafts meet international quality benchmarks.',
        },
        {
            'item': 'Origin Labeling & Documentation',
            'description': 'Proper labeling with country of origin and authenticity certificates.',
        },
        {
            'item': 'Export-Grade Packaging',
            'description': 'Protective packaging that meets international shipping standards.',
        },
        {
            'item': 'Legal Compliance',
            'description': 'Valid export licenses and destination country regulations.',
        },
        {
            'item': 'Cultural Heritage Certification',
            'description': 'Documentation proving authentic traditional art form.',
        },
        {
            'item': 'Sustainable Practices',
            'description': 'Environmental and ethical labor standards compliance.',
        }
    ]
    if request.method == 'POST':
        artist_profile.export_compliance_status = True
        artist_profile.save()
        messages.success(request, 'Congratulations! Your products are now marked as Export Ready.')
        return redirect('export_compliance')
    context = {
        'checklist': checklist,
        'is_export_ready': artist_profile.is_export_ready,
        'compliance_done': artist_profile.export_compliance_status,
        'is_verified_artist': artist_profile.is_verified,
    }
    return render(request, 'artists/export_compliance.html', context)

@login_required
def add_to_cart(request, artwork_id):
    artwork = get_object_or_404(Artwork, pk=artwork_id, is_for_sale=True)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, artwork=artwork)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'Added \"{artwork.title}\" to your cart!')
    return redirect('view_cart')

@login_required
def view_cart(request):
    try:
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()
    except Cart.DoesNotExist:
        cart = None
        items = []
    total_price = sum(item.subtotal for item in items) if items else 0
    total_items = sum(item.quantity for item in items) if items else 0
    context = {
        'cart_items': items,
        'cart': cart,
        'total_price': total_price,
        'total_items': total_items,
    }
    return render(request, 'artists/cart.html', context)

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    artwork_title = cart_item.artwork.title
    cart_item.delete()
    messages.success(request, f'Removed \"{artwork_title}\" from your cart!')
    return redirect('view_cart')

@login_required
def update_cart_quantity(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
        return redirect('view_cart')
    return redirect('view_cart')

@login_required
def checkout(request):
    try:
        cart = Cart.objects.get(user=request.user)
        if not cart.items.exists():
            messages.error(request, 'Your cart is empty!')
            return redirect('view_cart')
    except Cart.DoesNotExist:
        messages.error(request, 'Your cart is empty!')
        return redirect('view_cart')
    context = {
        'cart': cart,
        'cart_items': cart.items.all(),
        'total_price': cart.total_price,
    }
    return render(request, 'artists/checkout.html', context)

@login_required
def process_payment(request):
    if request.method == 'POST':
        try:
            cart = Cart.objects.get(user=request.user)
            order = Order.objects.create(
                user=request.user,
                total_amount=cart.total_price,
                status='paid',
                payment_id=f'dummy_payment_{request.user.id}_{cart.id}'
            )
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    artwork=cart_item.artwork,
                    quantity=cart_item.quantity,
                    price=cart_item.artwork.price
                )
            cart.items.all().delete()
            messages.success(request, f'Payment successful! Order #{order.id} has been placed.')
            return redirect('payment_success', order_id=order.id)
        except Cart.DoesNotExist:
            messages.error(request, 'Cart not found!')
            return redirect('view_cart')
        except Exception as e:
            messages.error(request, f'Payment failed: {str(e)}')
            return redirect('checkout')
    return redirect('checkout')

@login_required
def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    context = {
        'order': order,
        'order_items': order.items.all(),
    }
    return render(request, 'artists/payment_success.html', context)

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {'orders': orders}
    return render(request, 'artists/my_orders.html', context)
