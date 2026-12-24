from django.conf import settings
from django.db import models

U = settings.AUTH_USER_MODEL


class Category(models.Model):
    slug = models.SlugField('Kalit', unique=True)
    name = models.CharField('Nomi', max_length=60)
    icon = models.CharField('Belgi (emoji)', max_length=8, default='🎁')
    order = models.PositiveSmallIntegerField('Tartib', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name, verbose_name_plural = 'Kategoriya', 'Kategoriyalar'

    def __str__(self):
        return f'{self.icon} {self.name}'


class Listing(models.Model):
    TYPES = [('sale', 'Sotiladi'), ('barter', 'Barter')]
    owner = models.ForeignKey(U, on_delete=models.CASCADE, related_name='listings', verbose_name='Egasi')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name='Kategoriya')
    title = models.CharField('Nomi', max_length=120)
    description = models.TextField('Tavsif', blank=True)
    price = models.PositiveIntegerField("Narxi (so'm)")
    city = models.CharField('Shahar', max_length=60, default='Toshkent')
    type = models.CharField('Turi', max_length=10, choices=TYPES, default='sale')
    image = models.ImageField('Rasm', upload_to='listings/', blank=True)
    is_active = models.BooleanField('Faol', default=True)
    created_at = models.DateTimeField('Sana', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name, verbose_name_plural = "E'lon", "E'lonlar"

    def __str__(self):
        return self.title


class Profile(models.Model):
    user = models.OneToOneField(U, on_delete=models.CASCADE)
    phone = models.CharField('Telefon', max_length=30, blank=True)
    address = models.CharField('Manzil', max_length=200, blank=True)

    class Meta:
        verbose_name, verbose_name_plural = 'Profil', 'Profillar'

    def __str__(self):
        return str(self.user)


class CartItem(models.Model):
    user = models.ForeignKey(U, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    qty = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('user', 'listing')


class Favorite(models.Model):
    user = models.ForeignKey(U, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'listing')


class Order(models.Model):
    STATUS = [('pending', 'Yetkazilmoqda'), ('done', 'Tugallangan'), ('cancelled', 'Bekor qilingan')]
    PAY = [('click', 'Click'), ('payme', 'Payme'), ('cash', 'Naqd pul')]
    user = models.ForeignKey(U, on_delete=models.CASCADE, related_name='orders', verbose_name='Foydalanuvchi')
    name = models.CharField('Ism', max_length=120)
    phone = models.CharField('Telefon', max_length=30)
    address = models.CharField('Manzil', max_length=200)
    payment = models.CharField("To'lov", max_length=10, choices=PAY, default='click')
    status = models.CharField('Holati', max_length=10, choices=STATUS, default='pending')
    total = models.PositiveBigIntegerField('Jami', default=0)
    created_at = models.DateTimeField('Sana', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name, verbose_name_plural = 'Buyurtma', 'Buyurtmalar'

    def __str__(self):
        return f'#{self.pk} {self.name}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    listing = models.ForeignKey(Listing, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=120)
    price = models.PositiveIntegerField()
    qty = models.PositiveIntegerField(default=1)


class ContactMessage(models.Model):
    name = models.CharField('Ism', max_length=120)
    message = models.TextField('Xabar')
    is_read = models.BooleanField("O'qilgan", default=False)
    created_at = models.DateTimeField('Sana', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name, verbose_name_plural = 'Xabar', 'Xabarlar'

    def __str__(self):
        return f'{self.name}: {self.message[:40]}'


# --- BarterUz World: exchange, trust, chat and public profile ---
import uuid

class BarterOffer(models.Model):
    STATUS = [('pending', 'Kutilmoqda'), ('accepted', 'Qabul qilindi'), ('rejected', 'Rad etildi'), ('cancelled', 'Bekor qilindi')]
    sender = models.ForeignKey(U, on_delete=models.CASCADE, related_name='sent_barter_offers')
    receiver = models.ForeignKey(U, on_delete=models.CASCADE, related_name='received_barter_offers')
    offered_listing = models.ForeignKey(Listing, on_delete=models.PROTECT, related_name='offers_made')
    requested_listing = models.ForeignKey(Listing, on_delete=models.PROTECT, related_name='offers_received')
    cash_difference = models.PositiveBigIntegerField(default=0)
    message = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-created_at']
    def __str__(self): return f'Barter #{self.pk}: {self.offered_listing} → {self.requested_listing}'

class Exchange(models.Model):
    STATUS = [('awaiting', 'Tasdiq kutilmoqda'), ('in_progress', 'Jarayonda'), ('completed', 'Yakunlandi'), ('disputed', 'Nizoli'), ('cancelled', 'Bekor qilindi')]
    offer = models.OneToOneField(BarterOffer, on_delete=models.PROTECT, related_name='exchange')
    status = models.CharField(max_length=16, choices=STATUS, default='awaiting')
    sender_confirmed = models.BooleanField(default=False)
    receiver_confirmed = models.BooleanField(default=False)
    tracking_note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    def __str__(self): return f'Almashtirish #{self.pk}'

class Review(models.Model):
    exchange = models.ForeignKey(Exchange, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(U, on_delete=models.CASCADE, related_name='barter_reviews')
    target = models.ForeignKey(U, on_delete=models.CASCADE, related_name='received_reviews')
    rating = models.PositiveSmallIntegerField()
    comment = models.CharField(max_length=1000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['exchange', 'author'], name='one_review_per_exchange_user')]
        ordering = ['-created_at']
    def __str__(self): return f'{self.rating}/5 — {self.author}'

class Conversation(models.Model):
    participants = models.ManyToManyField(U, related_name='barter_conversations')
    offer = models.ForeignKey(BarterOffer, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class ChatMessage(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(U, on_delete=models.CASCADE, related_name='barter_messages')
    body = models.CharField(max_length=3000)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['created_at']

class PublicProfile(models.Model):
    user = models.OneToOneField(U, on_delete=models.CASCADE, related_name='public_profile')
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    qr_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'QR: {self.user}'


class Notification(models.Model):
    user = models.ForeignKey(U, on_delete=models.CASCADE, related_name='barter_notifications')
    title = models.CharField(max_length=160)
    body = models.CharField(max_length=500, blank=True)
    kind = models.CharField(max_length=40, default='general')
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-created_at']

class AbuseReport(models.Model):
    STATUS = [('open','Ochiq'),('reviewing','Ko‘rib chiqilmoqda'),('resolved','Hal qilindi'),('rejected','Rad etildi')]
    reporter = models.ForeignKey(U, on_delete=models.CASCADE, related_name='abuse_reports')
    listing = models.ForeignKey(Listing, null=True, blank=True, on_delete=models.SET_NULL)
    reported_user = models.ForeignKey(U, null=True, blank=True, on_delete=models.SET_NULL, related_name='reports_against')
    reason = models.CharField(max_length=80)
    details = models.TextField(max_length=2000, blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['-created_at']

class PaymentAttempt(models.Model):
    STATUS = [('created','Yaratildi'),('pending','Kutilmoqda'),('paid','To‘landi'),('failed','Xato'),('refunded','Qaytarildi')]
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    provider = models.CharField(max_length=20, choices=[('click','Click'),('payme','Payme')])
    amount = models.PositiveBigIntegerField()
    status = models.CharField(max_length=12, choices=STATUS, default='created')
    provider_reference = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class DeviceRegistration(models.Model):
    user = models.ForeignKey(U, on_delete=models.CASCADE, related_name='push_devices')
    token = models.CharField(max_length=500, unique=True)
    platform = models.CharField(max_length=20, default='web')
    created_at = models.DateTimeField(auto_now_add=True)


class PhoneVerification(models.Model):
    token = models.UUIDField(default=uuid.uuid4, editable=False)
    phone = models.CharField(max_length=20)
    telegram_user_id = models.BigIntegerField(null=True, blank=True)
    code_hash = models.CharField(max_length=128, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    verified_at = models.DateTimeField(null=True, blank=True)
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
