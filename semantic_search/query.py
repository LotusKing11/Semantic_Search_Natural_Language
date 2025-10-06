"""Demonstration script: progressively advanced Weaviate product queries."""

import json
import logging
import argparse
import os
from openai import OpenAI
from class_schemas import product_class, review_class
from prompts import create_filter_prompt
from utils import get_weaviate_client

# LOGGING CONFIGURATION
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

# OPENAI CLIENT (needed for Example 4)
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
oai_client = OpenAI(api_key=OPENAI_API_KEY)


# ---------------------------------------------------------------------
# Filter Extraction Helpers (needed for Example 4)
# ---------------------------------------------------------------------
def extract_filters_from_query(query_text: str):
    """Parses natural language queries like into filter objects that can be applied to Weaviate searches.
    :param query_text: Natural language search query
    :return: Dictionary of extracted filters or empty dict if extraction fails
    """

    prompt = create_filter_prompt.format(product_class_schema=product_class, review_class_schema=review_class, query_text=query_text)
    logger.info("Extracting filters from query: %s", query_text)
    try:
        response = oai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        raw_text = response.choices[0].message.content.strip()
        filters = json.loads(raw_text)
        logger.info("Created Filter Object: %s", filters)
        return filters
    except Exception as e:
        logger.warning("Filter extraction failed: %s", e)
        return {}


def build_where_clause(filters: dict):
    """Convert extracted filters into valid Weaviate where clause.
    Transforms filter dictionaries into Weaviate GraphQL "where" clause syntax,
    Supports both simple comparisons and nested logical operations.
    
    :param filters: Dictionary of field filters from extract_filters_from_query
    :return: Weaviate where clause dict or None if no filters
    """
    if not filters:
        return None

    def normalize_operand(field, fdata):
        # If this filter contains nested logical operands
        if isinstance(fdata, dict) and "operands" in fdata:
            return {
                "operator": fdata["operator"],
                "operands": [normalize_operand(field, sub) for sub in fdata["operands"]],
            }

        # Handle simple filters (non-nested)
        operand = {"path": [field], "operator": fdata.get("operator", "Equal")}

        # Add correct value type
        for key in [
            "valueNumber", "valueInt", "valueText", "valueString",
            "valueBoolean", "valueDate"
        ]:
            if key in fdata and fdata[key] is not None:
                operand[key] = fdata[key]
                break

        # Fallback: for text containment queries
        if fdata.get("operator") == "Contains" and "valueString" not in operand:
            val = fdata.get("valueText") or fdata.get("valueString")
            if val:
                operand["valueString"] = val

        return operand

    # Main assembly
    operands = []
    for field, fdata in filters.items():
        # Backwards compatibility: allow direct list of filters (already operand-style)
        if isinstance(fdata, list):
            for sub in fdata:
                operands.append(normalize_operand(field, sub))
        else:
            operands.append(normalize_operand(field, fdata))

    # Return top-level logical operator (AND by default)
    return {"operator": "And", "operands": operands}


# ---------------------------------------------------------------------
# Query Examples (increasing complexity)
# ---------------------------------------------------------------------
def example_1_basic_semantic(client):
    """Perform basic semantic vector search for products.
    """
    logger.info("Running Example 1: Basic semantic search")
    query_text = "comfortable women's socks that don't slip off easily"
    result = (
        client.query.get("Product", ["title", "brand", "price", "average_rating"])
        .with_near_text({"concepts": [query_text]})
        .with_limit(3)
        .do()
    )
    # basic error handling
    if "error" in result:
        logger.error("GraphQL Error: %s", result["errors"])
        return

    products = result.get("data", {}).get("Get", {}).get("Product", [])
    if not products:
        logger.info("No results found.")
        return
    
    #Print the results nicely in the command line
    logger.info("\n" + "="*60)
    logger.info("RESULTS (Example 1 - Basic semantic vector search for products)")
    logger.info("Query text: %s", query_text)
    logger.info("="*60)
    for i, p in enumerate(products, start=1):
        title = p.get("title", "Unknown Title")
        brand = p.get("brand") or "—"
        rating = p.get("average_rating", "N/A")
        price = p.get("price")
        line = f"{i}. {title} | ⭐ {rating} | Brand: {brand}"
        if price not in (None, "None"):
            line += f" | ${price}"
        logger.info(line)
    logger.info("="*60 + "\n")


def example_2_hybrid_search(client):
    """Perform hybrid search combining vector and keyword matching.
    """
    logger.info("Running Example 2: Hybrid search")
    query_text = "silver jewelry with a photo locket"
    result = (
        client.query.get("Product", ["title", "brand", "average_rating"])
        .with_hybrid(query_text, alpha=0.7)
        .with_limit(3)
        .do()
    )
    # basic error handling
    if "error" in result:
        logger.error("Error: %s", result["errors"])
        return

    products = result.get("data", {}).get("Get", {}).get("Product", [])
    if not products:
        logger.info("No results found.")
        return
    
    #Print the results nicely in the command line
    logger.info("\n" + "="*60)
    logger.info("RESULTS (Example 2 - Hybrid search combining vector and keyword matching)")
    logger.info("Query text: %s", query_text)
    logger.info("="*60)
    for i, p in enumerate(products, start=1):
        title = p.get("title", "Unknown Title")
        brand = p.get("brand") or "—"
        rating = p.get("average_rating", "N/A")
        logger.info(f"{i}. {title} | ⭐ {rating} | Brand: {brand}")
    logger.info("="*60 + "\n")



