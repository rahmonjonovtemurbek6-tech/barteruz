from django.urls import path
from . import views as v

urlpatterns = [
    path('auth/register', v.register), path('auth/login', v.login), path('auth/me', v.me),
    path('categories', v.categories),
    path('listings', v.listings), path('listings/mine', v.my_listings), path('listings/<int:pk>', v.listing_detail),
    path('cart', v.cart), path('cart/<int:pk>', v.cart_item),
    path('favorites', v.favorites), path('favorites/<int:pk>', v.favorite_toggle),
    path('orders', v.orders), path('orders/<int:pk>', v.order_detail),
    path('profile', v.profile), path('contact', v.contact),
    path('barter/offers', v.barter_offers), path('barter/offers/<int:pk>/decision', v.offer_decision),
    path('chat/conversations', v.conversations), path('chat/conversations/<int:pk>/messages', v.chat_messages),
    path('exchanges/<int:pk>/confirm', v.exchange_confirm), path('exchanges/<int:pk>/dispute', v.exchange_dispute),
    path('reviews', v.reviews), path('profile/qr', v.my_qr_profile), path('public-profile/<uuid:public_id>', v.public_profile),
    path('ai/matches', v.ai_match), path('admin/stats', v.admin_stats),
    path('notifications', v.notifications), path('notifications/<int:pk>/read', v.notification_read),
    path('reports', v.abuse_reports), path('reviews/user/<int:user_id>', v.reviews_for_user),
    path('profile/qr.png', v.qr_image), path('devices', v.register_device),
    path('orders/<int:order_id>/payments', v.create_payment), path('listings/<int:pk>/edit', v.edit_listing),
    path('auth/request-code', v.request_code),
]
