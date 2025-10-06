# 🛍️ Semantic Fashion Search Engine

A semantic search system for Amazon Fashion products using Weaviate vector database, OpenAI embeddings, and natural language query processing. This demonstrates advanced search capabilities including semantic similarity, hybrid search, graph traversal, and AI-powered filter extraction (dynamic query parsing using an LLM)

## 🏗️ Repository Structure

```
sem_rec_testing/
├── 📁 Core Application Files
│   ├── query.py                    # Main CLI tool for running search examples
│   ├── ingest.py                   # Data ingestion script for Weaviate
│   ├── utils.py                    # Utility functions for data handling & Weaviate client
│   ├── create_dataset.py           # Dataset generation script (from the Amazon Reviews 2023 — McAuley Lab huggingface dataset)
│   ├── class_normalizers.py       # Data cleaning and normalization classes
│   ├── class_schemas.py           # Weaviate schema definitions
│   └── prompts.py                  # OpenAI prompt templates
│
├── 📁 Configuration & Data
│   ├── sem_rec_vars.env           # Environment variables (API keys, URLs)
│   ├── requirements.txt         # Python dependencies
│   └── sample_datasets/           # Sample dataset files
│       ├── reviews_subset_xs.json     # Sample review data (10 items)
│       └── metadata_dict_xs.json      # Sample product metadata
│
├── 📁 Development & Examples
│   ├── Sem_Search_nb.ipynb       # Jupyter notebook with development process
│   ├── example_utils_usage.py    # Usage examples for utility functions
│   └── __pycache__/               # Python cache files
```

## 🧠 Dataset Information

**Dataset**: Amazon Reviews 2023 — McAuley Lab
Subset used: Amazon_Fashion
This dataset includes both product metadata (titles, descriptions, features, categories, ratings) and user reviews, allowing for graph-connected semantic retrieval between Product and Review entities.

## 🚀 Project Setup

### Prerequisites
- Python 3.9+
- OpenAI API key
- Weaviate Cloud instance (or local Weaviate)

### 1. Clone and Navigate
```bash
git clone <repository-url>
cd sem_rec_testing
```

### 2. Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv fresh_env

# Activate virtual environment
# On macOS/Linux:
source fresh_env/bin/activate
# On Windows:
# fresh_env\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create or update `sem_rec_vars.env` with your credentials:
```bash
export WEAVIATE_CLUSTER_URL="your-weaviate-cluster-url"
export WEAVIATE_API_KEY="your-weaviate-api-key"
export OPENAI_API_KEY="your-openai-api-key"
export EMBEDDING_MODEL="text2vec-openai"
```

### 5. Load Environment Variables
```bash
source sem_rec_vars.env
```

### 6. Ingest Sample Data into Weaviate
Before running queries, you need to set up the Weaviate schema and ingest the sample data:

```bash
# Run the ingestion script to create schemas and load sample data
python ingest.py
```

This script will:
- Create the Product and Review class schemas in Weaviate
- Load the sample dataset from `sample_datasets/`
- Normalize and ingest 10 sample products and their reviews
- Set up cross-references between Products and Reviews

**Expected Output:**
```
Fetched 10 reviews and 10 product metadata records
Creating Product schema...
Creating Review schema...
Added 'hasReviews' property to Product class.
Ingested 10 products into class 'Product'.
Inserted 10 'Review' objects.
Linked 10 Product metadata and Review relationships.
✅ Data ingestion completed successfully!
```

## 🎯 Usage: A little journey in semantic searching!

### Running the CLI Tool

The main interface is through `query.py`, which provides an interactive menu system:

```bash
# Launch interactive menu
python query.py --menu

# Run specific example directly
python query.py --example 1
```

### Menu Options

```
=== Semantic Search Demonstration Menu ===
1️⃣  Basic semantic search
2️⃣  Hybrid (text + vector) search  
3️⃣  Linked Product→Review graph query
4️⃣  Hybrid + filters (dynamic query parsing using LLM)
0️⃣  Exit
```

## 📦 Generating a new Dataset

FYI: This repo includes small snippets already created from the larger HuggingFace Amazon reviews 2023 dataset for ease of use. However, if you want, you can create your own larger subset

### Using the Dataset Generation Script