def example_3_linked_reviews(client):
    """Search products and include linked review data. Demonstrates traversing Product → Review relationships.
    """
    logger.info("Running Example 3: Linked Product→Review search")
    query_text = "highly rated jewelry gifts for women"

    result = (
        client.query
        .get(
            "Product",
            [
                "title",
                "average_rating",
                "hasReviews { ... on Review { review_title rating review_text } }",
            ],
        )
        .with_near_text({"concepts": [query_text]})
        .with_limit(3)
        .do()
    )
    #logger.info("Query results (raw): %s", result)
    # basic error handling
    products = result.get("data", {}).get("Get", {}).get("Product", [])
    if not products:
        logger.info("No results found.")
        return
    
    #Print the results nicely in the command line
    logger.info("\n" + "="*60)
    logger.info("RESULTS (Example 3 - Search products and include linked review data.)")
    logger.info("Query text: %s", query_text)
    logger.info("="*60)
    for i, p in enumerate(products, start=1):
        title = p.get("title", "Unknown Title")
        rating = p.get("average_rating", "N/A")
        logger.info(f"{i}. {title} | ⭐ {rating}")

        # Fetch up to two sample reviews
        reviews = p.get("hasReviews") or []
        for r in reviews[:2]:
            r_title = r.get("review_title", "—")
            r_rating = r.get("rating", "—")
            r_text = r.get("review_text", "") or ""
            short = (r_text[:100] + "...") if len(r_text) > 100 else r_text
            logger.info(f"    🗣️  {r_title} ({r_rating}⭐): {short}")
    logger.info("="*60 + "\n")


def example_4_dynamic_filters(client):
    """Perform hybrid search with AI-extracted filters from natural language.
        Shows the capability to dynamically parse natural language queries, 
        providing a more intuitive and fundamentally flexible search experience
    """

    logger.info("Running Example 4: Hybrid search with dynamic filters")
    query_text = "silver locket jewelry under $50 with rating above 4 stars"
    logger.info("Query text: %s", query_text)
    filters = extract_filters_from_query(query_text)
    where_clause = build_where_clause(filters)
    #logger.info(f"Final WHERE clause: {json.dumps(where_clause, indent=2)}")

    result = (
        client.query
        .get(
            "Product",
            [
                "title",
                "brand",
                "price",
                "average_rating",
                "hasReviews { ... on Review { review_title rating review_text } }",
            ],
        )
        .with_hybrid(query_text, alpha=0.75)
        .with_where(where_clause)
        .with_limit(3)
        .do()
    )
    # basic error handling
    if "errors" in result:
        logger.error("GraphQL Error: %s", result["errors"])
        return

    products = result.get("data", {}).get("Get", {}).get("Product", [])
    if not products:
        logger.info("No results found.")
        return
    
    #Print the results nicely in the command line
    logger.info("\n" + "="*60)
    logger.info("RESULTS (Example 4 - Hybrid search with AI-extracted filters from natural language)")
    logger.info("Query text: %s", query_text)
    logger.info("="*60)
    for i, p in enumerate(products, start=1):
        title = p.get("title", "Unknown Title")
        brand = p.get("brand") or "—"
        rating = p.get("average_rating", "N/A")
        price = p.get("price")
        line = f"{i}. {title} | ⭐ {rating} | Brand: {brand}"
        if price not in (None, "None"):
            line += f" | ${price}"
        logger.info(line)

        reviews = p.get("hasReviews") or []
        for r in reviews[:2]:
            r_title = r.get("review_title", "—")
            r_rating = r.get("rating", "—")
            r_text = r.get("review_text", "") or ""
            short = (r_text[:100] + "...") if len(r_text) > 100 else r_text
            logger.info(f"    🗣️  {r_title} ({r_rating}⭐): {short}")
    logger.info("="*60 + "\n")


# ---------------------------------------------------------------------
# CLI and __main__ function Logic
# ---------------------------------------------------------------------
def run_example(client, example_num):
    """Execute a specific query example by number.
    
    :param client: Weaviate client instance
    :param example_num: Example number (1-4) to run
    """
    examples = {
        1: example_1_basic_semantic,
        2: example_2_hybrid_search,
        3: example_3_linked_reviews,
        4: example_4_dynamic_filters,
    }
    func = examples.get(example_num)
    if func:
        func(client)
    else:
        logger.warning("Invalid example number: %s", example_num)


def show_menu():
    """Display interactive menu and get user selection.
    
    :return: User's menu choice as string
    """
    print("\n=== Semantic Search Demonstration Menu ===")
    print("1️⃣  Basic semantic search")
    print("2️⃣  Hybrid (text + vector) search")
    print("3️⃣  Linked Product→Review graph query")
    print("4️⃣  Hybrid + filters (dynamic query parsing using LLM)")
    print("0️⃣  Exit")
    return input("\nSelect an example to run (1-4): ").strip()


def main():
    """Main CLI entry point with argument parsing and menu handling."""
    parser = argparse.ArgumentParser(description="Weaviate query demonstration CLI tool")
    parser.add_argument(
        "--example",
        type=int,
        help="Example number to run directly (1-4)",
    )
    parser.add_argument(
        "--menu",
        action="store_true",
        help="Launch interactive menu mode",
    )
    args = parser.parse_args()

    client = get_weaviate_client()

    if args.example:
        run_example(client, args.example)
    elif args.menu:
        while True:
            choice = show_menu().strip()
            if not choice:
                logger.info("No input detected — returning to menu.")
                continue
            if choice == "0":
                print("👋 Exiting. Goodbye!")
                break
            if not choice.isdigit() or int(choice) not in range(1, 5):
                logger.warning("Invalid input. Please enter a number between 1–4.")
                continue
            run_example(client, int(choice))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
