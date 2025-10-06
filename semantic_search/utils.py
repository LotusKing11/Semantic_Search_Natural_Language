"""Utility functions for dataset fetching, loading, and file operations"""

import json
import uuid
import os
from class_normalizers import DataNormalizer
from datasets import load_dataset
from itertools import islice
import weaviate
import logging

logger = logging.getLogger(__name__)

def get_weaviate_client():
    """
    Factory function to create and return a Weaviate client instance.

    Returns:
        weaviate.Client: Authenticated Weaviate client.

    Raises:
        EnvironmentError: If required environment variables are missing.
    """
    WEAVIATE_API_KEY = os.environ.get("WEAVIATE_API_KEY")
    WEAVIATE_CLUSTER_URL = os.environ.get("WEAVIATE_CLUSTER_URL")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

    if not (WEAVIATE_API_KEY and WEAVIATE_CLUSTER_URL and OPENAI_API_KEY):
        logger.error("Missing required environment variables for Weaviate connection.")
        raise EnvironmentError("Missing required environment variables for Weaviate connection.")

    logger.info(f"Connecting to Weaviate cluster at {WEAVIATE_CLUSTER_URL}")

    client = weaviate.Client(
        url=WEAVIATE_CLUSTER_URL,
        auth_client_secret=weaviate.AuthApiKey(api_key=WEAVIATE_API_KEY),
        additional_headers={"X-OpenAI-Api-Key": OPENAI_API_KEY},
    )

    return client


def fetch_amazon_reviews_and_metadata(num_reviews=10):
    """
    Fetch Amazon Fashion reviews and corresponding metadata from HuggingFace dataset.
    
    Args:
        num_reviews: Number of reviews to fetch (default: 10)
        
    Returns:
        tuple: (reviews_list, metadata_dict)
    """
    # Load reviews stream
    reviews_stream = load_dataset(
        "McAuley-Lab/Amazon-Reviews-2023", 
        "raw_review_Amazon_Fashion", 
        split="full", 
        streaming=True
    )
    
    # Load metadata stream (excluding images/videos)
    metadata_stream = load_dataset(
        "McAuley-Lab/Amazon-Reviews-2023", 
        "raw_meta_Amazon_Fashion", 
        split="full", 
        streaming=True
    ).remove_columns(["images", "videos"])
    
    # Get subset of reviews
    reviews_subset = list(islice(reviews_stream, num_reviews))
    
    # Get unique parent ASINs from reviews
    needed_parent_asins = {r["parent_asin"] for r in reviews_subset if r.get("parent_asin")}
    
    # Fetch corresponding metadata
    meta_dict = {}
    for m in metadata_stream:
        if m["parent_asin"] in needed_parent_asins:
            meta_dict[m["parent_asin"]] = {k: v for k, v in m.items()}
    
    print(f"Fetched {len(reviews_subset)} reviews and {len(meta_dict)} product metadata records")
    return reviews_subset, meta_dict


def save_to_json(data, filename):
    """
    Save data to JSON file.
    
    Args:
        data: Data to save (list, dict, etc.)
        filename: Name of the file to save to
    """
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    data_type = "items" if isinstance(data, list) else "records"
    count = len(data) if hasattr(data, '__len__') else "unknown"
    print(f"Saved {count} {data_type} to {filename}")


def load_from_json(filename):
    """
    Load data from JSON file.
    
    Args:
        filename: Name of the file to load from
        
    Returns:
        Loaded data (list, dict, etc.)
    """
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data


def save_reviews_and_metadata(reviews, metadata, reviews_file="sample_datasets/reviews_subset_xs.json", metadata_file="sample_datasets/metadata_dict_xs.json"):
    """
    Save both reviews and metadata to separate JSON files.
    
    Args:
        reviews: List of review dictionaries
        metadata: Dictionary of metadata (parent_asin -> metadata)
        reviews_file: Filename for reviews (default: reviews_subset_xs.json)
        metadata_file: Filename for metadata (default: metadata_dict_xs.json)
    """
    save_to_json(reviews, reviews_file)
    save_to_json(metadata, metadata_file)


