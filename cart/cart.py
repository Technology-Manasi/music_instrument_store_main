

from decimal import Decimal
from django.conf import settings
from products.models import Instrument
from .models import Cart as DBCart, CartItem

class Cart:
    def __init__(self, request):
        self.request = request
        self.session = request.session
        self.cart_session_key = settings.CART_SESSION_ID

        self.db_cart = None
        if self.request.user.is_authenticated:
            self.db_cart, created = DBCart.objects.get_or_create(user=self.request.user)
            if created:
                self.merge_session_cart_to_db()

    def merge_session_cart_to_db(self):
        session_cart_content = self.session.get(self.cart_session_key, {})
        if session_cart_content:
            for product_id, item_data in session_cart_content.items():
                try:
                    product = Instrument.objects.get(id=int(product_id))
                    self.add(product=product,
                             quantity=item_data['quantity'],
                             override_quantity=False)
                except Instrument.DoesNotExist:
                    pass
            self.clear_session_cart()
            self.session.modified = True

    def clear_session_cart(self):
        if self.cart_session_key in self.session:
            del self.session[self.cart_session_key]
        self.session.modified = True

    def save_session(self):
        self.session.modified = True

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        price = Decimal(str(product.price))

        if self.request.user.is_authenticated:
            cart_item, created = CartItem.objects.get_or_create(
                cart=self.db_cart,
                product=product,
                defaults={'quantity': quantity, 'price': price}
            )
            if not created:
                if override_quantity:
                    cart_item.quantity = quantity
                else:
                    cart_item.quantity += quantity
                cart_item.price = price
            cart_item.save()
        else:
            cart_data = self.session.get(self.cart_session_key, {})

            if product_id not in cart_data:
                cart_data[product_id] = {'quantity': 0, 'price': str(price)}

            if override_quantity:
                cart_data[product_id]['quantity'] = quantity
            else:
                cart_data[product_id]['quantity'] += quantity
            
            cart_data[product_id]['price'] = str(price)
            self.session[self.cart_session_key] = cart_data
            self.save_session()

    def remove(self, product):
        product_id = str(product.id)
        if self.request.user.is_authenticated:
            if self.db_cart:
                CartItem.objects.filter(cart=self.db_cart, product=product).delete()
        else:
            if product_id in self.session.get(self.cart_session_key, {}):
                del self.session[self.cart_session_key][product_id]
                self.save_session()

    def __iter__(self):
        """
        Iterate over the items in the cart and get the products from the database.
        """
        cart_items_data = []

        if self.request.user.is_authenticated:
            if self.db_cart:
                for item in self.db_cart.items.all():
                    cart_items_data.append({
                        'product': item.product,
                        'quantity': item.quantity,
                        'price': item.price,
                        'total_price': item.get_total_price() if hasattr(item, 'get_total_price') else item.quantity * item.price,
                        'update_quantity_form': None
                    })
        else:
            session_cart_content = self.session.get(self.cart_session_key, {})
            if session_cart_content:
                product_ids = session_cart_content.keys()
                products = Instrument.objects.filter(id__in=product_ids)
                product_map = {str(p.id): p for p in products}

                for product_id, item_data in session_cart_content.items():
                    product = product_map.get(product_id)
                    if product:
                        cart_items_data.append({
                            'product': product,
                            'quantity': item_data['quantity'],
                            'price': Decimal(item_data['price']),
                            'total_price': Decimal(item_data['price']) * item_data['quantity'],
                            'update_quantity_form': None
                        })
        
        for item in cart_items_data:
            yield item

    def get_total_price(self):
        """
        Calculate the total price of all items in the cart.
        """
        total = Decimal('0.00')
        if self.request.user.is_authenticated:
            if self.db_cart:
                for item in self.db_cart.items.all():
                    total += item.get_total_price() if hasattr(item, 'get_total_price') else item.quantity * item.price
        else:
            session_cart_content = self.session.get(self.cart_session_key, {})
            for item_data in session_cart_content.values():
                total += Decimal(item_data['price']) * item_data['quantity']
        return total

    def __len__(self):
        """
        Count the number of distinct items in the cart.
        """
        if self.request.user.is_authenticated:
            return self.db_cart.items.count() if self.db_cart else 0
        else:
            return len(self.session.get(self.cart_session_key, {}))
            
    def get_total_quantity(self):
        """
        Count the total quantity of all products in the cart.
        """
        if self.request.user.is_authenticated:
            return sum(item.quantity for item in self.db_cart.items.all()) if self.db_cart else 0
        else:
            return sum(item['quantity'] for item in self.session.get(self.cart_session_key, {}).values())

    def clear(self):
        if self.request.user.is_authenticated:
            if self.db_cart:
                self.db_cart.items.all().delete()
        self.clear_session_cart()
        
    def get_item_quantity(self, product_id):
        """
        Returns the quantity of a specific product in the cart.
        """
        product_id_str = str(product_id)
        if self.request.user.is_authenticated:
            try:
                item = self.db_cart.items.get(product__id=product_id_str)
                return item.quantity
            except CartItem.DoesNotExist:
                return 0
        else:
            session_cart_content = self.session.get(self.cart_session_key, {})
            return session_cart_content.get(product_id_str, {}).get('quantity', 0)