The `create_dataset.py` script allows you to create custom-sized datasets from the HuggingFace Amazon Reviews 2023 dataset. This is useful when you want to work with larger datasets than the default 10-item examples.

#### Basic Usage
```bash
# Create a dataset with 100 reviews (auto-generated filenames)
python create_dataset.py --size 100

# Create a dataset with custom prefix
python create_dataset.py --size 250 --output-prefix fashion_sample

# Create a dataset with specific filenames
python create_dataset.py --size 500 --reviews-file large_reviews.json --metadata-file large_metadata.json

# Get help and see all options
python create_dataset.py --help
```

#### What It Does
1. **Fetches Data**: Streams the specified number of reviews from HuggingFace Amazon Reviews 2023 dataset
2. **Retrieves Metadata**: Gets corresponding product metadata for each review
3. **Saves Locally**: Creates JSON files for both reviews and metadata
4. **Creates Info File**: Generates a summary file with dataset details and reproduction commands

#### Output Files
For a dataset with `--size 100 --output-prefix my_data`, you'll get:
- `my_data_reviews.json` - Review data
- `my_data_metadata.json` - Product metadata  
- `my_data_info.json` - Dataset summary and reproduction info

#### Reproducibility
Each dataset creation generates an info file containing the exact command needed to reproduce the dataset, ensuring full reproducibility for research and development.

## 📊 Sample Usage & Results

### Example 1: Basic Semantic Search
**Query**: "comfortable women's socks that don't slip off easily"

```bash
python query.py --example 1
```

**Sample Output**:
```
============================================================
RESULTS (Example 1)
============================================================
1. XX-Large Slip Stop Single Tread Slipper Socks (6 Pairs) (Gray) | ⭐ 4.3 | Brand: — | $20.99
2. VERO MONTE 4 Pairs Womens TRULY No Show Socks (Black, 7.5-9), Black, Size 7.5 | ⭐ 4.0 | Brand: —
3. Twotwowin womens Casual | ⭐ 3.7 | Brand: —
============================================================
```

### Example 2: Hybrid Search
**Query**: "silver jewelry with a photo locket"

```bash
python query.py --example 2
```

**Sample Output**:
```
============================================================
RESULTS (Example 2)
============================================================
1. CHUVORA 925 Sterling Silver Open Celtic Knot Circle Round Pendant Locket with Photo Necklace for Women, 18 inches | ⭐ 4.3 | Brand: —
2. joyliveCY Women Charm Jewerly Rose Gold Plated Stud Special Cute Owl Earrings | ⭐ 4.1 | Brand: —
3. Sterling Silver 3mm Round Cut CZ Tennis Bracelet 8 Inches | ⭐ 3.3 | Brand: —
============================================================
```

### Example 3: Graph Traversal (Product → Reviews)
**Query**: "highly rated jewelry gifts for women"

```bash
python query.py --example 3
```

**Sample Output**:
```
============================================================
RESULTS (Example 3)
============================================================
1. CHUVORA 925 Sterling Silver Open Celtic Knot Circle Round Pendant Locket with Photo Necklace for Women, 18 inches | ⭐ 4.3
2. Sterling Silver 3mm Round Cut CZ Tennis Bracelet 8 Inches | ⭐ 3.3
============================================================
```

### Example 4: AI-Powered Dynamic Filters
**Query**: "silver locket jewelry under $50 with rating above 4 stars"

```bash
python query.py --example 4
```

**Sample Output**:
```
Extracted filters: {
  "price": {"operator": "LessThan", "valueNumber": 50},
  "average_rating": {"operator": "GreaterThan", "valueNumber": 4}
}

============================================================
RESULTS (Example 4)
============================================================
1. CHUVORA 925 Sterling Silver Open Celtic Knot Circle Round Pendant Locket with Photo Necklace for Women, 18 inches | ⭐ 4.3 | Brand: — | $20.99
============================================================
```

## 🔧 Key Features

### 🎯 Search Capabilities
- **Semantic Vector Search**: Find products by meaning, not just keywords
- **Hybrid Search**: Combines vector similarity with keyword matching
- **Graph Traversal**: Navigate Product→Review relationships
- **Dynamic Filtering**: Dynamically Parses natural language query and builds a weaviate compatible filter to run a complex query. 

