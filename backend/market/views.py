from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from django.db.models import Q, ProtectedError
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, parser_classes, permission_classes
from .models import (
    CartItem, Category, ContactMessage, Favorite,
    Listing, Order, OrderItem, Profile, PhoneVerification
)
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
import hashlib
import re
import hmac
import secrets
from datetime import timedelta

from django.conf import settings
from rest_framework import status

from .models import PhoneVerification

from .models import CartItem, Category, ContactMessage, Favorite, Listing, Order, OrderItem, Profile

User = get_user_model()
AUTH = [IsAuthenticated]


def err(msg, code=400):
    return Response({'error': msg}, status=code)


def norm_phone(v):
    d = re.sub(r'\D', '', str(v or ''))
    return '998' + d if len(d) == 9 else d


def to_int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def listing_json(l):
    hours = int((timezone.now() - l.created_at).total_seconds() // 3600)
    return dict(id=l.id, title=l.title, description=l.description, price=l.price, city=l.city,
                category=l.category.slug, type=l.type, emoji=l.category.icon,
                image=l.image.url if l.image else None, hoursAgo=hours, owner=l.owner_id, isActive=l.is_active)


def user_json(u):
    p, _ = Profile.objects.get_or_create(user=u)
    return dict(id=u.id, username=u.username, name=u.first_name or u.username,
                phone=p.phone, address=p.address, is_staff=u.is_staff)


def session(u, code=200):
    token, _ = Token.objects.get_or_create(user=u)
    return Response({'token': token.key, 'user': user_json(u)}, status=code)


# ---------- auth ----------
@api_view(['POST'])
@authentication_classes([])
def register(request):
    d = request.data

    username = (d.get('username') or '').strip().lower()
    password = d.get('password') or ''
    name = (d.get('name') or '').strip()
    phone = norm_phone(d.get('phone'))
    code = (d.get('code') or '').strip()

    if len(username) < 3 or len(password) < 6:
        return err('Login kamida 3, parol kamida 6 belgidan iborat bo‘lsin')

    if not re.fullmatch(r'\d{6}', code):
        return err('6 xonali kodni kiriting')

    if len(phone) < 9 or len(phone) > 15:
        return err('Telefon raqam noto‘g‘ri')

    if User.objects.filter(username=username).exists():
        return err('Bu login band')

    code_hash = hashlib.sha256(code.encode()).hexdigest()

    with transaction.atomic():
        verification = PhoneVerification.objects.select_for_update().filter(
            phone=phone,
            code_hash=code_hash,
            used=False,
            verified_at__isnull=False,
            expires_at__gt=timezone.now()
        ).order_by('-created_at').first()

        if not verification:
            return err('Kod noto‘g‘ri yoki muddati tugagan')

        if User.objects.filter(profile__phone=phone).exists():
            return err('Bu telefon raqam allaqachon ishlatilgan')

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=name[:150]
        )

        Profile.objects.update_or_create(
            user=user,
            defaults={'phone': phone}
        )

        verification.used = True
        verification.save(update_fields=['used'])

    return session(user, 201)

@api_view(['POST'])
@authentication_classes([])
def request_code(request):
    phone = norm_phone(request.data.get('phone'))

    if len(phone) < 9 or len(phone) > 15:
        return err('Telefon raqam noto‘g‘ri')

    if User.objects.filter(profile__phone=phone).exists():
        return err('Bu telefon raqam allaqachon ishlatilgan')

    recent = PhoneVerification.objects.filter(
        phone=phone,
        created_at__gte=timezone.now() - timedelta(minutes=1)
    ).exists()

    if recent:
        return err('Yangi kod so‘rashdan oldin bir daqiqa kuting')

    verification = PhoneVerification.objects.create(
        phone=phone,
        expires_at=timezone.now() + timedelta(minutes=10)
    )

    bot_username = settings.TELEGRAM_BOT_USERNAME
    link = f'https://t.me/{bot_username}?start={verification.token}'

    return Response({'telegram_url': link})


