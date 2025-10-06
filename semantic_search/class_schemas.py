"""Define Json Schemas for metadata (product) and reviews """
import os

EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "text2vec-openai")

# Define Product class
product_class = {
    "class": "Product",
    "description": "Amazon Fashion products with metadata",
    "vectorizer": EMBEDDING_MODEL,
    "properties": [
        {"name": "parent_asin", "dataType": ["text"], "description": "Unique product identifier"},
        {"name": "main_category", "dataType": ["text"], "description": "High-level product category"},
        {"name": "title", "dataType": ["text"], "description": "Product title"},
        {"name": "subtitle", "dataType": ["text"], "description": "Optional subtitle"},
        {"name": "description", "dataType": ["text"], "description": "Detailed description"},
        {"name": "features", "dataType": ["text[]"], "description": "List of product features"},
        {"name": "brand", "dataType": ["text"], "description": "Brand or manufacturer"},
        {"name": "store", "dataType": ["text"], "description": "Store or seller name"},
        {"name": "categories", "dataType": ["text[]"], "description": "Hierarchical categories"},
        {"name": "price", "dataType": ["number"], "description": "Price as numeric value"},
        {"name": "average_rating", "dataType": ["number"], "description": "Average customer rating"},
        {"name": "rating_number", "dataType": ["int"], "description": "Number of ratings"},
        {"name": "details", "dataType": ["text"], "description": "Raw product details JSON as text"},
        {"name": "author", "dataType": ["text"], "description": "Product author if available"},
        {"name": "bought_together", "dataType": ["text[]"], "description": "Frequently bought together items"}
    ]
}

# Define Review class
review_class = {
    "class": "Review",
    "description": "Amazon Fashion customer reviews",
    "vectorizer": EMBEDDING_MODEL,
    "properties": [
        {"name": "review_id", "dataType": ["text"], "description": "Unique review identifier"},
        {"name": "parent_asin", "dataType": ["text"], "description": "Product identifier this review is for"},
        {"name": "user_id", "dataType": ["text"], "description": "Reviewer user ID"},
        {"name": "rating", "dataType": ["number"], "description": "Numeric star rating"},
        {"name": "review_title", "dataType": ["text"], "description": "Short review title"},
        {"name": "review_text", "dataType": ["text"], "description": "Full review text"},
        {"name": "verified_purchase", "dataType": ["boolean"], "description": "Whether purchase was verified"},
        {"name": "helpful_vote", "dataType": ["int"], "description": "Number of helpful votes"},
        {"name": "timestamp", "dataType": ["date"], "description": "Review timestamp"},
        {"name": "aboutProduct", "dataType": ["Product"], "description": "Reference to the reviewed product, (link to metadata)"}
    ]
}
