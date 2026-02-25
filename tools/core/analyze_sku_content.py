"""
SKU Content Analyzer - Extract and calculate comprehensive metrics
"""

import re
from typing import Dict, List, Optional
from collections import Counter


class SKUContentAnalyzer:
    """Analyze SKU content and calculate metrics"""

    def __init__(self, sku_data: Dict):
        """
        Initialize analyzer with SKU data

        Args:
            sku_data: Dictionary containing SKU information
        """
        self.sku_data = sku_data
        self.product_id = sku_data.get('product_id', '')
        self.title = sku_data.get('title', '')
        self.bullets = sku_data.get('bullet_points', [])
        self.description = sku_data.get('description_filled', '')
        self.brand = sku_data.get('retailer_brand_name', '')
        self.category = sku_data.get('retailer_category_node', '')

        # Rankings
        self.avg_rank_search = sku_data.get('avg_rank_search', 9999)
        self.avg_rank_category = sku_data.get('avg_rank_category', 9999)
        self.min_rank_search = sku_data.get('min_rank_search', 9999)
        self.min_rank_category = sku_data.get('min_rank_category', 9999)

        # Ensure bullets is a list
        if not isinstance(self.bullets, list):
            self.bullets = []

    def analyze(self) -> Dict:
        """
        Run complete analysis and return metrics

        Returns:
            Dictionary containing all metrics and analysis
        """
        return {
            'product_id': self.product_id,
            'brand': self.brand,
            'category': self.category,
            'title_metrics': self.analyze_title(),
            'bullet_metrics': self.analyze_bullets(),
            'description_metrics': self.analyze_description(),
            'keyword_analysis': self.analyze_keywords(),
            'ranking_metrics': self.get_ranking_metrics(),
            'content_completeness': self.calculate_completeness(),
        }

    def analyze_title(self) -> Dict:
        """Analyze title content"""
        if not self.title:
            return {
                'length': 0,
                'word_count': 0,
                'has_brand': False,
                'has_numerals': False,
                'capitalization_pattern': 'empty',
                'issues': ['Empty title']
            }

        # Basic metrics
        length = len(self.title)
        words = self.title.split()
        word_count = len(words)

        # Check for brand
        has_brand = self.brand.lower() in self.title.lower() if self.brand else False

        # Check for numerals
        has_numerals = bool(re.search(r'\d', self.title))

        # Capitalization analysis
        cap_pattern = self._analyze_capitalization(self.title)

        # Structure analysis
        has_quantity = bool(re.search(r'\d+\s*(oz|ml|lb|kg|pack|count|servings?)', self.title, re.IGNORECASE))

        # Check for issues
        issues = []
        if length < 30:
            issues.append('Title very short (< 30 chars)')
        elif length > 100:
            issues.append('Title might be too long (> 100 chars)')

        if not has_brand:
            issues.append('Brand name not clearly identified in title')

        if word_count < 5:
            issues.append('Too few words in title')

        return {
            'text': self.title,
            'length': length,
            'word_count': word_count,
            'has_brand': has_brand,
            'has_numerals': has_numerals,
            'has_quantity': has_quantity,
            'capitalization_pattern': cap_pattern,
            'issues': issues if issues else [],
        }

    def analyze_bullets(self) -> Dict:
        """Analyze bullet points"""
        if not self.bullets:
            return {
                'count': 0,
                'total_length': 0,
                'avg_length': 0,
                'max_length': 0,
                'min_length': 0,
                'issues': ['No bullet points found']
            }

        count = len(self.bullets)
        lengths = [len(b) for b in self.bullets]
        total_length = sum(lengths)
        avg_length = total_length / count if count > 0 else 0

        # Analyze each bullet
        bullet_details = []
        for idx, bullet in enumerate(self.bullets):
            bullet_details.append({
                'index': idx + 1,
                'text': bullet,
                'length': len(bullet),
                'starts_with_capital': bullet[0].isupper() if bullet else False,
                'has_colon': ':' in bullet,
                'has_semicolon': ';' in bullet,
            })

        # Check for issues
        issues = []
        if count < 3:
            issues.append(f'Only {count} bullet points (recommend 5+)')
        elif count > 10:
            issues.append(f'Too many bullet points ({count}), may overwhelm customers')

        if avg_length < 50:
            issues.append('Bullets are very short on average')
        elif avg_length > 200:
            issues.append('Bullets are very long on average')

        # Check if first bullet leads with benefit
        if self.bullets and len(self.bullets[0]) > 10:
            first_bullet_lower = self.bullets[0][:50].lower()
            benefit_keywords = ['rapid', 'fast', 'effective', 'powerful', 'premium', 'ultimate',
                              'enhanced', 'advanced', 'scientifically', 'clinically']
            has_benefit_opening = any(kw in first_bullet_lower for kw in benefit_keywords)
        else:
            has_benefit_opening = False

        return {
            'count': count,
            'total_length': total_length,
            'avg_length': round(avg_length, 1),
            'max_length': max(lengths) if lengths else 0,
            'min_length': min(lengths) if lengths else 0,
            'bullet_details': bullet_details,
            'has_benefit_opening': has_benefit_opening,
            'issues': issues if issues else [],
        }

    def analyze_description(self) -> Dict:
        """Analyze product description"""
        if not self.description:
            return {
                'length': 0,
                'word_count': 0,
                'sentence_count': 0,
                'issues': ['No description found']
            }

        length = len(self.description)
        words = self.description.split()
        word_count = len(words)

        # Count sentences (rough)
        sentences = re.split(r'[.!?]+', self.description)
        sentence_count = len([s for s in sentences if s.strip()])

        # Check for issues
        issues = []
        if length < 100:
            issues.append('Description very short (< 100 chars)')
        elif length < 150:
            issues.append('Description could be more detailed')

        if sentence_count < 2:
            issues.append('Description has very few sentences')

        return {
            'text': self.description,
            'length': length,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'issues': issues if issues else [],
        }

    def analyze_keywords(self) -> Dict:
        """Extract and analyze keywords from all content"""
        # Combine all text
        all_text = f"{self.title} {' '.join(self.bullets)} {self.description}"
        all_text_lower = all_text.lower()

        # Extract words (remove punctuation, numbers)
        words = re.findall(r'\b[a-z]{3,}\b', all_text_lower)

        # Common stop words
        stop_words = {'the', 'and', 'for', 'with', 'this', 'that', 'from', 'are', 'you',
                     'your', 'all', 'can', 'our', 'has', 'have', 'will', 'not', 'but'}

        # Filter stopwords
        filtered_words = [w for w in words if w not in stop_words]

        # Count frequencies
        word_freq = Counter(filtered_words)
        top_keywords = word_freq.most_common(15)

        # Category-specific keywords for electrolyte products
        category_keywords = {
            'electrolyte': all_text_lower.count('electrolyte'),
            'hydration': all_text_lower.count('hydration'),
            'powder': all_text_lower.count('powder'),
            'sugar': all_text_lower.count('sugar'),
            'keto': all_text_lower.count('keto'),
            'rapid': all_text_lower.count('rapid'),
            'serving': all_text_lower.count('serving'),
            'vitamin': all_text_lower.count('vitamin'),
        }

        return {
            'top_keywords': [{'word': word, 'count': count} for word, count in top_keywords],
            'category_keywords': category_keywords,
            'total_unique_words': len(word_freq),
        }

    def get_ranking_metrics(self) -> Dict:
        """Get ranking information"""
        return {
            'avg_rank_search': self.avg_rank_search,
            'avg_rank_category': self.avg_rank_category,
            'min_rank_search': self.min_rank_search,
            'min_rank_category': self.min_rank_category,
        }

    def calculate_completeness(self) -> Dict:
        """Calculate content completeness score (0-100)"""
        score = 0
        max_score = 100
        details = []

        # Title (30 points)
        if self.title:
            title_len = len(self.title)
            if 40 <= title_len <= 80:
                score += 30
                details.append('Title length optimal')
            elif 30 <= title_len < 40 or 80 < title_len <= 100:
                score += 20
                details.append('Title length acceptable')
            else:
                score += 10
                details.append('Title length needs improvement')
        else:
            details.append('Title missing')

        # Bullets (30 points)
        bullet_count = len(self.bullets)
        if bullet_count >= 5:
            score += 30
            details.append('Good bullet count (5+)')
        elif bullet_count >= 3:
            score += 20
            details.append('Acceptable bullet count (3-4)')
        elif bullet_count > 0:
            score += 10
            details.append('Too few bullets')
        else:
            details.append('No bullets')

        # Description (25 points)
        if self.description:
            desc_len = len(self.description)
            if desc_len >= 150:
                score += 25
                details.append('Description well-detailed')
            elif desc_len >= 100:
                score += 15
                details.append('Description adequate')
            else:
                score += 5
                details.append('Description too short')
        else:
            details.append('Description missing')

        # Keywords (15 points)
        keywords_analysis = self.analyze_keywords()
        unique_words = keywords_analysis['total_unique_words']
        if unique_words >= 40:
            score += 15
            details.append('Rich keyword diversity')
        elif unique_words >= 25:
            score += 10
            details.append('Adequate keyword diversity')
        else:
            score += 5
            details.append('Limited keyword diversity')

        return {
            'score': min(score, max_score),
            'max_score': max_score,
            'percentage': round((score / max_score) * 100, 1),
            'details': details,
        }

    def _analyze_capitalization(self, text: str) -> str:
        """Analyze capitalization pattern"""
        if not text:
            return 'empty'

        if text.isupper():
            return 'all_caps'
        elif text.islower():
            return 'all_lowercase'

        words = text.split()
        if not words:
            return 'empty'

        capitalized = sum(1 for w in words if w and w[0].isupper())
        cap_ratio = capitalized / len(words)

        if cap_ratio >= 0.8:
            return 'title_case'
        elif cap_ratio >= 0.5:
            return 'mixed_case'
        else:
            return 'mostly_lowercase'


