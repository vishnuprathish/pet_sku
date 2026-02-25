"""
Universal Amazon Content Guidelines
Extracted from Amazon Pet Supplies Style Guide (Universal Principles)
Applicable across all product categories
"""

import re
from typing import Dict, List, Callable

# Prohibited terms and patterns
PROHIBITED_PROMOTIONAL_TERMS = [
    r'\bsale\b',
    r'\bfree shipping\b',
    r'\bfree delivery\b',
    r'\bdiscount\b',
    r'\blimited time\b',
    r'\bhurry\b',
    r'\btop seller\b',
    r'\bbest seller\b',
    r'\bhot item\b',
    r'\bmust buy\b',
    r'\bgreat deal\b',
]

PROHIBITED_SPECIAL_CHARS = r'[!*$?]'

# URL and email patterns
URL_PATTERN = r'https?://\S+|www\.\S+'
EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

# Articles, conjunctions, prepositions that shouldn't be capitalized (unless first word)
LOWERCASE_EXCEPTIONS = {'a', 'an', 'the', 'and', 'or', 'for', 'in', 'on', 'with', 'at', 'by', 'to'}


class ComplianceRule:
    """Structure for a compliance rule"""
    def __init__(
        self,
        rule_id: str,
        category: str,
        description: str,
        check_function: Callable,
        violation_message: str,
        guideline_reference: str,
        severity: str = "medium"
    ):
        self.rule_id = rule_id
        self.category = category
        self.description = description
        self.check_function = check_function
        self.violation_message = violation_message
        self.guideline_reference = guideline_reference
        self.severity = severity

    def validate(self, text: str) -> bool:
        """Returns True if passes, False if violates"""
        return self.check_function(text)


def check_no_all_caps(text: str) -> bool:
    """Check if text is not in ALL CAPS"""
    if not text or len(text) < 3:
        return True
    # Allow acronyms and short words, but not entire sentences in caps
    words = text.split()
    caps_words = [w for w in words if w.isupper() and len(w) > 2]
    return len(caps_words) < len(words) * 0.7  # Less than 70% caps


def check_no_promotional_language(text: str) -> bool:
    """Check for promotional phrases"""
    text_lower = text.lower()
    for pattern in PROHIBITED_PROMOTIONAL_TERMS:
        if re.search(pattern, text_lower):
            return False
    return True


def check_no_special_chars(text: str) -> bool:
    """Check for prohibited special characters"""
    return not re.search(PROHIBITED_SPECIAL_CHARS, text)


def check_no_seller_info(text: str) -> bool:
    """Check for URLs, emails, or seller contact info"""
    if re.search(URL_PATTERN, text, re.IGNORECASE):
        return False
    if re.search(EMAIL_PATTERN, text):
        return False
    # Check for common seller phrases
    seller_patterns = [
        r'\bvisit our website\b',
        r'\bcontact us\b',
        r'\bcall us\b',
        r'\bemail us\b',
    ]
    text_lower = text.lower()
    for pattern in seller_patterns:
        if re.search(pattern, text_lower):
            return False
    return True


def check_proper_capitalization(text: str) -> bool:
    """Check for proper title case (with exceptions)"""
    if not text:
        return True
    words = text.split()
    if len(words) == 0:
        return True

    # First word should be capitalized
    if words[0] and words[0][0].islower():
        return False

    # Check for excessive lowercase (suggesting improper formatting)
    capitalized_count = sum(1 for w in words if w and w[0].isupper())
    if capitalized_count < len(words) * 0.4:  # Less than 40% capitalized
        return False

    return True


def check_numerals_not_words(text: str) -> bool:
    """Check if numbers are written as numerals (2) not words (two)"""
    # This is a soft check - looking for common number words
    number_words = r'\b(one|two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred|thousand)\b'
    # Allow some context where words are okay (like "one size fits all")
    matches = re.findall(number_words, text.lower())
    return len(matches) <= 1  # Allow one occurrence


# TITLE RULES
TITLE_RULES = [
    ComplianceRule(
        rule_id="title_no_all_caps",
        category="title",
        description="Title should not be in ALL CAPS",
        check_function=check_no_all_caps,
        violation_message="Title contains excessive ALL CAPS text",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Do not use ALL CAPS'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="title_no_promotional",
        category="title",
        description="No promotional language in title",
        check_function=check_no_promotional_language,
        violation_message="Title contains promotional language (sale, free shipping, etc.)",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Do not include promotional messages'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="title_no_special_chars",
        category="title",
        description="No special characters (!*$?) in title",
        check_function=check_no_special_chars,
        violation_message="Title contains prohibited special characters",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Do not include symbols'",
        severity="medium"
    ),
    ComplianceRule(
        rule_id="title_no_seller_info",
        category="title",
        description="No seller information in title",
        check_function=check_no_seller_info,
        violation_message="Title contains seller information (URL, email, or contact info)",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Do not include seller information'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="title_proper_caps",
        category="title",
        description="Proper capitalization (title case)",
        check_function=check_proper_capitalization,
        violation_message="Title has improper capitalization",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Capitalise the first letter of each word'",
        severity="low"
    ),
    ComplianceRule(
        rule_id="title_use_numerals",
        category="title",
        description="Use numerals (2) instead of words (two)",
        check_function=check_numerals_not_words,
        violation_message="Title uses number words instead of numerals",
        guideline_reference="Universal Guidelines, Page 2: Product Title - 'Use numerals (2 instead of two)'",
        severity="low"
    ),
]

