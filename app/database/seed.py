
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.database.base import Base
from app.database.connection import engine
import app.models

from app.models import Customer, Product, Order, OrderItem, Payment


random.seed(42)


def seed_database():
    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        if session.query(Customer).first():
            print("Sample data already exists. Skipping seeding.")
            return

        first_names = [
            "Aarav", "Vivaan", "Aditya", "Arjun", "Reyansh",
            "Ishaan", "Rohan", "Kabir", "Ananya", "Diya",
            "Aadhya", "Myra", "Ira", "Saanvi", "Kiara"
        ]

        last_names = [
            "Sharma", "Verma", "Gupta", "Mehta", "Patel",
            "Singh", "Kumar", "Joshi", "Reddy", "Malhotra"
        ]

        cities = [
            "Delhi", "Mumbai", "Bengaluru", "Jaipur",
            "Pune", "Hyderabad", "Chandigarh", "Kolkata"
        ]

        # Create customers
        customers = []

        for i in range(100):
            customer = Customer(
                name=f"{random.choice(first_names)} {random.choice(last_names)}",
                email=f"customer{i + 1}@example.com",
                created_at=datetime.now(timezone.utc) - timedelta(
                    days=random.randint(30, 700)
                )
            )
            customers.append(customer)

        session.add_all(customers)

        # Create products
        product_catalog = [
            ("Laptop", "Electronics", 55000),
            ("Smartphone", "Electronics", 25000),
            ("Headphones", "Electronics", 2500),
            ("Keyboard", "Electronics", 1500),
            ("Mouse", "Electronics", 800),
            ("Monitor", "Electronics", 12000),
            ("Desk Chair", "Furniture", 8500),
            ("Office Desk", "Furniture", 12000),
            ("Bookshelf", "Furniture", 6500),
            ("Notebook", "Stationery", 100),
            ("Pen Set", "Stationery", 250),
            ("Backpack", "Accessories", 1800),
            ("Water Bottle", "Accessories", 500),
            ("Running Shoes", "Fashion", 3500),
            ("T-Shirt", "Fashion", 800),
            ("Jeans", "Fashion", 1800),
            ("Coffee Maker", "Home Appliances", 4500),
            ("Mixer Grinder", "Home Appliances", 3200),
            ("Air Fryer", "Home Appliances", 6000),
            ("Table Lamp", "Home Decor", 1200),
            ("Wall Clock", "Home Decor", 900),
            ("Cookware Set", "Kitchen", 2800),
            ("Dinner Set", "Kitchen", 2200),
            ("Yoga Mat", "Fitness", 900),
            ("Dumbbells", "Fitness", 1800),
            ("Cricket Bat", "Sports", 2500),
            ("Football", "Sports", 900),
            ("Novel", "Books", 400),
            ("Programming Book", "Books", 750),
            ("Bluetooth Speaker", "Electronics", 3200)
        ]

        products = []

        for name, category, price in product_catalog:
            products.append(
                Product(
                    name=name,
                    category=category,
                    price=Decimal(str(price))
                )
            )

        session.add_all(products)

        session.flush()

        # Create orders, order items and payments
        order_statuses = ["completed", "completed", "completed", "pending", "cancelled"]
        payment_statuses = ["paid", "paid", "paid", "pending", "failed"]

        now = datetime.now(timezone.utc)

        for _ in range(300):
            customer = random.choice(customers)

            order_date = now - timedelta(
                days=random.randint(0, 365)
            )

            order = Order(
                customer=customer,
                order_date=order_date,
                status=random.choice(order_statuses),
                total_amount=Decimal("0.00")
            )

            session.add(order)
            session.flush()

            selected_products = random.sample(products, random.randint(1, 4))

            total = Decimal("0.00")

            for product in selected_products:
                quantity = random.randint(1, 3)
                unit_price = product.price

                item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    unit_price=unit_price
                )

                session.add(item)
                total += unit_price * quantity

            order.total_amount = total

            payment = Payment(
                order_id=order.id,
                amount=total,
                payment_date=order_date,
                status=random.choice(payment_statuses)
            )

            session.add(payment)

        session.commit()

        print("Sample data created successfully!")
        print(f"Customers: {len(customers)}")
        print(f"Products: {len(products)}")
        print("Orders: 300")
        print("Order items: generated randomly")
        print("Payments: 300")


if __name__ == "__main__":
    seed_database()
