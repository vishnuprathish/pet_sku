"""
Data Loader - CSV loading, validation, and competitor grouping
"""

import pandas as pd
import json
from typing import Dict, List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class SKUDataLoader:
    """Load and process SKU data from CSV"""

    def __init__(self, csv_path: str = "asin_data_filled.csv"):
        """Initialize data loader with CSV path"""
        self.csv_path = csv_path
        self.df = None
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None

    def load_data(self) -> pd.DataFrame:
        """Load CSV data with validation"""
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"✅ Loaded {len(self.df)} SKUs from {self.csv_path}")

            # Validate required columns
            required_cols = ['product_id', 'title', 'bullet_points', 'description_filled',
                           'retailer_category_node', 'retailer_brand_name']
            missing = [col for col in required_cols if col not in self.df.columns]
            if missing:
                print(f"⚠️  Missing columns: {missing}")

            # Handle missing/empty data
            self._handle_missing_data()

            # Parse JSON fields
            self._parse_json_fields()

            return self.df

        except Exception as e:
            print(f"❌ Error loading CSV: {e}")
            raise

    def _handle_missing_data(self):
        """Handle missing or empty data"""
        # Fill NaN with empty strings for text fields
        text_fields = ['title', 'description_filled', 'retailer_brand_name']
        for field in text_fields:
            if field in self.df.columns:
                self.df[field] = self.df[field].fillna('')

        # Handle bullet_points (might be empty lists or strings)
        if 'bullet_points' in self.df.columns:
            self.df['bullet_points'] = self.df['bullet_points'].fillna('[]')

        # Handle rankings (fill with high numbers if missing - indicates poor rank)
        rank_fields = ['avg_rank_search', 'avg_rank_category', 'min_rank_search', 'min_rank_category']
        for field in rank_fields:
            if field in self.df.columns:
                self.df[field] = self.df[field].fillna(9999)  # Poor rank

    def _parse_json_fields(self):
        """Parse JSON string fields like bullet_points and image_url"""
        # Parse bullet_points from JSON string to list
        if 'bullet_points' in self.df.columns:
            def parse_bullets(x):
                if isinstance(x, list):
                    return x
                try:
                    return json.loads(x) if x else []
                except:
                    return []

            self.df['bullet_points'] = self.df['bullet_points'].apply(parse_bullets)

    def get_sku_by_id(self, product_id: str) -> Optional[Dict]:
        """Get a single SKU by product ID"""
        if self.df is None:
            self.load_data()

        sku_row = self.df[self.df['product_id'] == product_id]
        if len(sku_row) == 0:
            print(f"⚠️  SKU {product_id} not found")
            return None

        return sku_row.iloc[0].to_dict()

    def get_all_skus(self) -> List[Dict]:
        """Get all SKUs as list of dictionaries"""
        if self.df is None:
            self.load_data()

        return self.df.to_dict('records')

    def get_competitors_by_category(self, target_sku_id: str,
                                    category_field: str = 'retailer_category_node') -> List[Dict]:
        """
        Get competitors in same category as target SKU

        Args:
            target_sku_id: Product ID of target SKU
            category_field: Column name for category grouping

        Returns:
            List of competitor SKU dictionaries
        """
        if self.df is None:
            self.load_data()

        # Get target SKU
        target_sku = self.get_sku_by_id(target_sku_id)
        if not target_sku:
            return []

        # Get category
        target_category = target_sku.get(category_field, '')
        if not target_category:
            print(f"⚠️  Target SKU has no category")
            return []

        # Filter by category (exclude target SKU itself)
        competitors = self.df[
            (self.df[category_field] == target_category) &
            (self.df['product_id'] != target_sku_id)
        ]

        print(f"📊 Found {len(competitors)} competitors in category: {target_category}")

        return competitors.to_dict('records')

    def calculate_tfidf_similarity(self, target_sku_id: str,
                                   similarity_threshold: float = 0.3) -> List[Tuple[str, float]]:
        """
        Calculate TF-IDF similarity scores for all SKUs against target

        Args:
            target_sku_id: Product ID of target SKU
            similarity_threshold: Minimum similarity score to include

        Returns:
            List of (product_id, similarity_score) tuples, sorted by score
        """
        if self.df is None:
            self.load_data()

        # Build combined text for TF-IDF
        def build_text(row):
            """Combine title, bullets, and description for TF-IDF"""
            title = str(row['title']) if row['title'] else ''
            desc = str(row['description_filled']) if row['description_filled'] else ''

            # Handle bullets
            bullets = row['bullet_points'] if isinstance(row['bullet_points'], list) else []
            bullets_text = ' '.join(bullets)

            return f"{title} {bullets_text} {desc}"

        # Create text corpus
        self.df['combined_text'] = self.df.apply(build_text, axis=1)

        # Calculate TF-IDF
        if self.tfidf_matrix is None:
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=200,
                stop_words='english',
                ngram_range=(1, 2)
            )
            self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.df['combined_text'])

        # Get target SKU index
        target_idx = self.df[self.df['product_id'] == target_sku_id].index
        if len(target_idx) == 0:
            print(f"⚠️  Target SKU {target_sku_id} not found")
            return []

        target_idx = target_idx[0]

        # Calculate cosine similarity
        similarities = cosine_similarity(
            self.tfidf_matrix[target_idx:target_idx+1],
            self.tfidf_matrix
        )[0]

        # Build results (exclude target itself)
        results = []
        for idx, sim_score in enumerate(similarities):
            if idx != target_idx and sim_score >= similarity_threshold:
                product_id = self.df.iloc[idx]['product_id']
                results.append((product_id, float(sim_score)))

        # Sort by similarity (descending)
        results.sort(key=lambda x: x[1], reverse=True)

        print(f"🔍 Found {len(results)} similar SKUs (TF-IDF > {similarity_threshold})")

        return results

    def get_top_performers(self, n: int = 10, rank_field: str = 'avg_rank_search') -> List[Dict]:
        """
        Get top N performing SKUs based on ranking

        Args:
            n: Number of top performers to return
            rank_field: Ranking column to use

        Returns:
            List of top performer SKU dictionaries
        """
        if self.df is None:
            self.load_data()

        # Sort by rank (lower is better)
        top_performers = self.df.nsmallest(n, rank_field)

        print(f"🏆 Top {n} performers (by {rank_field})")

        return top_performers.to_dict('records')

    def get_category_stats(self, category_field: str = 'retailer_category_node') -> Dict:
        """Get statistics about category distribution"""
        if self.df is None:
            self.load_data()

        category_counts = self.df[category_field].value_counts()

        return {
            'total_skus': len(self.df),
            'categories': category_counts.to_dict(),
            'num_categories': len(category_counts)
        }


