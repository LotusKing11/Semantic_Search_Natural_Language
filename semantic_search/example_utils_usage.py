"""
Examples of how to use some key utils functions to save and load reviews data from the dataset (for easy reference)
"""

from utils import (
    fetch_amazon_reviews_and_metadata,
    save_reviews_and_metadata,
    load_reviews_and_metadata,
    save_to_json,
    load_from_json,
    add_property_to_schema
)

# Example 1: If you already have reviews_subset_xs and meta_dict_xs in a notebook or as variables in another script
# You can save them like this:
def save_existing_data(reviews_subset_xs, meta_dict_xs):
    """Save your existing notebook variables to files"""
    save_reviews_and_metadata(reviews_subset_xs, meta_dict_xs)

# Example 2: Load the saved data for use in ingest.py or other scripts
def load_data_for_ingestion():
    """Load saved data for use in downstream processing"""
    reviews, metadata = load_reviews_and_metadata()
    return reviews, metadata

# Example 3: Fetch fresh data from HuggingFace (can use this in case the data files dont exist, or you want to do a fresh stream and and save)
def fetch_fresh_data(num_reviews=10):
    """Fetch fresh data from HuggingFace dataset"""
    reviews, metadata = fetch_amazon_reviews_and_metadata(num_reviews)
    return reviews, metadata

# Example 4: Add schema properties (for use in ingest.py)
def setup_schema_properties(client):
    """Add necessary properties to Weaviate schema classes"""
    # Add custom properties to any class using the generic function
    custom_property = {
        "name": "customField",
        "dataType": ["text"],
        "description": "A custom field for additional data"
    }
    add_property_to_schema(client, "Product", custom_property)

