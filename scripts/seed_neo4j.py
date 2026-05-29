from pymongo import MongoClient
from neo4j import GraphDatabase
import random
from collections import defaultdict

# ---------------------------------------------------
# CONNECTIONS
# ---------------------------------------------------

mongo_client = MongoClient(
    "mongodb://mongodb:27017,mongodb2:27017/?replicaSet=rs0"
)

db = mongo_client["ecommerce"]

users_col = db["users"]
products_col = db["products"]
orders_col = db["orders"]
reviews_col = db["reviews"]

neo4j_driver = GraphDatabase.driver(
    "bolt://neo4j:7687",
    auth=("neo4j", "password123")
)

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------

users = list(users_col.find(
    {},
    {
        "_id": 0,
        "mongo_id": 1,
        "name": 1
    }
))

products = list(products_col.find(
    {},
    {
        "_id": 0,
        "mongo_id": 1,
        "name": 1,
        "price": 1
    }
))

print("MongoDB data loaded.")

# ---------------------------------------------------
# CREATE USER NODES
# ---------------------------------------------------

batch_size = 500

with neo4j_driver.session() as session:

    for i in range(0, len(users), batch_size):

        batch = users[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        CREATE (:User {
            mongo_id: row.mongo_id,
            name: row.name
        })
        """, batch=batch)

print(f"{len(users)} User nodes created.")

# ---------------------------------------------------
# CREATE PRODUCT NODES
# ---------------------------------------------------

with neo4j_driver.session() as session:

    for i in range(0, len(products), batch_size):

        batch = products[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        CREATE (:Product {
            mongo_id: row.mongo_id,
            name: row.name,
            price: row.price
        })
        """, batch=batch)

print(f"{len(products)} Product nodes created.")

# ---------------------------------------------------
# GENERATE FOLLOWS RELATIONSHIPS
# POWER-LAW DISTRIBUTION
# ---------------------------------------------------

follows = []

popular_users = random.sample(users, 100)

for _ in range(150000):

    follower = random.choice(users)

    if random.random() < 0.7:
        following = random.choice(popular_users)
    else:
        following = random.choice(users)

    if follower["mongo_id"] != following["mongo_id"]:

        follows.append({
            "from": follower["mongo_id"],
            "to": following["mongo_id"]
        })

with neo4j_driver.session() as session:

    for i in range(0, len(follows), batch_size):

        batch = follows[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        MATCH (u1:User {
            mongo_id: row.from
        })

        MATCH (u2:User {
            mongo_id: row.to
        })

        CREATE (u1)-[:FOLLOWS]->(u2)
        """, batch=batch)

print(f"{len(follows)} FOLLOWS relationships created.")

# ---------------------------------------------------
# PURCHASED RELATIONSHIPS
# ---------------------------------------------------

orders = list(orders_col.find())

purchased = []

for order in orders:

    user_id = order["user_id"]

    for item in order["items"]:

        purchased.append({
            "user_id": user_id,
            "product_id": item["product_id"],
            "amount": item["price"]
        })

purchased = purchased[:200000]

with neo4j_driver.session() as session:

    for i in range(0, len(purchased), batch_size):

        batch = purchased[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        MATCH (u:User {
            mongo_id: row.user_id
        })

        MATCH (p:Product {
            mongo_id: row.product_id
        })

        CREATE (u)-[:PURCHASED {
            amount: row.amount
        }]->(p)
        """, batch=batch)

print(f"{len(purchased)} PURCHASED relationships created.")

# ---------------------------------------------------
# REVIEWED RELATIONSHIPS
# ---------------------------------------------------

reviews = list(reviews_col.find().limit(100000))

reviewed = []

for review in reviews:

    reviewed.append({
        "user_id": review["user_id"],
        "product_id": review["product_id"],
        "rating": review["rating"]
    })

with neo4j_driver.session() as session:

    for i in range(0, len(reviewed), batch_size):

        batch = reviewed[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        MATCH (u:User {
            mongo_id: row.user_id
        })

        MATCH (p:Product {
            mongo_id: row.product_id
        })

        CREATE (u)-[:REVIEWED {
            rating: row.rating
        }]->(p)
        """, batch=batch)

print(f"{len(reviewed)} REVIEWED relationships created.")

# ---------------------------------------------------
# SIMILAR_TO RELATIONSHIPS
# ---------------------------------------------------

co_purchase = defaultdict(int)

for order in orders:

    product_ids = [
        item["product_id"]
        for item in order["items"]
    ]

    for i in range(len(product_ids)):

        for j in range(i+1, len(product_ids)):

            pair = tuple(sorted([
                product_ids[i],
                product_ids[j]
            ]))

            co_purchase[pair] += 1

top_pairs = sorted(
    co_purchase.items(),
    key=lambda x: x[1],
    reverse=True
)[:20000]

similar = []

for pair, score in top_pairs:

    similar.append({
        "p1": pair[0],
        "p2": pair[1],
        "score": score
    })

with neo4j_driver.session() as session:

    for i in range(0, len(similar), batch_size):

        batch = similar[i:i+batch_size]

        session.run("""
        UNWIND $batch AS row

        MATCH (p1:Product {
            mongo_id: row.p1
        })

        MATCH (p2:Product {
            mongo_id: row.p2
        })

        CREATE (p1)-[:SIMILAR_TO {
            score: row.score
        }]->(p2)
        """, batch=batch)

print(f"{len(similar)} SIMILAR_TO relationships created.")

# ---------------------------------------------------
# FINAL STATS
# ---------------------------------------------------

with neo4j_driver.session() as session:

    result = session.run("""
    CALL apoc.meta.stats()
    YIELD labelCount, nodeCount,
          relCount, relTypeCount
    RETURN *
    """)

    stats = result.single()

    print("\nNEO4J STATS")
    print(stats)

print("Neo4j seeding completed.")