def test_data_loader():
    """Test the data loader"""
    loader = SKUDataLoader()

    # Load data
    df = loader.load_data()
    print(f"\nTotal SKUs: {len(df)}")

    # Get category stats
    stats = loader.get_category_stats()
    print(f"\nCategory stats: {stats}")

    # Test with a specific SKU
    test_sku_id = "B0BGR4FTZS"  # Gatorlyte Orange
    print(f"\n--- Testing with SKU: {test_sku_id} ---")

    # Get SKU
    sku = loader.get_sku_by_id(test_sku_id)
    if sku:
        print(f"Title: {sku['title']}")
        print(f"Bullets: {len(sku['bullet_points'])} bullet points")

    # Get competitors
    competitors = loader.get_competitors_by_category(test_sku_id)
    print(f"Competitors: {len(competitors)}")

    # Get similar SKUs
    similar = loader.calculate_tfidf_similarity(test_sku_id, similarity_threshold=0.3)
    if similar:
        print(f"\nTop 5 similar SKUs:")
        for pid, score in similar[:5]:
            print(f"  {pid}: {score:.3f}")

    # Get top performers
    top = loader.get_top_performers(n=5)
    print(f"\nTop 5 performers:")
    for t in top:
        rank = t.get('avg_rank_search', 'N/A')
        print(f"  {t['product_id']}: Rank #{rank} - {t['title'][:50]}...")


if __name__ == "__main__":
    test_data_loader()
