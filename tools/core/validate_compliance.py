"""
Compliance Validator - Check content against Amazon universal guidelines
"""

from typing import Dict, List
from tools.utils.guidelines import get_rules_by_category, get_all_rules


class ComplianceValidator:
    """Validate SKU content against Amazon universal guidelines"""

    def __init__(self, sku_data: Dict):
        """
        Initialize validator with SKU data

        Args:
            sku_data: Dictionary containing SKU information
        """
        self.sku_data = sku_data
        self.product_id = sku_data.get('product_id', '')
        self.title = sku_data.get('title', '')
        self.bullets = sku_data.get('bullet_points', [])
        self.description = sku_data.get('description_filled', '')

        # Ensure bullets is a list
        if not isinstance(self.bullets, list):
            self.bullets = []

    def validate_all(self) -> Dict:
        """
        Run complete compliance validation

        Returns:
            Dictionary containing validation results
        """
        title_results = self.validate_title()
        bullet_results = self.validate_bullets()
        description_results = self.validate_description()

        # Aggregate violations
        all_violations = (
            title_results['violations'] +
            bullet_results['violations'] +
            description_results['violations']
        )

        # Count by severity
        severity_counts = {
            'high': sum(1 for v in all_violations if v['severity'] == 'high'),
            'medium': sum(1 for v in all_violations if v['severity'] == 'medium'),
            'low': sum(1 for v in all_violations if v['severity'] == 'low'),
        }

        # Overall compliance status
        compliance_status = self._calculate_compliance_status(severity_counts)

        return {
            'product_id': self.product_id,
            'compliance_status': compliance_status,
            'total_violations': len(all_violations),
            'severity_counts': severity_counts,
            'title_validation': title_results,
            'bullets_validation': bullet_results,
            'description_validation': description_results,
            'summary': self._generate_summary(all_violations, severity_counts),
        }

    def validate_title(self) -> Dict:
        """Validate title against title rules"""
        if not self.title:
            return {
                'field': 'title',
                'text': '',
                'passes': False,
                'violations': [{
                    'rule_id': 'title_missing',
                    'field': 'title',
                    'violation': 'Title is empty or missing',
                    'guideline_ref': 'Universal Guidelines - Title is required',
                    'severity': 'high',
                }],
                'passed_rules': [],
            }

        violations = []
        passed_rules = []

        # Check against all title rules
        title_rules = get_rules_by_category('title')

        for rule in title_rules:
            passes = rule.validate(self.title)
            if not passes:
                violations.append({
                    'rule_id': rule.rule_id,
                    'field': 'title',
                    'violation': rule.violation_message,
                    'guideline_ref': rule.guideline_reference,
                    'severity': rule.severity,
                })
            else:
                passed_rules.append(rule.rule_id)

        return {
            'field': 'title',
            'text': self.title,
            'passes': len(violations) == 0,
            'violations': violations,
            'passed_rules': passed_rules,
        }

    def validate_bullets(self) -> Dict:
        """Validate bullet points against bullet rules"""
        if not self.bullets:
            return {
                'field': 'bullets',
                'bullet_count': 0,
                'passes': False,
                'violations': [{
                    'rule_id': 'bullets_missing',
                    'field': 'bullets',
                    'violation': 'No bullet points found',
                    'guideline_ref': 'Universal Guidelines - Bullet points recommended',
                    'severity': 'medium',
                }],
                'passed_rules': [],
                'bullet_details': [],
            }

        bullet_rules = get_rules_by_category('bullets')
        all_violations = []
        passed_rules_count = {rule.rule_id: 0 for rule in bullet_rules}

        # Validate each bullet
        bullet_details = []
        for idx, bullet in enumerate(self.bullets):
            bullet_violations = []

            for rule in bullet_rules:
                passes = rule.validate(bullet)
                if not passes:
                    bullet_violations.append({
                        'rule_id': rule.rule_id,
                        'field': 'bullets',
                        'bullet_index': idx + 1,
                        'violation': f"Bullet #{idx + 1}: {rule.violation_message}",
                        'guideline_ref': rule.guideline_reference,
                        'severity': rule.severity,
                    })
                else:
                    passed_rules_count[rule.rule_id] += 1

            bullet_details.append({
                'index': idx + 1,
                'text': bullet,
                'violations': bullet_violations,
                'passes': len(bullet_violations) == 0,
            })

            all_violations.extend(bullet_violations)

        # Determine which rules passed for all bullets
        passed_rules = [
            rule_id for rule_id, count in passed_rules_count.items()
            if count == len(self.bullets)
        ]

        return {
            'field': 'bullets',
            'bullet_count': len(self.bullets),
            'passes': len(all_violations) == 0,
            'violations': all_violations,
            'passed_rules': passed_rules,
            'bullet_details': bullet_details,
        }

    def validate_description(self) -> Dict:
        """Validate description against description rules"""
        if not self.description:
            return {
                'field': 'description',
                'text': '',
                'passes': False,
                'violations': [{
                    'rule_id': 'description_missing',
                    'field': 'description',
                    'violation': 'Description is empty or missing',
                    'guideline_ref': 'Universal Guidelines - Description recommended',
                    'severity': 'medium',
                }],
                'passed_rules': [],
            }

        violations = []
        passed_rules = []

        # Check against all description rules
        desc_rules = get_rules_by_category('description')

        for rule in desc_rules:
            passes = rule.validate(self.description)
            if not passes:
                violations.append({
                    'rule_id': rule.rule_id,
                    'field': 'description',
                    'violation': rule.violation_message,
                    'guideline_ref': rule.guideline_reference,
                    'severity': rule.severity,
                })
            else:
                passed_rules.append(rule.rule_id)

        return {
            'field': 'description',
            'text': self.description,
            'passes': len(violations) == 0,
            'violations': violations,
            'passed_rules': passed_rules,
        }

    def _calculate_compliance_status(self, severity_counts: Dict) -> str:
        """
        Calculate overall compliance status

        Args:
            severity_counts: Dictionary with counts by severity

        Returns:
            Status string: 'compliant', 'minor_issues', 'needs_attention', 'non_compliant'
        """
        if severity_counts['high'] >= 3:
            return 'non_compliant'
        elif severity_counts['high'] >= 1:
            return 'needs_attention'
        elif severity_counts['medium'] >= 2 or severity_counts['low'] >= 5:
            return 'minor_issues'
        else:
            return 'compliant'

    def _generate_summary(self, all_violations: List[Dict], severity_counts: Dict) -> Dict:
        """Generate a human-readable summary"""
        if not all_violations:
            return {
                'status': '✅ Fully Compliant',
                'message': 'All content passes Amazon universal guidelines',
                'action_required': False,
            }

        # Group by severity
        high_violations = [v for v in all_violations if v['severity'] == 'high']
        medium_violations = [v for v in all_violations if v['severity'] == 'medium']
        low_violations = [v for v in all_violations if v['severity'] == 'low']

        # Generate message
        if high_violations:
            status = '❌ Non-Compliant'
            message = f"Found {len(high_violations)} high-severity violations that must be fixed"
            action_required = True
        elif medium_violations:
            status = '⚠️  Needs Attention'
            message = f"Found {len(medium_violations)} medium-severity issues to address"
            action_required = True
        elif low_violations:
            status = '⚠️  Minor Issues'
            message = f"Found {len(low_violations)} low-severity optimizations"
            action_required = False
        else:
            status = '✅ Compliant'
            message = 'All content passes guidelines'
            action_required = False

        # Priority violations to fix
        priority_fixes = []
        if high_violations:
            priority_fixes = high_violations[:3]  # Top 3 high-priority
        elif medium_violations:
            priority_fixes = medium_violations[:3]
        else:
            priority_fixes = low_violations[:3]  # Top 3 low-priority if no high/medium

        return {
            'status': status,
            'message': message,
            'action_required': action_required,
            'priority_fixes': priority_fixes,
        }

    def get_violations_by_field(self, field: str) -> List[Dict]:
        """Get all violations for a specific field"""
        validation = self.validate_all()

        field_map = {
            'title': 'title_validation',
            'bullets': 'bullets_validation',
            'description': 'description_validation',
        }

        field_key = field_map.get(field)
        if not field_key:
            return []

        return validation[field_key]['violations']

    def get_violations_by_severity(self, severity: str) -> List[Dict]:
        """Get all violations of a specific severity"""
        validation = self.validate_all()
        all_violations = (
            validation['title_validation']['violations'] +
            validation['bullets_validation']['violations'] +
            validation['description_validation']['violations']
        )

        return [v for v in all_violations if v['severity'] == severity]