@api_view(['POST'])
@authentication_classes([])
def login(request):
    u = authenticate(username=(request.data.get('username') or '').strip().lower(), password=request.data.get('password'))
    return session(u) if u else err("Login yoki parol noto'g'ri", 401)


@api_view(['GET'])
@permission_classes(AUTH)
def me(request):
    return Response(user_json(request.user))


@api_view(['GET', 'PUT'])
@permission_classes(AUTH)
def profile(request):
    u = request.user
    if request.method == 'PUT':
        p, _ = Profile.objects.get_or_create(user=u)
        d = request.data
        u.first_name = (d.get('name') or u.first_name)[:150]; u.save()
        p.phone, p.address = (d.get('phone') or '')[:30], (d.get('address') or '')[:200]; p.save()
    return Response(user_json(u))


# ---------- catalog ----------
@api_view(['GET'])
def categories(request):
    return Response([dict(id=c.slug, name=c.name, icon=c.icon) for c in Category.objects.all()])


@api_view(['GET', 'POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def listings(request):
    if request.method == 'GET':
        qs = Listing.objects.filter(is_active=True).select_related('category')
        c, q = request.GET.get('category'), request.GET.get('q')
        if c:
            qs = qs.filter(category__slug=c)
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        return Response([listing_json(l) for l in qs])
    if not request.user.is_authenticated:
        return err('Avval tizimga kiring', 401)
    d = request.data
    title, price = (d.get('title') or '').strip(), to_int(d.get('price'))
    if not title or price <= 0:
        return err("Nom va narx to'g'ri kiritilsin")
    cat = Category.objects.filter(slug=d.get('category')).first() or Category.objects.first()
    if not cat:
        return err("Kategoriyalar yo'q")
    l = Listing(owner=request.user, category=cat, title=title[:120], price=price,
                description=(d.get('description') or '').strip()[:3000], city=(d.get('city') or 'Toshkent')[:60],
                type=d.get('type') if d.get('type') in ('sale', 'barter') else 'sale')
    f = request.FILES.get('image')
    if f:
        if f.size > 5 * 1024 * 1024 or not (f.content_type or '').startswith('image/'):
            return err("Rasm 5 MB dan oshmasin va tasvir bo'lsin")
        l.image = f
    l.save()
    return Response(listing_json(l), status=201)


@api_view(['GET'])
@permission_classes(AUTH)
def my_listings(request):
    qs = Listing.objects.filter(owner=request.user).select_related('category')
    return Response([listing_json(l) for l in qs])


@api_view(['GET', 'DELETE'])
def listing_detail(request, pk):
    item = Listing.objects.filter(pk=pk, is_active=True).select_related('category').first()

    if not item:
        return err('E’lon topilmadi', 404)

    if request.method == 'GET':
        data = listing_json(item)
        data['seller_id'] = item.owner_id
        data['seller_name'] = item.owner.first_name or item.owner.username
        return Response(data)

    if not request.user.is_authenticated:
        return err('Avval tizimga kiring', 401)

    if item.owner_id != request.user.id:
        return err('Ruxsat yo‘q', 403)

    try:
        item.delete()
    except ProtectedError:  # barter takliflarida ishlatilgan e'lon
        item.is_active = False
        item.save(update_fields=['is_active'])
    return Response(status=204)


# ---------- cart ----------
def cart_json(u):
    rows = CartItem.objects.filter(user=u, listing__is_active=True).select_related('listing__category')
    return [dict(qty=c.qty, listing=listing_json(c.listing)) for c in rows]


@api_view(['GET', 'POST', 'DELETE'])
@permission_classes(AUTH)
def cart(request):
    u = request.user
    if request.method == 'POST':
        l = Listing.objects.filter(pk=to_int(request.data.get('id')), is_active=True).first()
        if not l:
            return err('Topilmadi', 404)
        c, created = CartItem.objects.get_or_create(user=u, listing=l)
        if not created:
            c.qty += 1; c.save()
    elif request.method == 'DELETE':
        CartItem.objects.filter(user=u).delete()
    return Response(cart_json(u))


@api_view(['PATCH', 'DELETE'])
@permission_classes(AUTH)
def cart_item(request, pk):
    qs = CartItem.objects.filter(user=request.user, listing_id=pk)
    if request.method == 'DELETE':
        qs.delete()
    else:
        qs.update(qty=max(1, min(99, to_int(request.data.get('qty'), 1))))
    return Response(cart_json(request.user))


# ---------- favorites ----------
def favs_json(u):
    rows = Favorite.objects.filter(user=u, listing__is_active=True).select_related('listing__category')
    return [listing_json(f.listing) for f in rows]


@api_view(['GET'])
@permission_classes(AUTH)
def favorites(request):
    return Response(favs_json(request.user))


@api_view(['POST'])
@permission_classes(AUTH)
def favorite_toggle(request, pk):
    u = request.user
    f = Favorite.objects.filter(user=u, listing_id=pk)
    if f.exists():
        f.delete()
    elif Listing.objects.filter(pk=pk, is_active=True).exists():
        Favorite.objects.create(user=u, listing_id=pk)
    return Response(favs_json(u))


# ---------- orders ----------
def order_json(o):
    return dict(id=o.id, date=o.created_at.isoformat(), status=o.status, payment=o.payment, total=o.total,
                items=[dict(qty=i.qty, listing=dict(id=i.listing_id, title=i.title, price=i.price,
                                                    emoji=i.listing.category.icon if i.listing else '📦',
                                                    image=i.listing.image.url if i.listing and i.listing.image else None))
                       for i in o.items.all()])


@api_view(['GET', 'POST'])
@permission_classes(AUTH)
def orders(request):
    u = request.user
    if request.method == 'GET':
        qs = Order.objects.filter(user=u).prefetch_related('items__listing__category')
        return Response([order_json(o) for o in qs])
    d = request.data
    name, phone, address = [(d.get(k) or '').strip() for k in ('name', 'phone', 'address')]
    if not (name and phone and address):
        return err("Barcha maydonlarni to'ldiring")
    items = list(CartItem.objects.filter(user=u, listing__is_active=True).select_related('listing'))
    if not items:
        return err("Savatcha bo'sh")
    with transaction.atomic():
        o = Order.objects.create(user=u, name=name[:120], phone=phone[:30], address=address[:200],
                                 payment=d.get('payment') if d.get('payment') in ('click', 'payme', 'cash') else 'click',
                                 total=sum(i.qty * i.listing.price for i in items))
        OrderItem.objects.bulk_create([OrderItem(order=o, listing=i.listing, title=i.listing.title,
                                                 price=i.listing.price, qty=i.qty) for i in items])
        CartItem.objects.filter(user=u).delete()
    return Response(order_json(o), status=201)


@api_view(['PATCH'])
@permission_classes(AUTH)
def order_detail(request, pk):
    o = Order.objects.filter(pk=pk, user=request.user, status='pending').first()
    if not o:
        return err('Topilmadi', 404)
    o.status = 'done'; o.save()
    return Response(order_json(o))


@api_view(['POST'])
def contact(request):
    name, msg = (request.data.get('name') or '').strip(), (request.data.get('message') or '').strip()
    if not (name and msg):
        return err('Ism va xabar kerak')
    ContactMessage.objects.create(name=name[:120], message=msg[:3000])
    return Response({'sent': True}, status=201)


# ---------- BarterUz World API ----------
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from .models import BarterOffer, Exchange, Review, Conversation, ChatMessage, PublicProfile, Notification, AbuseReport, PaymentAttempt, DeviceRegistration

def offer_json(o):
    return {'id':o.id,'sender':o.sender.username,'receiver':o.receiver.username,'offered_listing':o.offered_listing_id,'requested_listing':o.requested_listing_id,'cash_difference':o.cash_difference,'message':o.message,'status':o.status,'created_at':o.created_at.isoformat()}

@api_view(['GET','POST'])
@permission_classes(AUTH)
def barter_offers(request):
    if request.method == 'GET':
        qs=BarterOffer.objects.filter(Q(sender=request.user)|Q(receiver=request.user)).select_related('sender','receiver','offered_listing','requested_listing')
        return Response([offer_json(o) for o in qs])
    offered=Listing.objects.filter(pk=to_int(request.data.get('offered_listing')),owner=request.user,is_active=True).first()
    requested=Listing.objects.filter(pk=to_int(request.data.get('requested_listing')),is_active=True).first()
    if not offered or not requested: return err('Mahsulotlardan biri topilmadi yoki sizga tegishli emas')
    if offered.owner_id == requested.owner_id: return err("O'zingizning mahsulotingizga taklif yubora olmaysiz")
    o=BarterOffer.objects.create(sender=request.user,receiver=requested.owner,offered_listing=offered,requested_listing=requested,cash_difference=max(0,to_int(request.data.get('cash_difference'))),message=(request.data.get('message') or '')[:500])
    Conversation.objects.create(offer=o).participants.add(request.user, requested.owner)
    return Response(offer_json(o),status=201)

@api_view(['POST'])
@permission_classes(AUTH)
def offer_decision(request,pk):
    o=get_object_or_404(BarterOffer,pk=pk,receiver=request.user,status='pending')
    decision=request.data.get('decision')
    if decision not in ('accept','reject'): return err('decision accept yoki reject bo‘lishi kerak')
    o.status='accepted' if decision=='accept' else 'rejected'; o.save()
    if decision=='accept': Exchange.objects.get_or_create(offer=o)
    return Response(offer_json(o))

@api_view(['GET','POST'])
@permission_classes(AUTH)
def conversations(request):
    qs=Conversation.objects.filter(participants=request.user).distinct().order_by('-updated_at')
    if request.method=='GET': return Response([{'id':c.id,'offer_id':c.offer_id,'updated_at':c.updated_at.isoformat(),'last_message':c.messages.last().body if c.messages.exists() else ''} for c in qs])
    other=get_user_model().objects.filter(pk=to_int(request.data.get('user_id'))).first()
    if not other or other==request.user: return err('Foydalanuvchi topilmadi')
    c=qs.filter(offer__isnull=True, participants=other).first()
    if c: return Response({'id':c.id})
    c=Conversation.objects.create(); c.participants.add(request.user,other)
    return Response({'id':c.id},status=201)

@api_view(['GET','POST'])
@permission_classes(AUTH)
def chat_messages(request,pk):
    c=get_object_or_404(Conversation,pk=pk,participants=request.user)
    if request.method=='GET':
        rows=c.messages.select_related('sender'); return Response([{'id':m.id,'sender_id':m.sender_id,'body':m.body,'is_read':m.is_read,'created_at':m.created_at.isoformat()} for m in rows])
    body=(request.data.get('body') or '').strip()
    if not body: return err('Xabar bo‘sh bo‘lmasin')
    m=ChatMessage.objects.create(conversation=c,sender=request.user,body=body[:3000]); c.save()
    return Response({'id':m.id,'sender_id':m.sender_id,'body':m.body,'created_at':m.created_at.isoformat()},status=201)

@api_view(['POST'])
@permission_classes(AUTH)
def exchange_confirm(request,pk):
    x=get_object_or_404(Exchange,pk=pk)
    o=x.offer
    if request.user.id not in (o.sender_id,o.receiver_id): return err('Ruxsat yo‘q',403)
    if x.status in ('completed','cancelled','disputed'): return err('Almashtirish yopilgan')
    if request.user.id==o.sender_id: x.sender_confirmed=True
    else: x.receiver_confirmed=True
    if x.sender_confirmed and x.receiver_confirmed:
        x.status='completed'; x.completed_at=timezone.now()
    else: x.status='in_progress'
    x.save(); return Response({'id':x.id,'status':x.status,'sender_confirmed':x.sender_confirmed,'receiver_confirmed':x.receiver_confirmed})

@api_view(['POST'])
@permission_classes(AUTH)
def exchange_dispute(request,pk):
    x=get_object_or_404(Exchange,pk=pk)
    if request.user.id not in (x.offer.sender_id,x.offer.receiver_id): return err('Ruxsat yo‘q',403)
    x.status='disputed'; x.tracking_note=(request.data.get('reason') or '')[:500]; x.save()
    return Response({'id':x.id,'status':x.status})

@api_view(['POST'])
@permission_classes(AUTH)
def reviews(request):
    x=get_object_or_404(Exchange,pk=to_int(request.data.get('exchange_id')),status='completed')
    if request.user.id==x.offer.sender_id: target=x.offer.receiver
    elif request.user.id==x.offer.receiver_id: target=x.offer.sender
    else: return err('Bu almashtirish ishtirokchisi emassiz',403)
    rating=to_int(request.data.get('rating'))
    if rating<1 or rating>5: return err('Reyting 1 dan 5 gacha bo‘lsin')
    r,created=Review.objects.get_or_create(exchange=x,author=request.user,defaults={'target':target,'rating':rating,'comment':(request.data.get('comment') or '')[:1000]})
    if not created: return err('Bu almashtirishga baho bergansiz',409)
    return Response({'id':r.id,'rating':r.rating},status=201)

@api_view(['GET'])
def public_profile(request,public_id):
    p=get_object_or_404(PublicProfile,user__is_active=True,public_id=public_id,qr_enabled=True)
    u=p.user
    return Response({'username':u.username,'name':u.first_name or u.username,'joined':u.date_joined.date().isoformat(),'rating':u.received_reviews.aggregate(avg=Avg('rating'))['avg'],'reviews':u.received_reviews.count(),'listings':Listing.objects.filter(owner=u,is_active=True).count()})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_qr_profile(request):
    p,_=PublicProfile.objects.get_or_create(user=request.user)
    return Response({'public_id':str(p.public_id),'url':request.build_absolute_uri(f'/api/public-profile/{p.public_id}')})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ai_match(request):
    # Boshlang‘ich aqlli moslashtirish: kategoriya, qiymat va shahar bo‘yicha ball.
    mine=Listing.objects.filter(owner=request.user,is_active=True)
    if not mine.exists(): return Response([])
    candidates=Listing.objects.filter(is_active=True).exclude(owner=request.user).select_related('category','owner')
    results=[]
    for candidate in candidates[:500]:
        best=0
        for own in mine[:50]:
            score=0
            if own.category_id==candidate.category_id: score+=55
            if own.city.lower()==candidate.city.lower(): score+=10
            high=max(own.price,candidate.price,1); diff=abs(own.price-candidate.price)/high
            score+=int(max(0,35*(1-diff)))
            best=max(best,score)
        if best>=20: results.append((best,listing_json(candidate)))
    results.sort(key=lambda x:x[0],reverse=True)
    return Response([dict(match_score=score,**item) for score,item in results[:30]])

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_stats(request):
    if not request.user.is_staff: return err('Faqat administrator uchun',403)
    return Response({'users':get_user_model().objects.count(),'active_listings':Listing.objects.filter(is_active=True).count(),'offers':BarterOffer.objects.count(),'pending_offers':BarterOffer.objects.filter(status='pending').count(),'completed_exchanges':Exchange.objects.filter(status='completed').count(),'disputes':Exchange.objects.filter(status='disputed').count(),'reviews':Review.objects.count(),'messages':ChatMessage.objects.count()})


# --- Additional platform services ---
@api_view(['GET','POST'])
@permission_classes(AUTH)
def notifications(request):
    if request.method == 'GET':
        return Response([{'id':n.id,'title':n.title,'body':n.body,'kind':n.kind,'link':n.link,'is_read':n.is_read,'created_at':n.created_at.isoformat()} for n in Notification.objects.filter(user=request.user)[:100]])
    d=request.data; n=Notification.objects.create(user=request.user,title=(d.get('title') or 'Bildirishnoma')[:160],body=(d.get('body') or '')[:500],kind=(d.get('kind') or 'general')[:40],link=(d.get('link') or '')[:300])
    return Response({'id':n.id},status=201)

@api_view(['POST'])
@permission_classes(AUTH)
def notification_read(request,pk):
    n=get_object_or_404(Notification,user=request.user,pk=pk); n.is_read=True; n.save(update_fields=['is_read']); return Response({'read':True})

@api_view(['GET','POST'])
@permission_classes(AUTH)
def abuse_reports(request):
    if request.method=='GET':
        qs=AbuseReport.objects.filter(reporter=request.user)
        if request.user.is_staff: qs=AbuseReport.objects.all()
        return Response([{'id':r.id,'listing_id':r.listing_id,'reported_user':r.reported_user.username if r.reported_user else None,'reason':r.reason,'details':r.details,'status':r.status,'created_at':r.created_at.isoformat()} for r in qs])
    listing=Listing.objects.filter(pk=to_int(request.data.get('listing_id'))).first() if request.data.get('listing_id') else None
    target=get_user_model().objects.filter(pk=to_int(request.data.get('user_id'))).first() if request.data.get('user_id') else None
    if not listing and not target: return err('E’lon yoki foydalanuvchi ko‘rsating')
    if target==request.user: return err('O‘zingiz haqida shikoyat yubora olmaysiz')
    r=AbuseReport.objects.create(reporter=request.user,listing=listing,reported_user=target,reason=(request.data.get('reason') or 'Boshqa')[:80],details=(request.data.get('details') or '')[:2000])
    return Response({'id':r.id,'status':r.status},status=201)

@api_view(['GET'])
@permission_classes(AUTH)
def reviews_for_user(request, user_id):
    qs=Review.objects.filter(target_id=user_id).select_related('author')
    return Response([{'id':r.id,'author':r.author.username,'rating':r.rating,'comment':r.comment,'created_at':r.created_at.isoformat()} for r in qs])

@api_view(['GET'])
@permission_classes(AUTH)
def qr_image(request):
    import io, qrcode
    p,_=PublicProfile.objects.get_or_create(user=request.user)
    url=request.build_absolute_uri(f'/api/public-profile/{p.public_id}')
    img=qrcode.make(url); output=io.BytesIO(); img.save(output,format='PNG')
    from django.http import HttpResponse
    return HttpResponse(output.getvalue(),content_type='image/png')

@api_view(['POST'])
@permission_classes(AUTH)
def register_device(request):
    token_value=(request.data.get('token') or '').strip()
    if not token_value or len(token_value)>500: return err('Push token noto‘g‘ri')
    obj,_=DeviceRegistration.objects.update_or_create(token=token_value,defaults={'user':request.user,'platform':(request.data.get('platform') or 'web')[:20]})
    return Response({'registered':True},status=201)

@api_view(['POST'])
@permission_classes(AUTH)
def create_payment(request, order_id):
    order=get_object_or_404(Order,pk=order_id,user=request.user)
    provider=request.data.get('provider')
    if provider not in ('click','payme'): return err('Click yoki Payme tanlang')
    # Payment is only recorded here. Real charge requires merchant credentials and signed provider callbacks.
    payment=PaymentAttempt.objects.create(order=order,provider=provider,amount=order.total)
    return Response({'id':payment.id,'provider':provider,'amount':payment.amount,'status':payment.status,'message':'To‘lov provayderi merchant kalitlari ulangandan keyin faollashadi.'},status=201)

@api_view(['PATCH'])
@permission_classes(AUTH)
def edit_listing(request,pk):
    item=get_object_or_404(Listing,pk=pk,owner=request.user)
    for field,limit in [('title',120),('description',3000),('city',60)]:
        if field in request.data: setattr(item,field,str(request.data.get(field) or '')[:limit])
    if 'price' in request.data:
        price=to_int(request.data.get('price'),-1)
        if price<=0: return err('Narx musbat bo‘lishi kerak')
        item.price=price
    if 'is_active' in request.data: item.is_active=str(request.data.get('is_active')).lower() in ('1','true','yes','on')
    item.save(); return Response(listing_json(item))
