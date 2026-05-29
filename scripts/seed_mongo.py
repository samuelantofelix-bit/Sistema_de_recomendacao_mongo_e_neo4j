from pymongo import MongoClient
from faker import Faker
from datetime import datetime, timedelta
import pandas as pd
import random
import json
import numpy as np

fake = Faker()


# MONGODB CONNECTION


client = MongoClient(
    "mongodb://mongodb:27017,mongodb2:27017/?replicaSet=rs0"
)

db = client["ecommerce"]

users_col = db["users"]
products_col = db["products"]
orders_col = db["orders"]
reviews_col = db["reviews"]


# DROP OLD DATA


users_col.drop()
products_col.drop()
orders_col.drop()
reviews_col.drop()


# CREATE INDEXES


users_col.create_index("email", unique=True)

products_col.create_index([
    ("category", 1),
    ("price", -1)
])

orders_col.create_index("user_id")

reviews_col.create_index("product_id")

print("Indexes created.")

# LOAD CSV FILES


customers_df = pd.read_csv(
    "/scripts/datasets/olist_customers_dataset.csv"
)

orders_df = pd.read_csv(
    "/scripts/datasets/olist_orders_dataset.csv"
)

reviews_df = pd.read_csv(
    "/scripts/datasets/olist_order_reviews_dataset.csv"
)

products_df = pd.read_csv(
    "/scripts/datasets/olist_products_dataset.csv"
)

order_items_df = pd.read_csv(
    "/scripts/datasets/olist_order_items_dataset.csv"
)

print("CSV files loaded.")


# CATEGORY MAPPING


categories = [
    "Electronics",
    "Clothing",
    "Books",
    "Gaming",
    "Home",
    "Sports"
]


# GENERATE USERS


users = []

for i, row in customers_df.head(10000).iterrows():

    user = {
        "mongo_id": row["customer_id"],
        "name": fake.name(),
        "email": fake.unique.email(),
        "city": row["customer_city"],
        "state": row["customer_state"],

        "preferences": random.sample(
            categories,
            k=3
        ),

        "wishlist": [],

        "created_at": fake.date_time_between(
            start_date="-2y",
            end_date="now"
        )
    }

    users.append(user)

# INSERT IN BATCHES

batch_size = 1000

for i in range(0, len(users), batch_size):

    users_col.insert_many(users[i:i + batch_size])

print(f"{len(users)} users inserted.")


# GENERATE PRODUCTS


products = []

for i in range(5000):

    category = random.choice(categories)

    attributes = {}

    if category == "Electronics":

        attributes = {
            "warranty": f"{random.randint(1,3)} years",
            "voltage": random.choice(["110V", "220V"])
        }

    elif category == "Clothing":

        attributes = {
            "size": random.choice(["S","M","L","XL"]),
            "color": random.choice([
                "Black",
                "White",
                "Blue",
                "Red"
            ])
        }

    elif category == "Books":

        attributes = {
            "pages": random.randint(100, 1000),
            "language": random.choice([
                "English",
                "Portuguese"
            ])
        }

    product = {
        "mongo_id": f"product_{i}",

        "name": fake.word().capitalize(),

        "category": category,

        "price": round(
            np.random.normal(200, 80),
            2
        ),

        "stock": random.randint(1, 500),

        "attributes": attributes,

        "images": [
            fake.image_url(),
            fake.image_url()
        ],

        "recent_reviews": []
    }

    products.append(product)

for i in range(0, len(products), batch_size):

    products_col.insert_many(products[i:i + batch_size])

print(f"{len(products)} products inserted.")


# GENERATE REVIEWS


reviews = []

ratings = [1,2,3,4,5]

weights = [0.05,0.10,0.20,0.40,0.25]

for i in range(50000):

    user = random.choice(users)

    product = random.choice(products)

    rating = random.choices(
        ratings,
        weights=weights
    )[0]

    review = {
        "user_id": user["mongo_id"],

        "product_id": product["mongo_id"],

        "rating": rating,

        "comment": fake.sentence(),

        "created_at": fake.date_time_between(
            start_date="-2y",
            end_date="now"
        )
    }

    reviews.append(review)

for i in range(0, len(reviews), batch_size):

    reviews_col.insert_many(
        reviews[i:i + batch_size]
    )

print(f"{len(reviews)} reviews inserted.")


# EMBED RECENT REVIEWS


for product in products:

    recent = reviews_col.find({
        "product_id": product["mongo_id"]
    }).sort(
        "created_at",
        -1
    ).limit(3)

    recent_reviews = []

    for r in recent:

        recent_reviews.append({
            "rating": r["rating"],
            "comment": r["comment"],
            "created_at": r["created_at"]
        })

    products_col.update_one(
        {
            "mongo_id": product["mongo_id"]
        },
        {
            "$set": {
                "recent_reviews": recent_reviews
            }
        }
    )

print("Recent reviews embedded.")


# GENERATE ORDERS


orders = []

for i in range(80000):

    user = random.choice(users)

    items = []

    total = 0

    for _ in range(random.randint(1,5)):

        product = random.choice(products)

        quantity = random.randint(1,3)

        subtotal = product["price"] * quantity

        total += subtotal

        items.append({
            "product_id": product["mongo_id"],
            "quantity": quantity,
            "price": product["price"]
        })

    order = {
        "mongo_id": f"order_{i}",

        "user_id": user["mongo_id"],

        "status": random.choice([
            "PAID",
            "SHIPPED",
            "DELIVERED",
            "CANCELLED"
        ]),

        "items": items,

        "total": round(total,2),

        "created_at": fake.date_time_between(
            start_date="-2y",
            end_date="now"
        )
    }

    orders.append(order)

for i in range(0, len(orders), batch_size):

    orders_col.insert_many(
        orders[i:i + batch_size]
    )

print(f"{len(orders)} orders inserted.")


# EXPORT IDS


mongo_ids = {
    "users": [u["mongo_id"] for u in users],
    "products": [p["mongo_id"] for p in products]
}

with open("/scripts/mongo_ids.json", "w") as f:

    json.dump(mongo_ids, f)

print("Mongo IDs exported.")


# DB STATS


stats = db.command("dbStats")

print("\nDATABASE STATS")
print(stats)