def test_validator():
    """Test the validator"""
    # Test with compliant SKU
    compliant_sku = {
        'product_id': 'TEST001',
        'title': 'Gatorlyte Rapid Rehydration Powder Orange 16.9oz (6-Pack)',
        'bullet_points': [
            'Includes 6 Single-Serve Powder Sticks for convenient hydration',
            'Scientifically formulated with 5 electrolytes for rapid rehydration',
            'Made with no artificial sweeteners or flavors',
            'Lower sugar formula with 60 percent less than leading sports drinks',
            '45 calories per packet for effective energy replenishment',
        ],
        'description_filled': 'Gatorlyte provides athletes with rapid rehydration through a specialized blend of 5 electrolytes. Lower sugar formula and no artificial sweeteners make it ideal for health-conscious athletes.',
    }

    # Test with non-compliant SKU
    non_compliant_sku = {
        'product_id': 'TEST002',
        'title': 'AMAZING PRODUCT - FREE SHIPPING!!! BEST SELLER',
        'bullet_points': [
            'check out our website for more products!!!',
            'HURRY SALE ENDING SOON',
        ],
        'description_filled': 'GREAT PRODUCT MUST BUY!!! Visit www.example.com for deals',
    }

    print("=" * 70)
    print("TESTING COMPLIANT SKU")
    print("=" * 70)
    validator1 = ComplianceValidator(compliant_sku)
    result1 = validator1.validate_all()
    print(f"\nCompliance Status: {result1['summary']['status']}")
    print(f"Total Violations: {result1['total_violations']}")
    print(f"Message: {result1['summary']['message']}")

    print("\n" + "=" * 70)
    print("TESTING NON-COMPLIANT SKU")
    print("=" * 70)
    validator2 = ComplianceValidator(non_compliant_sku)
    result2 = validator2.validate_all()
    print(f"\nCompliance Status: {result2['summary']['status']}")
    print(f"Total Violations: {result2['total_violations']}")
    print(f"Severity Breakdown: {result2['severity_counts']}")
    print(f"\nTop Violations:")
    for v in result2['summary']['priority_fixes']:
        print(f"  ❌ [{v['severity'].upper()}] {v['violation']}")
        print(f"     Ref: {v['guideline_ref']}")


if __name__ == "__main__":
    test_validator()
