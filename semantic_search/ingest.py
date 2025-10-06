"""Script to ingest a small fraction of the Amazon_fashion products data into a Weaviate vector database"""

import os
import csv
import uuid
import json
import weaviate
import datasets
import logging
import uuid
datasets.logging.set_verbosity_error()
from datasets import load_dataset
from itertools import islice
from datetime import datetime, timezone
from class_schemas import product_class, review_class
from utils import add_property_to_schema, load_reviews_and_metadata, ingest_products_batch, ingest_reviews_batch, get_weaviate_client


# LOGGING CONFIGURATION
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


def add_hasreviews_to_product(client):
    """Adds hasReviews property to Product class if not already present."""
    property_config = {
        "name": "hasReviews",
        "dataType": ["Review"],
        "description": "Reviews written about this product",
    }
    return add_property_to_schema(client, "Product", property_config)


def main():
    start_time = datetime.now()
    logger.info("🚀 Starting ingestion process at %s", start_time.strftime("%Y-%m-%d %H:%M:%S"))

    # 1. Initialize client (via factory)
    client = get_weaviate_client()

    # 2. Ensure schema classes exist
    logger.info("🧱 Ensuring schema exists...")
    existing_classes = {cls["class"] for cls in client.schema.get().get("classes", [])}

    if "Product" not in existing_classes:
        client.schema.create_class(product_class)
        logger.info("✅ Created Product class.")
    else:
        logger.info("ℹ️ Product class already exists.")

    if "Review" not in existing_classes:
        client.schema.create_class(review_class)
        logger.info("✅ Created Review class.")
    else:
        logger.info("ℹ️ Review class already exists.")

    # 3. Add hasReviews property
    added = add_hasreviews_to_product(client)
    if added:
        logger.info("✅ Added 'hasReviews' property to Product class.")
    else:
        logger.info("ℹ️ 'hasReviews' already exists in Product schema.")

    # 4. Load dataset subsets
    logger.info("📦 Loading review and metadata subsets...")
    reviews_list, meta_dict_xs = load_reviews_and_metadata()
    logger.info("Loaded %d products and %d reviews.", len(meta_dict_xs), len(reviews_list))

    # 5. Ingest Products
    logger.info("🚚 Ingesting product metadata...")
    product_uuid_map = ingest_products_batch(client, meta_dict_xs, batch_size=100)

    # 6. Ingest Reviews and Link
    logger.info("🔗 Ingesting reviews and linking to products...")
    review_uuid_map = ingest_reviews_batch(client, reviews_list, product_uuid_map, batch_size=50)

    # 7. Summary
    end_time = datetime.now()
    elapsed = (end_time - start_time).total_seconds()
    logger.info("✅ Ingestion complete!")
    logger.info("Products ingested: %d", len(product_uuid_map))
    logger.info("Reviews ingested: %d", len(review_uuid_map))
    logger.info("⏱️ Total duration: %.2f seconds", elapsed)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.exception("Ingestion failed: %s", e)