def load_reviews_and_metadata(reviews_file="sample_datasets/reviews_subset_xs.json", metadata_file="sample_datasets/metadata_dict_xs.json"):
    """
    Load both reviews and metadata from JSON files.
    
    Args:
        reviews_file: Filename for reviews (default: reviews_subset_xs.json)
        metadata_file: Filename for metadata (default: metadata_dict_xs.json)
        
    Returns:
        tuple: (reviews_list, metadata_dict)
    """
    reviews = load_from_json(reviews_file)
    metadata = load_from_json(metadata_file)
    return reviews, metadata


def add_property_to_schema(client, class_name, property_config):
    """
    Add a new property to an existing Weaviate schema class.
    
    Args:
        client: Weaviate client instance
        class_name: Name of the class to add property to
        property_config: Dictionary containing property configuration
                        e.g., {"name": "hasReviews", "dataType": ["Review"], "description": "Reviews written about this product"}
    
    Returns:
        bool: True if property was added, False if it already exists
    """
    try:
        # Fetch current schema
        schema = client.schema.get(class_name)
        
        # Check if property already exists
        prop_names = [p["name"] for p in schema["properties"]]
        
        if property_config["name"] not in prop_names:
            client.schema.property.create(class_name, property_config)
            print(f"Added '{property_config['name']}' property to {class_name} class.")
            return True
        else:
            print(f"'{property_config['name']}' already exists in {class_name} class.")
            return False
            
    except Exception as e:
        print(f"Error adding property to schema: {e}")
        return False


def ingest_products_batch(client, meta_dict, batch_size=100, class_name="Product"):
    """
    Batch-ingest normalized product metadata into a Weaviate cluster.

    Args:
        client (weaviate.Client): Connected Weaviate client instance.
        meta_dict (dict): Dictionary of {parent_asin: metadata_dict}.
        batch_size (int): Number of objects per batch (default 100).
        class_name (str): Weaviate class name for ingestion (default "Product").

    Returns:
        dict: Mapping of parent_asin -> UUID used in Weaviate.
    """
    product_uuid_map = {}

    with client.batch(batch_size=batch_size) as batch:
        for parent_asin, meta in meta_dict.items():
            normalized = DataNormalizer.normalize_product(meta, parent_asin)
            uid = str(uuid.uuid4())
            product_uuid_map[parent_asin] = uid

            batch.add_data_object(
                data_object=normalized,
                class_name=class_name,
                uuid=uid
            )

    print(f"Ingested {len(product_uuid_map)} products into class '{class_name}'.")
    return product_uuid_map


def ingest_reviews_batch(client, reviews_list, product_uuid_map, batch_size=50, class_name="Review"):
    """
    Batch-ingest normalized reviews and link them to their corresponding Product objects.

    Args:
        client (weaviate.Client): Connected Weaviate client instance.
        reviews_list (list): List of raw review dictionaries.
        product_uuid_map (dict): Mapping of parent_asin -> Product UUID (from product ingestion).
        batch_size (int): Batch size for ingestion (default 50).
        class_name (str): Weaviate class name for reviews (default "Review").

    Returns:
        dict: Mapping of review_uuid -> parent_asin for successfully ingested reviews.
    """

    review_uuid_map = {}

    # Step 1: Insert Review objects to weaviate
    with client.batch(batch_size=batch_size) as batch:
        for review in reviews_list:
            parent_asin = review.get("parent_asin")
            if not parent_asin or parent_asin not in product_uuid_map:
                continue  # Skip orphan reviews

            normalized = DataNormalizer.normalize_review(review)
            review_uuid = str(uuid.uuid4())
            review_uuid_map[review_uuid] = parent_asin

            batch.add_data_object(
                data_object=normalized,
                class_name=class_name,
                uuid=review_uuid
            )

    print(f"Inserted {len(review_uuid_map)} '{class_name}' objects.")

    # Step 2: Link Products metdata and Reviews
    with client.batch(batch_size=batch_size) as batch:
        for review_uuid, parent_asin in review_uuid_map.items():
            if parent_asin not in product_uuid_map:
                continue

            product_uuid = product_uuid_map[parent_asin]

            batch.add_reference(
                from_object_uuid=product_uuid,               # Product is the source
                from_object_class_name="Product",
                from_property_name="hasReviews",             # property in Product schema
                to_object_uuid=review_uuid,                  # Review is the target
                to_object_class_name=class_name
            )

    print(f"Linked {len(review_uuid_map)} Product metadata and Review relationships.")
    return review_uuid_map
