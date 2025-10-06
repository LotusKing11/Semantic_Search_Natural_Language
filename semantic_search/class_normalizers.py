"""
NORMALIZERS CLASS TO HANDLE INCONSISTENCIES IN THE DATA AND MAKE CLEAN DICTS
THAT CAN BE EASILY INGESTED INTO ALREADY CREATED WEAVIATE CLUSTER CLASSES.
"""

import json
import uuid
from datetime import datetime, timezone


class DataNormalizer:
    """Utility class for cleaning and normalizing Amazon product and review data."""

    # ---------- Helper Methods ----------
    @staticmethod
    def safe_text(value):
        """Convert any value to a clean string, joining lists and handling None.
        
        :param value: Input value of any type
        :return: Clean string representation
        """
        if value is None:
            return ""
        if isinstance(value, list):
            return " ".join(str(v) for v in value if v)
        return str(value).strip()

    @staticmethod
    def safe_text_list(value):
        """Convert any value to a list of strings.
        
        :param value: Input value of any type
        :return: List of string values
        """
        if value is None:
            return []
        if isinstance(value, list):
            return [str(v) for v in value if v]
        return [str(value)]

    # ---------- Product Normalizer ----------
    @classmethod
    def normalize_product(cls, product, parent_asin):
        """Normalize raw product metadata into clean dict matching Weaviate schema.
        
        Handles data type inconsistencies, extracts brand from details JSON,
        flattens nested categories, and converts price strings to floats.
        
        :param product: Raw product metadata dictionary
        :param parent_asin: Product identifier string
        :return: Normalized product dictionary ready for Weaviate ingestion
        """

        # --- details ---
        details_raw = product.get("details")
        details_str = None
        brand = None
        if isinstance(details_raw, str):
            details_str = details_raw
            try:
                parsed = json.loads(details_raw)
                if isinstance(parsed, dict):
                    brand = parsed.get("brand") or product.get("brand")
            except json.JSONDecodeError:
                pass
        elif isinstance(details_raw, dict):
            details_str = json.dumps(details_raw)
            brand = details_raw.get("brand") or product.get("brand")

        # --- categories ---
        categories = product.get("categories")
        if categories:
            if isinstance(categories, list) and all(isinstance(c, list) for c in categories):
                categories = [item for sublist in categories for item in sublist]
            elif not isinstance(categories, list):
                categories = [str(categories)]
        else:
            categories = []

        # --- features ---
        features = cls.safe_text_list(product.get("features"))

        # --- price ---
        price = product.get("price")
        if price:
            if isinstance(price, str):
                try:
                    price = float(price.replace("$", "").replace(",", "").strip())
                except ValueError:
                    price = None
        else:
            price = None

        # --- ratings ---
        avg_rating = product.get("average_rating")
        try:
            avg_rating = float(avg_rating) if avg_rating is not None else None
        except (TypeError, ValueError):
            avg_rating = None

        rating_number = product.get("rating_number")
        try:
            rating_number = int(rating_number) if rating_number is not None else None
        except (TypeError, ValueError):
            rating_number = None

        # --- bought_together ---
        bought_together = product.get("bought_together")
        if bought_together is None:
            bought_together = []
        elif isinstance(bought_together, str):
            bought_together = [bought_together]
        elif not isinstance(bought_together, list):
            bought_together = [str(bought_together)]

        # --- normalized output ---
        return {
            "parent_asin": cls.safe_text(parent_asin),
            "main_category": cls.safe_text(product.get("main_category")),
            "title": cls.safe_text(product.get("title")),
            "subtitle": cls.safe_text(product.get("subtitle")),
            "description": cls.safe_text(product.get("description")),
            "features": features,
            "brand": cls.safe_text(brand or product.get("brand")),
            "store": cls.safe_text(product.get("store")),
            "categories": categories,
            "price": price,
            "average_rating": avg_rating,
            "rating_number": rating_number,
            "details": cls.safe_text(details_str),
            "author": cls.safe_text(product.get("author")),
            "bought_together": cls.safe_text_list(bought_together),
        }

    # ---------- Review Normalizer ----------
    @classmethod
    def normalize_review(cls, review):
        """Normalize raw review data into clean dict matching Weaviate schema.
        
        Converts timestamps from epoch milliseconds to ISO8601 format,
        handles boolean string conversions, and ensures proper data types.
        
        :param review: Raw review dictionary from dataset
        :return: Normalized review dictionary ready for Weaviate ingestion
        """

        # --- rating ---
        rating = review.get("rating")
        try:
            rating = float(rating) if rating is not None else None
        except (ValueError, TypeError):
            rating = None

        # --- title & text ---
        review_title = cls.safe_text(review.get("title"))
        review_text = cls.safe_text(review.get("text"))

        # --- verified purchase ---
        verified = review.get("verified_purchase")
        if isinstance(verified, str):
            verified = verified.lower() == "true"
        elif not isinstance(verified, bool):
            verified = False

        # --- helpful votes ---
        helpful = review.get("helpful_vote")
        try:
            helpful = int(helpful) if helpful is not None else 0
        except (ValueError, TypeError):
            helpful = 0

        # --- timestamp ---
        ts = review.get("timestamp")
        ts_str = None
        if isinstance(ts, (int, float)):
            try:
                ts_str = datetime.fromtimestamp(ts / 1000, tz=timezone.utc).isoformat().replace("+00:00", "Z")
            except Exception:
                ts_str = None
        elif isinstance(ts, str):
            ts_str = ts

        # --- IDs ---
        review_id = review.get("asin") or str(uuid.uuid4())
        parent_asin = cls.safe_text(review.get("parent_asin"))
        user_id = cls.safe_text(review.get("user_id"))

        return {
            "review_id": review_id,
            "parent_asin": parent_asin,
            "user_id": user_id,
            "rating": rating,
            "review_title": review_title,
            "review_text": review_text,
            "verified_purchase": verified,
            "helpful_vote": helpful,
            "timestamp": ts_str,
        }
