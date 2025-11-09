from django.core.management.base import BaseCommand
from shop.models import Category, Product
from decimal import Decimal

class Command(BaseCommand):
    help = 'Load sample product data into the database'

    def handle(self, *args, **kwargs):
        self.stdout.write('Loading sample data...')
        
        # Create Categories
        categories_data = [
            {'name': 'Men Shoes', 'category_type': 'men', 'icon': '👞'},
            {'name': 'Women Shoes', 'category_type': 'women', 'icon': '👠'},
            {'name': 'Kids Shoes', 'category_type': 'kids', 'icon': '🧒'},
            {'name': 'Elderly Shoes', 'category_type': 'elderly', 'icon': '👴'},
            {'name': 'Sports', 'category_type': 'sports', 'icon': '🏃‍♂️'},
            {'name': 'Formal', 'category_type': 'formal', 'icon': '👔'},
            {'name': 'Casual', 'category_type': 'casual', 'icon': '👕'},
        ]
        
        for cat_data in categories_data:
            Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'category_type': cat_data['category_type'],
                    'icon': cat_data['icon']
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(categories_data)} categories'))
        
        # Sample Products
        products_data = [
            {
                'name': 'Classic White Sneakers',
                'description': 'Comfortable and stylish white sneakers perfect for everyday wear. Made with premium leather and memory foam insoles.',
                'category_type': 'men',
                'gender': 'M',
                'price': Decimal('6999'),
                'discount_price': Decimal('4999'),
                'stock_quantity': 25,
                'image_url': 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa',
                'rating': Decimal('4.5'),
                'review_count': 89,
                'is_featured': True,
                'is_bestseller': True,
            },
            {
                'name': 'Running Pro Shoes',
                'description': 'High-performance running shoes with advanced cushioning technology for maximum comfort during workouts.',
                'category_type': 'sports',
                'gender': 'M',
                'price': Decimal('9999'),
                'discount_price': Decimal('7999'),
                'stock_quantity': 15,
                'image_url': 'https://images.unsplash.com/photo-1600185365483-26d7a4cc7519',
                'rating': Decimal('5.0'),
                'review_count': 124,
                'is_bestseller': True,
            },
            {
                'name': 'Formal Leather Shoes',
                'description': 'Elegant leather shoes perfect for business and formal occasions. Handcrafted with premium materials.',
                'category_type': 'formal',
                'gender': 'M',
                'price': Decimal('12999'),
                'stock_quantity': 10,
                'image_url': 'https://images.unsplash.com/photo-1549298916-b41d501d3772',
                'rating': Decimal('4.0'),
                'review_count': 67,
            },
            {
                'name': 'Casual Loafers',
                'description': 'Comfortable and stylish loafers perfect for casual outings and semi-formal occasions.',
                'category_type': 'casual',
                'gender': 'M',
                'price': Decimal('7999'),
                'discount_price': Decimal('5999'),
                'stock_quantity': 30,
                'image_url': 'https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77',
                'rating': Decimal('4.3'),
                'review_count': 92,
            },
            {
                'name': 'Sports Sneakers',
                'description': 'Lightweight sports sneakers with excellent grip and cushioning for athletic activities.',
                'category_type': 'sports',
                'gender': 'M',
                'price': Decimal('8999'),
                'discount_price': Decimal('7499'),
                'stock_quantity': 40,
                'image_url': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff',
                'rating': Decimal('4.7'),
                'review_count': 156,
            },
            {
                'name': 'Elegant High Heels',
                'description': 'Stylish high heels for special occasions. Comfortable fit with elegant design.',
                'category_type': 'women',
                'gender': 'F',
                'price': Decimal('8999'),
                'discount_price': Decimal('6999'),
                'stock_quantity': 30,
                'image_url': 'https://images.unsplash.com/photo-1543163521-1bf539c55dd2',
                'rating': Decimal('4.7'),
                'review_count': 156,
                'is_featured': True,
            },
            {
                'name': 'Comfortable Flats',
                'description': 'Perfect for everyday wear. Lightweight and comfortable with stylish design.',
                'category_type': 'women',
                'gender': 'F',
                'price': Decimal('4999'),
                'discount_price': Decimal('3999'),
                'stock_quantity': 45,
                'image_url': 'https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77',
                'rating': Decimal('4.3'),
                'review_count': 89,
            },
            {
                'name': 'Kids Sports Shoes',
                'description': 'Durable and comfortable sports shoes for active kids. Perfect for school and play.',
                'category_type': 'kids',
                'gender': 'K',
                'price': Decimal('3999'),
                'discount_price': Decimal('2999'),
                'stock_quantity': 60,
                'image_url': 'https://images.unsplash.com/photo-1460353581641-37baddab0fa2',
                'rating': Decimal('4.8'),
                'review_count': 203,
                'is_bestseller': True,
            },
            {
                'name': 'Comfort Walking Shoes',
                'description': 'Specially designed for elderly with extra cushioning and support. Easy to wear and remove.',
                'category_type': 'elderly',
                'gender': 'E',
                'price': Decimal('5999'),
                'discount_price': Decimal('4499'),
                'stock_quantity': 35,
                'image_url': 'https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa',
                'rating': Decimal('4.9'),
                'review_count': 178,
            },
        ]
        
        for prod_data in products_data:
            category = Category.objects.get(category_type=prod_data.pop('category_type'))
            Product.objects.get_or_create(
                name=prod_data['name'],
                defaults={
                    **prod_data,
                    'category': category
                }
            )
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(products_data)} products'))
        self.stdout.write(self.style.SUCCESS('Sample data loaded successfully!'))