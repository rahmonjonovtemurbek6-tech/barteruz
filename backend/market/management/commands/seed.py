import shutil
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from django.utils import timezone

from market.models import Category, Listing


class Command(BaseCommand):
    help = "Demo ma'lumotlar: kategoriyalar, foydalanuvchilar, e'lonlar"

    def handle(self, *a, **kw):
        User = get_user_model()
        cats = {}
        for i, (slug, name, icon) in enumerate([
            ('electronics', 'Elektronika', '📱'), ('clothes', 'Kiyim-kechak', '👕'), ('home', "Uy-ro'zg'or", '🛋️'),
            ('transport', 'Transport', '🚗'), ('sport', 'Sport', '⚽'), ('books', 'Kitoblar', '📖'), ('other', 'Boshqalar', '🎁')]):
            cats[slug] = Category.objects.update_or_create(slug=slug, defaults=dict(name=name, icon=icon, order=i))[0]
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', password='admin12345')
        demo, _ = User.objects.get_or_create(username='demo', defaults={'first_name': 'Ozodbek Odiljonov'})
        demo.set_password('demo123'); demo.save()
        src = Path(__file__).resolve().parents[2] / 'seed_images'
        media = Path(settings.MEDIA_ROOT) / 'listings'
        media.mkdir(parents=True, exist_ok=True)
        for t, p, city, c, ty, img, h in [
                ('AirPods 2', 1200000, 'Toshkent', 'electronics', 'sale', 'airpods', 2),
                ('PlayStation 5', 2500000, 'Toshkent', 'electronics', 'barter', 'ps5', 3),
                ('iPhone 14', 5500000, 'Samarqand', 'electronics', 'sale', 'iphone', 4),
                ('Rukzak', 800000, 'Toshkent', 'other', 'barter', 'bag', 5),
                ('MacBook Air M2', 8500000, 'Toshkent', 'electronics', 'sale', 'macbook', 6),
                ('Sony WH-1000XM5', 4200000, 'Samarqand', 'electronics', 'sale', 'sony', 7),
                ('DualSense', 1800000, 'Toshkent', 'electronics', 'sale', 'dualsense', 8),
                ('Nike Air Force 1', 1800000, 'Toshkent', 'clothes', 'sale', 'nike', 9)]:
            shutil.copy(src / f'{img}.png', media / f'{img}.png')
            l, new = Listing.objects.update_or_create(owner=demo, title=t, defaults=dict(
                category=cats[c], price=p, city=city, type=ty, image=f'listings/{img}.png'))
            if new:
                Listing.objects.filter(pk=l.pk).update(created_at=timezone.now() - timedelta(hours=h))
        self.stdout.write(self.style.SUCCESS('Tayyor. admin / admin12345  ·  demo / demo123 (parolni almashtiring)'))
