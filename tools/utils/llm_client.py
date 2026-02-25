"""
LLM Client - OpenAI GPT-4 wrapper for recommendation generation
"""

import os
import json
from typing import Dict, List, Optional, Tuple
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMClient:
    """OpenAI GPT-4 client wrapper"""

    def __init__(self, model: str = "gpt-4o", temperature: float = 0.7, max_retries: int = 2):
        """
        Initialize LLM client

        Args:
            model: OpenAI model to use (default: gpt-4o for production)
            temperature: Sampling temperature (0-1)
            max_retries: Number of retries on API failure
        """
        self.model = model
        self.temperature = temperature
        self.max_retries = max_retries

        # Initialize OpenAI client
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.client = OpenAI(api_key=api_key)
        self.total_tokens_used = 0

    def generate_recommendations(
        self,
        prompt: str,
        response_format: str = "json_object"
    ) -> Dict:
        """
        Generate recommendations using GPT-4

        Args:
            prompt: Formatted prompt string
            response_format: Response format ("json_object" or "text")

        Returns:
            Dictionary containing recommendations or error

        Raises:
            Exception if API call fails after retries
        """
        for attempt in range(self.max_retries + 1):
            try:
                # Call OpenAI API
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an Amazon listing optimization expert specializing in content analysis and recommendations. You provide specific, actionable suggestions based on competitor insights and Amazon guidelines."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=self.temperature,
                    response_format={"type": response_format} if response_format == "json_object" else None,
                )

                # Track token usage
                self.total_tokens_used += response.usage.total_tokens

                # Extract response
                content = response.choices[0].message.content

                # Parse JSON if expected
                if response_format == "json_object":
                    try:
                        result = json.loads(content)
                        return {
                            'success': True,
                            'recommendations': result.get('recommendations', []),
                            'tokens_used': response.usage.total_tokens,
                            'model': self.model,
                        }
                    except json.JSONDecodeError as e:
                        return {
                            'success': False,
                            'error': f"JSON parsing error: {str(e)}",
                            'raw_response': content,
                        }
                else:
                    return {
                        'success': True,
                        'content': content,
                        'tokens_used': response.usage.total_tokens,
                        'model': self.model,
                    }

            except Exception as e:
                error_msg = str(e)
                print(f"⚠️  API call failed (attempt {attempt + 1}/{self.max_retries + 1}): {error_msg}")

                if attempt == self.max_retries:
                    # Final attempt failed
                    return {
                        'success': False,
                        'error': f"API call failed after {self.max_retries + 1} attempts: {error_msg}",
                    }

                # Wait before retry (simple exponential backoff)
                import time
                time.sleep(2 ** attempt)

        # Should not reach here
        return {
            'success': False,
            'error': "Unexpected error in LLM client",
        }

    def validate_recommendations(self, recommendations: List[Dict]) -> Tuple[bool, List[str]]:
        """
        Validate recommendation structure

        Args:
            recommendations: List of recommendation dictionaries

        Returns:
            Tuple of (is_valid, list of issues)
        """
        issues = []

        if not recommendations:
            return False, ["No recommendations provided"]

        if not isinstance(recommendations, list):
            return False, ["Recommendations must be a list"]

        required_fields = ['priority', 'impact', 'category', 'current', 'suggested',
                         'rationale', 'competitor_example', 'guideline_citation']

        for idx, rec in enumerate(recommendations):
            if not isinstance(rec, dict):
                issues.append(f"Recommendation {idx + 1} is not a dictionary")
                continue

            # Check required fields
            missing = [f for f in required_fields if f not in rec]
            if missing:
                issues.append(f"Recommendation {idx + 1} missing fields: {missing}")

            # Validate priority and impact values
            if 'priority' in rec and rec['priority'] not in ['high', 'medium', 'low']:
                issues.append(f"Recommendation {idx + 1} has invalid priority: {rec['priority']}")

            if 'impact' in rec and rec['impact'] not in ['high', 'medium', 'low']:
                issues.append(f"Recommendation {idx + 1} has invalid impact: {rec['impact']}")

            if 'category' in rec and rec['category'] not in ['title', 'bullets', 'description']:
                issues.append(f"Recommendation {idx + 1} has invalid category: {rec['category']}")

            # Check competitor_example structure
            if 'competitor_example' in rec and isinstance(rec['competitor_example'], dict):
                comp_ex = rec['competitor_example']
                comp_required = ['sku', 'brand', 'excerpt']
                comp_missing = [f for f in comp_required if f not in comp_ex]
                if comp_missing:
                    issues.append(f"Recommendation {idx + 1} competitor_example missing: {comp_missing}")

        is_valid = len(issues) == 0
        return is_valid, issues

    def get_token_usage(self) -> Dict:
        """Get total token usage statistics"""
        return {
            'total_tokens': self.total_tokens_used,
            'model': self.model,
            'estimated_cost_usd': self._estimate_cost(self.total_tokens_used),
        }

    def _estimate_cost(self, tokens: int) -> float:
        """
        Estimate cost in USD based on token usage

        Args:
            tokens: Total tokens used

        Returns:
            Estimated cost in USD
        """
        # Pricing (as of Jan 2026 - approximate)
        pricing = {
            'gpt-4o': 0.005 / 1000,  # $0.005 per 1K tokens (average of input/output)
            'gpt-4o-mini': 0.0002 / 1000,  # $0.0002 per 1K tokens
            'gpt-4': 0.03 / 1000,  # $0.03 per 1K tokens
        }

        rate = pricing.get(self.model, 0.005 / 1000)
        return round(tokens * rate, 4)


def test_llm_client():
    """Test the LLM client"""
    try:
        client = LLMClient(model="gpt-4o-mini")  # Use mini for testing
        print("✅ LLM Client initialized successfully")

        # Simple test prompt
        test_prompt = """
        Generate 2 recommendations to improve this product title:
        "Gatorlyte Powder Orange, 16.9oz (Pack of 6)"

        Return in JSON format:
        {
          "recommendations": [
            {
              "priority": "high",
              "impact": "high",
              "category": "title",
              "current": "Gatorlyte Powder Orange, 16.9oz (Pack of 6)",
              "suggested": "improved version",
              "rationale": "explanation",
              "competitor_example": {
                "sku": "B0XXX",
                "brand": "Brand",
                "excerpt": "example"
              },
              "guideline_citation": "reference",
              "compliance_status": "compliant"
            }
          ]
        }
        """

        print("\n🔄 Testing API call...")
        result = client.generate_recommendations(test_prompt)

        if result['success']:
            print(f"✅ API call successful")
            print(f"   Tokens used: {result['tokens_used']}")
            print(f"   Recommendations: {len(result.get('recommendations', []))}")

            # Validate
            is_valid, issues = client.validate_recommendations(result.get('recommendations', []))
            if is_valid:
                print("✅ Recommendations structure valid")
            else:
                print(f"⚠️  Validation issues: {issues}")
        else:
            print(f"❌ API call failed: {result.get('error')}")

        # Print usage
        usage = client.get_token_usage()
        print(f"\n📊 Token Usage:")
        print(f"   Total: {usage['total_tokens']}")
        print(f"   Estimated cost: ${usage['estimated_cost_usd']}")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    test_llm_client()