# BULLET POINT RULES
BULLET_RULES = [
    ComplianceRule(
        rule_id="bullet_no_promotional",
        category="bullets",
        description="No promotional language in bullets",
        check_function=check_no_promotional_language,
        violation_message="Bullet point contains promotional language",
        guideline_reference="Universal Guidelines, Page 5: Key Product Features - 'Do not include promotional and pricing information'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="bullet_no_seller_info",
        category="bullets",
        description="No seller/company information in bullets",
        check_function=check_no_seller_info,
        violation_message="Bullet point contains seller or company information",
        guideline_reference="Universal Guidelines, Page 5: Key Product Features - 'Do not include delivery or company information'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="bullet_proper_caps",
        category="bullets",
        description="Bullets should start with capital letter",
        check_function=lambda text: text and text[0].isupper(),
        violation_message="Bullet point does not start with capital letter",
        guideline_reference="Universal Guidelines, Page 5: Key Product Features - 'Begin each bullet point with a capital letter'",
        severity="low"
    ),
    ComplianceRule(
        rule_id="bullet_use_numerals",
        category="bullets",
        description="Use numerals instead of number words",
        check_function=check_numerals_not_words,
        violation_message="Bullet uses number words instead of numerals",
        guideline_reference="Universal Guidelines, Page 5: Tips to improve readability - 'Write all numbers as numerals'",
        severity="low"
    ),
]

# DESCRIPTION RULES
DESCRIPTION_RULES = [
    ComplianceRule(
        rule_id="desc_no_all_caps",
        category="description",
        description="Description should not be in ALL CAPS",
        check_function=check_no_all_caps,
        violation_message="Description contains excessive ALL CAPS text",
        guideline_reference="Universal Guidelines, Page 6: Product Descriptions - 'Do not write in capitals'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="desc_no_promotional",
        category="description",
        description="No promotional language in description",
        check_function=check_no_promotional_language,
        violation_message="Description contains promotional language",
        guideline_reference="Universal Guidelines, Page 6: Product Descriptions - 'Do not include promotional language'",
        severity="high"
    ),
    ComplianceRule(
        rule_id="desc_no_seller_info",
        category="description",
        description="No seller information in description",
        check_function=check_no_seller_info,
        violation_message="Description contains seller information",
        guideline_reference="Universal Guidelines, Page 6: Product Descriptions - 'Do not include your seller name, e-mail address, website URL'",
        severity="high"
    ),
]

# ALL RULES COMBINED
ALL_RULES = TITLE_RULES + BULLET_RULES + DESCRIPTION_RULES


def get_rules_by_category(category: str) -> List[ComplianceRule]:
    """Get all rules for a specific category"""
    category_map = {
        'title': TITLE_RULES,
        'bullets': BULLET_RULES,
        'description': DESCRIPTION_RULES,
    }
    return category_map.get(category, [])


def get_all_rules() -> List[ComplianceRule]:
    """Get all compliance rules"""
    return ALL_RULES


# GUIDELINE SUMMARY (for LLM prompts)
GUIDELINES_SUMMARY = """
UNIVERSAL AMAZON CONTENT GUIDELINES:

**Title Guidelines:**
- Capitalize first letter of each word (except: a, an, the, and, or, for, in, on, with, etc.)
- Use numerals (2 instead of two)
- Include: [Brand] + [Product Type] + [Style] + [Quantity/Size]
- NO promotional messaging ("sale", "free shipping")
- NO seller information or company URLs
- NO special characters (! * $ ?)
- NO subjective commentary ("Hot Item", "Best Seller")
- NO ALL CAPS
- Standard text only (no ®, ©, ™)

**Bullet Point Guidelines:**
- Highlight 5 key features customers should consider
- Begin each with capital letter
- Sentence fragments (no ending punctuation)
- Specific, not vague - include dimensions, materials, benefits
- NO promotional/pricing information
- NO delivery or company information
- NO hyphens, symbols, periods, exclamation points in middle
- Write numbers as numerals
- Separate multiple phrases with semicolons

**Description Guidelines:**
- Describe major product features and list size, used-for, style
- Include accurate dimensions, care instructions, warranty
- Use correct grammar and complete sentences
- Truthful and substantiated claims
- NO seller name, email, website URLs, company info
- NO promotional language ("sale", "free shipping")
- NO ALL CAPS (use sentence case)
- Focus ONLY on product, not seller

**Prohibited Universally:**
- Promotional text (sale, free, discount, limited time)
- Seller/company information (names, websites, contact info)
- ALL CAPS text
- Special characters/symbols
- Subjective claims without substantiation
- Misleading or false information
"""

if __name__ == "__main__":
    # Test the rules
    test_title = "AMAZING PRODUCT - FREE SHIPPING!!!"
    print("Testing title:", test_title)
    for rule in TITLE_RULES:
        passes = rule.validate(test_title)
        if not passes:
            print(f"❌ {rule.rule_id}: {rule.violation_message}")

    test_title_good = "Gatorlyte Rapid Rehydration Powder Orange 16.9oz (6-Pack)"
    print("\nTesting good title:", test_title_good)
    for rule in TITLE_RULES:
        passes = rule.validate(test_title_good)
        if not passes:
            print(f"❌ {rule.rule_id}: {rule.violation_message}")
        else:
            print(f"✅ {rule.rule_id}: Passes")