### 🤖 AI Integration
- **OpenAI Embeddings**: Powers semantic understanding
- **GPT-4 Filter Extraction**: Converts natural language to structured filters
- **Smart Query Processing**: Handles complex, multi-faceted queries

### 🗄️ Data Management
- **Weaviate Vector Database**: Scalable vector storage and retrieval. 
- **Data Normalization**: Handles inconsistent Amazon dataset formats
- **Schema Management**: Flexible Product and Review class definitions

## 📁 Core Components

### `query.py` - Main CLI Interface
Interactive command-line tool with 4 progressive search examples demonstrating increasing complexity.

### `ingest.py` - Data Ingestion Pipeline  
Handles loading, normalizing, and ingesting Amazon Fashion data into Weaviate with proper schema relationships.

### `utils.py` - Utility Functions
- Weaviate client factory
- Data loading/saving functions  
- Schema property management
- Batch ingestion helpers

### `class_normalizers.py` - Data Cleaning
Robust data normalization handling:
- Price string → float conversion
- Nested category flattening
- Timestamp standardization
- Brand extraction from JSON

### `class_schemas.py` - Weaviate Schemas
Defines Product and Review class structures with proper vectorization and cross-references.

## 🛠️ Development Workflow

### Data Preparation
1. **Fetch Data**: Stream Amazon Fashion dataset from HuggingFace
2. **Normalize**: Clean and standardize data formats
3. **Save Locally**: Save processed data as JSON files

### Schema Setup
1. **Define Classes**: Product and Review schemas
2. **Create Properties**: Add cross-reference fields to enable rich semantic queries
3. **Configure Vectorization**: Set up OpenAI text2vec as embedding model

### Ingestion Process
1. **Load Data**: From saved JSON files or fresh fetch
2. **Batch Insert**: Products first, then Reviews
3. **Link References**: Create Product↔Review relationships

### Query Examples
1. **Basic Semantic**: Pure vector similarity search
2. **Hybrid Search**: Vector + keyword combination
3. **Graph Traversal**: Multi-class relationship queries
4. **Dynamic Filters**: AI-powered query parsing

## 🔍 Advanced Features

### Natural Language Filter Extraction
The system can parse complex queries like:
- "silver jewelry under $50 rated above 4 stars"
- "comfortable socks that don't slip off easily"
- "highly rated gifts for women"

### Hybrid Search Tuning
Alpha parameter controls vector vs. keyword balance:
- `alpha=0.0`: Pure keyword search
- `alpha=0.7`: Balanced hybrid (default)
- `alpha=1.0`: Pure vector search

### Graph Relationship Queries
Seamlessly traverse Product→Review relationships:
```graphql
{
  Get {
    Product {
      title
      hasReviews {
        ... on Review {
          review_title
          rating
          review_text
        }
      }
    }
  }
}
```
What’s happening here:

- Product and Review are linked via a hasReviews reference.
- The inline fragment ... on Review tells GraphQL which fields to pull from the related (Reviews) class.
- Traverses the graph structure while staying inside a semantic retrieval context.
- TL:DR Expreses both semantic meaning and object relationships in a single query

## 🚨 Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'openai'**
```bash
# Ensure virtual environment is activated
source fresh_env/bin/activate
pip install openai>=1.12.0
```
Also can run the following
```bash
source sem_rec_vars.env && ./fresh_env/bin/python query.py --menu
```

**Weaviate Connection Error**
```bash
# Check environment variables are loaded
source sem_rec_vars.env
# Verify Weaviate cluster is running
```

**Empty Search Results**
- Ensure data has been ingested via `ingest.py`
- Check Weaviate cluster has data
- Verify API keys are correct

### Environment Setup
If you encounter Python environment issues:
```bash
# Create fresh environment (here we name the venv fresh_env, but feel free to name it anything you like :) 
python3 -m venv fresh_env 
source fresh_env/bin/activate
pip install -r requirements.txt
```

## 📈 Performance Notes

- **Dataset Size**: As of the writing of this README, currently using a 10-item subset for development since the Weavaite sandbox limits calls to 2000/day/cluster
- **Batch Processing**: Configurable batch sizes for ingestion
- **Vector Dimensions**: Uses OpenAI's text-embedding-ada-002 (1536 dimensions)
- **Query Speed**: Sub-second response times for typical queries
---

**Built with**: Python 3.9+ • Weaviate • OpenAI • HuggingFace Datasets
