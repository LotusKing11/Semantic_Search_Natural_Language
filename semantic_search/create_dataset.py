#!/usr/bin/env python3
"""
Dataset Generation Script for Amazon Fashion Reviews

This script created custom-sized datasets from the HuggingFace 
Amazon Reviews 2023 dataset (McAuley Lab). It utilizes the utils.py functions
to fetch, process, and save data locally for reproducible dataset creation.

Usage:
    python create_dataset.py --size 100 --output-prefix my_dataset
    python create_dataset.py --size 500 --reviews-file large_reviews.json --metadata-file large_metadata.json
"""

import argparse
import sys
import os
from datetime import datetime
from utils import (
    fetch_amazon_reviews_and_metadata,
    save_reviews_and_metadata,
    save_to_json
)


def create_dataset(num_reviews, reviews_filename=None, metadata_filename=None, output_prefix=None):
    """
    Create a custom dataset from HuggingFace Amazon Reviews 2023.
    
    Args:
        num_reviews (int): Number of reviews to fetch
        reviews_filename (str, optional): Custom filename for reviews
        metadata_filename (str, optional): Custom filename for metadata  
        output_prefix (str, optional): Prefix for auto-generated filenames
    
    Returns:
        tuple: (reviews_filename, metadata_filename) of created files
    """
    
    print(f"🚀 Starting dataset creation for {num_reviews} reviews...")
    print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # Generate filenames if not provided
    if not reviews_filename or not metadata_filename:
        if output_prefix:
            base_name = output_prefix
        else:
            base_name = f"amazon_fashion_{num_reviews}"
            
        reviews_filename = reviews_filename or f"{base_name}_reviews.json"
        metadata_filename = metadata_filename or f"{base_name}_metadata.json"
    
    print(f"📁 Output files:")
    print(f"   Reviews: {reviews_filename}")
    print(f"   Metadata: {metadata_filename}")
    print()
    
    try:
        # Fetch data from HuggingFace
        print("📥 Fetching data from HuggingFace Amazon Reviews 2023 dataset...")
        reviews, metadata = fetch_amazon_reviews_and_metadata(num_reviews=num_reviews)
        
        print(f"✅ Successfully fetched:")
        print(f"   • {len(reviews)} reviews")
        print(f"   • {len(metadata)} product metadata records")
        print()
        
        # Save to files
        print("💾 Saving data to JSON files...")
        save_reviews_and_metadata(
            reviews=reviews,
            metadata=metadata,
            reviews_file=reviews_filename,
            metadata_file=metadata_filename
        )
        
        # Create dataset info file
        info_filename = f"{os.path.splitext(reviews_filename)[0]}_info.json"
        dataset_info = {
            "creation_timestamp": datetime.now().isoformat(),
            "source_dataset": "McAuley-Lab/Amazon-Reviews-2023",
            "subset": "Amazon_Fashion",
            "requested_reviews": num_reviews,
            "actual_reviews": len(reviews),
            "metadata_records": len(metadata),
            "files": {
                "reviews": reviews_filename,
                "metadata": metadata_filename,
                "info": info_filename
            },
            "reproduction_command": f"python create_dataset.py --size {num_reviews} --reviews-file {reviews_filename} --metadata-file {metadata_filename}"
        }
        
        save_to_json(dataset_info, info_filename)
        
        print("🎉 Dataset creation completed successfully!")
        print(f"📊 Dataset summary saved to: {info_filename}")
        print()
        print("🔄 To reproduce this dataset, run:")
        print(f"   {dataset_info['reproduction_command']}")
        
        return reviews_filename, metadata_filename, info_filename
        
    except Exception as e:
        print(f"❌ Error creating dataset: {e}")
        sys.exit(1)


def main():
    """Main function to handle command line arguments and dataset creation."""
    
    parser = argparse.ArgumentParser(
        description="Create custom-sized datasets from HuggingFace Amazon Reviews 2023",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a dataset with 100 reviews using auto-generated filenames
  python create_dataset.py --size 100
  
  # Create a dataset with custom prefix
  python create_dataset.py --size 250 --output-prefix fashion_sample
  
  # Create a dataset with specific filenames
  python create_dataset.py --size 500 --reviews-file large_reviews.json --metadata-file large_metadata.json
  
  # Create a small test dataset
  python create_dataset.py --size 25 --output-prefix test_data
        """
    )
    
    parser.add_argument(
        "--size", "-s",
        type=int,
        required=True,
        help="Number of reviews to fetch (e.g., 100, 500, 1000)"
    )
    
    parser.add_argument(
        "--reviews-file", "-r",
        type=str,
        help="Custom filename for reviews JSON file"
    )
    
    parser.add_argument(
        "--metadata-file", "-m", 
        type=str,
        help="Custom filename for metadata JSON file"
    )
    
    parser.add_argument(
        "--output-prefix", "-p",
        type=str,
        help="Prefix for auto-generated filenames (e.g., 'my_dataset' -> 'my_dataset_reviews.json')"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.size <= 0:
        print("❌ Error: Size must be a positive integer")
        sys.exit(1)
    
    if args.size > 10000:
        print("⚠️  Warning: Requesting a large dataset (>10,000 reviews)")
        print("   This may take several hours to complete and may cause throttling issues...")
        response = input("   Continue? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("Dataset creation cancelled.")
            sys.exit(0)
    
    # Create the dataset
    create_dataset(
        num_reviews=args.size,
        reviews_filename=args.reviews_file,
        metadata_filename=args.metadata_file,
        output_prefix=args.output_prefix
    )


if __name__ == "__main__":
    main()
