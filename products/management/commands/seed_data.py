from django.core.management.base import BaseCommand
from products.models import Category, Product


class Command(BaseCommand):
    help = "Seed sample categories and products"

    def handle(self, *args, **options):
        categories = ["Tortas", "Canapés", "Cupcakes", "Postres"]
        for name in categories:
            Category.objects.get_or_create(name=name)

        sample_products = [
            {"name": "Torta de Chocolate", "category": "Tortas", "price": 25000, "description": "Deliciosa torta de chocolate con relleno de crema."},
            {"name": "Torta de Vainilla", "category": "Tortas", "price": 22000, "description": "Esponjosa torta de vainilla con frosting de mantequilla."},
            {"name": "Torta Tres Leches", "category": "Tortas", "price": 28000, "description": "Torta bañada en tres leches con crema chantilly."},
            {"name": "Canapé de Salmón", "category": "Canapés", "price": 15000, "description": "Canapé de salmón ahumado con queso crema."},
            {"name": "Canapé de Jamón Serrano", "category": "Canapés", "price": 12000, "description": "Canapé de jamón serrano con tomate cherry."},
            {"name": "Cupcake de Vainilla", "category": "Cupcakes", "price": 3500, "description": "Cupcake de vainilla con frosting de colores."},
            {"name": "Cupcake de Chocolate", "category": "Cupcakes", "price": 3500, "description": "Cupcake de chocolate con ganache."},
            {"name": "Cupcake Red Velvet", "category": "Cupcakes", "price": 4000, "description": "Cupcake red velvet con frosting de queso."},
            {"name": "Flan de Caramelo", "category": "Postres", "price": 5000, "description": "Flan casero con caramelo líquido."},
            {"name": "Cheesecake de Frutilla", "category": "Postres", "price": 7000, "description": "Cheesecake cremoso con salsa de frutilla."},
        ]

        for data in sample_products:
            cat = Category.objects.get(name=data["category"])
            Product.objects.get_or_create(
                name=data["name"],
                defaults={
                    "category": cat,
                    "price": data["price"],
                    "description": data["description"],
                    "available": True,
                }
            )

        self.stdout.write(self.style.SUCCESS(f"Created {len(categories)} categories and {len(sample_products)} products"))
