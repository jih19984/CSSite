import arxiv
import json
import time

# Target categories based on user request
CATEGORIES = {
    "cs.IR": "Information Retrieval",
    "cs.DS": "Data Structures and Algorithms",
    "cs.AI": "Artificial Intelligence",
    "cs.CV": "Computer Vision",
    "cs.LG": "Machine Learning",
    "cs.CL": "Computation and Language",
    "cs.HC": "Human-Computer Interaction",
    "cs.DB": "Databases",
    "cs.NE": "Neural and Evolutionary Computing",
    "cs.DC": "Distributed, Parallel, and Cluster Computing"
}

def collect_papers_for_erd(total_limit=5000, output_file="papers_dataset.json"):
    """
    Collects papers from arXiv for specific categories and saves them in a format
    suitable for the provided ERD structure.
    """
    # Configure client with delay to respect rate limits
    client = arxiv.Client(
        page_size=100,
        delay_seconds=3.0,
        num_retries=3
    )
    
    papers_per_category = total_limit // len(CATEGORIES)
    all_papers = []
    
    print(f"Starting collection of approximately {total_limit} papers ({papers_per_category} per category)...")
    
    start_time = time.time()
    
    for cat_code, cat_name in CATEGORIES.items():
        print(f"\nFetching category: {cat_code} ({cat_name})...")
        
        search = arxiv.Search(
            query=f"cat:{cat_code}",
            max_results=papers_per_category,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )
        
        count = 0
        try:
            # client.results handles pagination automatically
            for paper in client.results(search):
                # Map to ERD 'Paper' table structure
                # Note: 'id' and 'category_id' will be handled during DB insertion
                paper_data = {
                    "title": paper.title,
                    "authors": ", ".join([a.name for a in paper.authors]), # Stored as text
                    "summary": paper.summary.replace("\n", " "),
                    "url": paper.pdf_url,
                    "published_at": str(paper.published),
                    "embedding": None, # Placeholder for JSON type
                    
                    # Metadata for mapping to Category table later
                    "category_code": cat_code,
                    "category_name": cat_name
                }
                all_papers.append(paper_data)
                count += 1
                
                if count % 100 == 0:
                    print(f"  - Collected {count} papers so far for {cat_code}...")
            
            print(f"  > Finished {cat_code}: {count} papers collected.")
            
        except Exception as e:
            print(f"  ! Error fetching {cat_code}: {e}")
            
    # Save to JSON file
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_papers, f, ensure_ascii=False, indent=4)
        
    elapsed_time = time.time() - start_time
    print(f"\nDone! Saved {len(all_papers)} papers to {output_file}")
    print(f"Total time elapsed: {elapsed_time:.2f} seconds")

def save_categories_meta(output_file="categories.json"):
    """
    Saves the category definitions to a separate JSON file for seeding the Category table.
    """
    categories_data = [
        {"code": code, "name": name} 
        for code, name in CATEGORIES.items()
    ]
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(categories_data, f, ensure_ascii=False, indent=4)
    print(f"Saved category metadata to {output_file}")

if __name__ == "__main__":
    # 1. Save Category metadata
    save_categories_meta()
    
    # 2. Collect Papers (Set total_limit to 5000 for full collection)
    # For testing purposes, you might want to run with a smaller number first.
    collect_papers_for_erd(total_limit=5000)
