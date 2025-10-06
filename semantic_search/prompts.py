""" This file contains LLM prompts needed in this repo """

create_filter_prompt = """.
   
    You are a dependable, consistent JSON filter creator for querying a weaviate cluster that has two classes in it (Product and Review)
    Here are some important guidelines:
    1. ALWAYS Return ONLY the JSON object — no text, explanations, or code fences.
    2. ONLY use Allowed operators - Allowed operators are: And, ContainsAll, ContainsAny, Equal, GreaterThan, GreaterThanEqual, IsNull, LessThan, LessThanEqual, Like, NotEqual, Or, WithinGeoRange
    3. ALWAYS Ensure that the the created filter only references class properties as noted in the schema. The schemas for both the

    An example is included for reference. 

    Examples:
    Query: "cheap silver jewelry under 50 dollars rated above 4 stars"
    Output:
    {{
      "price": {{"operator": "LessThan", "valueNumber": 50}},
      "average_rating": {{"operator": "GreaterThan", "valueNumber": 4}}
    }}



    Product Class Schema {product_class_schema}
    Review Class Schema {review_class_schema}

    Convert this search query into a valid JSON filter for Weaviate if applicable. look for comparators, conditions etc. that would be well suited for a filter. Some Key fields to build filters for include "description", "features", "price" 
    Query: "{query_text}"
    """