def test_analyzer():
    """Test the analyzer"""
    # Sample SKU data
    test_sku = {
        'product_id': 'B0BGR4FTZS',
        'title': 'Gatorlyte Powder Orange, 16.9oz (Pack of 6)',
        'bullet_points': [
            'Includes 6 Single Serve Powder Sticks of Gatorade Gatorlyte Rapid Rehydration Powder',
            'Same great product as Gatorlyte Ready to Drink, but in convenient powder form.',
            'Scientifically formulated for rapid rehydration',
            'Specialized blend of 5 electrolytes',
            'Made with no artificial sweeteners or flavors',
            'Lower Sugar: Made with 60% lower sugar than leading sports drink',
            '45 calories per packet'
        ],
        'description_filled': 'Gatorlyte provides athletes with rapid rehydration and contains the following: 5-electrolyte blend, Lower sugar, & No artificial sweeteners or flavors.',
        'retailer_brand_name': 'Gatorlyte',
        'retailer_category_node': 'Health & Household › Diet & Sports Nutrition › Sports Nutrition › Electrolyte Replacements',
        'avg_rank_search': 42,
        'avg_rank_category': 42,
    }

    analyzer = SKUContentAnalyzer(test_sku)
    analysis = analyzer.analyze()

    print("=" * 60)
    print(f"SKU Analysis: {analysis['product_id']}")
    print("=" * 60)

    print(f"\n📝 TITLE:")
    print(f"  Text: {analysis['title_metrics']['text']}")
    print(f"  Length: {analysis['title_metrics']['length']} chars")
    print(f"  Words: {analysis['title_metrics']['word_count']}")
    print(f"  Issues: {analysis['title_metrics']['issues']}")

    print(f"\n📋 BULLETS:")
    print(f"  Count: {analysis['bullet_metrics']['count']}")
    print(f"  Avg Length: {analysis['bullet_metrics']['avg_length']} chars")
    print(f"  Issues: {analysis['bullet_metrics']['issues']}")

    print(f"\n📄 DESCRIPTION:")
    print(f"  Length: {analysis['description_metrics']['length']} chars")
    print(f"  Words: {analysis['description_metrics']['word_count']}")
    print(f"  Issues: {analysis['description_metrics']['issues']}")

    print(f"\n🔑 TOP KEYWORDS:")
    for kw in analysis['keyword_analysis']['top_keywords'][:5]:
        print(f"  {kw['word']}: {kw['count']} times")

    print(f"\n✅ COMPLETENESS:")
    print(f"  Score: {analysis['content_completeness']['score']}/{analysis['content_completeness']['max_score']}")
    print(f"  Percentage: {analysis['content_completeness']['percentage']}%")


if __name__ == "__main__":
    test_analyzer()
