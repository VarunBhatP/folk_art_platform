from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class ArtistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    art_forms = models.CharField(max_length=200, help_text="e.g., Warli, Madhubani, Pithora")
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    export_compliance_status = models.BooleanField(default=False, help_text="Export Ready certification")
    
    @property
    def is_verified(self):
        """Return True if artist has uploaded at least 3 artworks"""
        return self.artworks.count() >= 3
    
    @property
    def verification_progress(self):
        """Return progress towards verification (0-100)"""
        count = self.artworks.count()
        return min(int((count / 3) * 100), 100)
    
    @property
    def is_export_ready(self):
        return self.export_compliance_status and self.is_verified
    
    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

class Artwork(models.Model):
    FOLK_ART_CHOICES = [
        ('warli', 'Warli'),
        ('madhubani', 'Madhubani'),
        ('pithora', 'Pithora'),
        ('other', 'Other Folk Art'),
    ]
    
    artist = models.ForeignKey(ArtistProfile, on_delete=models.CASCADE, related_name='artworks')
    title = models.CharField(max_length=200)
    description = models.TextField()
    art_form = models.CharField(max_length=20, choices=FOLK_ART_CHOICES)
    image = models.ImageField(upload_to='artworks/')
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    is_for_sale = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('artwork_detail', kwargs={'pk': self.pk})

class Comment(models.Model):
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f'Comment by {self.user.username} on {self.artwork.title}'


class ArtistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100, blank=True)
    art_forms = models.CharField(max_length=200, help_text="e.g., Warli, Madhubani, Pithora")
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    export_compliance_status = models.BooleanField(default=False, help_text="Export Ready certification")
    
    @property
    def is_verified(self):
        return self.artworks.count() >= 3
    
    @property
    def verification_progress(self):
        count = self.artworks.count()
        return min(int((count / 3) * 100), 100)
    
    @property
    def is_export_ready(self):
        return self.export_compliance_status and self.is_verified
    
    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

class Artwork(models.Model):
    FOLK_ART_CHOICES = [
        ('warli', 'Warli'),
        ('madhubani', 'Madhubani'),
        ('pithora', 'Pithora'),
        ('other', 'Other Folk Art'),
    ]
    
    artist = models.ForeignKey(ArtistProfile, on_delete=models.CASCADE, related_name='artworks')
    title = models.CharField(max_length=200)
    description = models.TextField()
    art_form = models.CharField(max_length=20, choices=FOLK_ART_CHOICES)
    image = models.ImageField(upload_to='artworks/')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # NEW PRICE FIELD
    is_for_sale = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('artwork_detail', kwargs={'pk': self.pk})

class Comment(models.Model):
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f'Comment by {self.user.username} on {self.artwork.title}'

# NEW CART MODELS
class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Cart for {self.user.username}"
    
    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())
    
    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['cart', 'artwork']
    
    def __str__(self):
        return f"{self.quantity} x {self.artwork.title}"
    
    @property
    def subtotal(self):
        return self.artwork.price * self.quantity

# ORDER MODELS
class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    
    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    artwork = models.ForeignKey(Artwork, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Store price at time of purchase
    
    def __str__(self):
        return f"{self.quantity} x {self.artwork.title}"
