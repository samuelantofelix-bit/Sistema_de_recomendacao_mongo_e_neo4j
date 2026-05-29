"""
========================================================
Q5 — APPLICATION-LEVEL JOIN
========================================================

OBJECTIVE:
Demonstrate Polyglot Persistence by combining
Neo4j and MongoDB in a single recommendation flow.

PROCESS:
1. Neo4j executes the recommendation logic using
   graph traversal and collaborative filtering.

2. MongoDB retrieves the complete product documents
   using the IDs returned by Neo4j.

ARCHITECTURAL PRINCIPLE:
Neo4j is responsible for relationship traversal.
MongoDB is responsible for rich document storage.

THIS QUERY DEMONSTRATES:
• Polyglot Persistence
• Application-Level Join
• Hybrid Architecture
• Separation of Responsibilities
• Collaborative Filtering
• Graph + Document Integration

========================================================
"""

from pymongo import MongoClient
from neo4j import GraphDatabase
import time


# ======================================================
# MONGODB CONNECTION
# ======================================================

mongo_client = MongoClient(
    "mongodb://mongodb:27017,mongodb2:27017/?replicaSet=rs0"
)

mongo_db = mongo_client["ecommerce"]

products_col = mongo_db["products"]


# ======================================================
# NEO4J CONNECTION
# ======================================================

neo4j_driver = GraphDatabase.driver(
    "bolt://neo4j:7687",
    auth=("neo4j", "password123")
)


# ======================================================
# TEST USER
# ======================================================

user_id = "06b8999e2fba1a1fbc88172c00ba8bc7"


# ======================================================
# STEP 1 — GRAPH RECOMMENDATION (NEO4J)
# ======================================================

print("\n================================================")
print("STEP 1 — NEO4J GRAPH RECOMMENDATION")
print("================================================")


start_neo4j = time.time()

with neo4j_driver.session() as session:

    result = session.run("""

    MATCH (u:User {mongo_id: $user_id})

          -[:FOLLOWS]->

          (friend:User)

          -[:PURCHASED]->

          (p:Product)

    WHERE NOT EXISTS {

        (u)-[:PURCHASED]->(p)
    }

    RETURN

        p.mongo_id AS mongo_id,
        p.name AS name,
        COUNT(*) AS recommendation_score

    ORDER BY recommendation_score DESC

    LIMIT 5

    """, user_id=user_id)

    recommendations = list(result)

end_neo4j = time.time()


# ======================================================
# EXTRACT PRODUCT IDS
# ======================================================

recommended_ids = [

    record["mongo_id"]

    for record in recommendations
]


print("\nRecommended Product IDs:")

for product_id in recommended_ids:

    print(product_id)


# ======================================================
# STEP 2 — DOCUMENT FETCH (MONGODB)
# ======================================================

print("\n================================================")
print("STEP 2 — MONGODB DOCUMENT FETCH")
print("================================================")


start_mongo = time.time()

products = list(

    products_col.find({

        "mongo_id": {

            "$in": recommended_ids
        }
    })
)

end_mongo = time.time()


# ======================================================
# DISPLAY COMPLETE PRODUCTS
# ======================================================

print("\n================================================")
print("FULL PRODUCT DOCUMENTS")
print("================================================")


for product in products:

    print("\n----------------------------------------")

    print(f"Product Name : {product.get('name')}")

    print(f"Category     : {product.get('category')}")

    print(f"Price        : {product.get('price')}")

    print(f"Mongo ID     : {product.get('mongo_id')}")

    if "recent_reviews" in product:

        print(
            f"Recent Reviews: "
            f"{len(product['recent_reviews'])}"
        )


# ======================================================
# PERFORMANCE ANALYSIS
# ======================================================

neo4j_time = end_neo4j - start_neo4j

mongo_time = end_mongo - start_mongo

total_time = neo4j_time + mongo_time


print("\n================================================")
print("PERFORMANCE ANALYSIS")
print("================================================")

print(

    f"\nNeo4j Recommendation Time : "
    f"{neo4j_time:.4f} seconds"
)

print(

    f"MongoDB Fetch Time        : "
    f"{mongo_time:.4f} seconds"
)

print(

    f"Total Combined Time       : "
    f"{total_time:.4f} seconds"
)


# ======================================================
# FINAL ARCHITECTURAL SUMMARY
# ======================================================

print("\n================================================")
print("ARCHITECTURAL SUMMARY")
print("================================================")

print("""

Neo4j Responsibilities:
- Relationship traversal
- Collaborative filtering
- Recommendation generation
- Graph analytics

MongoDB Responsibilities:
- Rich document storage
- Product details
- Reviews and attributes
- Flexible schema management

This demonstrates a real Polyglot Persistence
architecture using specialized databases
for different access patterns.

""")