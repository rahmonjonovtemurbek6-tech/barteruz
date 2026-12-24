from django.contrib import admin
from django.contrib.auth import get_user_model
from django.utils.html import format_html

from .models import Category, ContactMessage, Listing, Order, OrderItem, Profile, BarterOffer, Exchange, Review, Conversation, ChatMessage, PublicProfile, Notification, AbuseReport, PaymentAttempt, DeviceRegistration

admin.site.site_header = 'BarterUz Admin'
admin.site.site_title = 'BarterUz'
admin.site.index_title = 'Boshqaruv paneli'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('icon', 'name', 'slug', 'order')
    list_display_links = ('name',)
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('thumb', 'title', 'price', 'category', 'type', 'owner', 'is_active', 'created_at')
    list_display_links = ('thumb', 'title')
    list_editable = ('is_active',)
    list_filter = ('is_active', 'type', 'category', 'city')
    search_fields = ('title', 'description', 'owner__username')
    date_hierarchy = 'created_at'
    actions = ['hide', 'show']

    @admin.display(description='Rasm')
    def thumb(self, o):
        if o.image:
            return format_html('<img src="{}" style="width:44px;height:44px;object-fit:cover;border-radius:8px">', o.image.url)
        return o.category.icon

    @admin.action(description="Tanlangan e'lonlarni yashirish")
    def hide(self, request, qs):
        qs.update(is_active=False)

    @admin.action(description="Tanlangan e'lonlarni faollashtirish")
    def show(self, request, qs):
        qs.update(is_active=True)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('listing', 'title', 'price', 'qty')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'total', 'payment', 'status', 'created_at')
    list_editable = ('status',)
    list_filter = ('status', 'payment')
    search_fields = ('name', 'phone', 'user__username')
    inlines = [OrderItemInline]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'message', 'is_read', 'created_at')
    list_editable = ('is_read',)
    list_filter = ('is_read',)


admin.site.register(Profile)

_index = admin.site.index


def index(request, extra_context=None):
    User = get_user_model()
    stats = [("E'lonlar", Listing.objects.filter(is_active=True).count()), ('Foydalanuvchilar', User.objects.count()),
             ('Yangi buyurtmalar', Order.objects.filter(status='pending').count()),
             ("O'qilmagan xabarlar", ContactMessage.objects.filter(is_read=False).count())]
    return _index(request, {**(extra_context or {}), 'stats': stats})


admin.site.index = index


@admin.register(BarterOffer)
class BarterOfferAdmin(admin.ModelAdmin):
    list_display=('id','sender','receiver','offered_listing','requested_listing','status','created_at')
    list_filter=('status','created_at')
    search_fields=('sender__username','receiver__username','offered_listing__title','requested_listing__title')

@admin.register(Exchange)
class ExchangeAdmin(admin.ModelAdmin):
    list_display=('id','offer','status','sender_confirmed','receiver_confirmed','created_at')
    list_filter=('status',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display=('id','author','target','rating','exchange','created_at')
    list_filter=('rating',)

admin.site.register(Conversation)
admin.site.register(ChatMessage)
admin.site.register(PublicProfile)

admin.site.register(Notification)
admin.site.register(AbuseReport)
admin.site.register(PaymentAttempt)
admin.site.register(DeviceRegistration)
