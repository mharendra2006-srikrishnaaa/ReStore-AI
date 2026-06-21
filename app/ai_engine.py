"""
ReStore AI Engine
Calls Roboflow and returns its output AS-IS. No alteration.
Includes quality grade mapping and predictive return prevention.
"""

import os
import json
import logging

logger = logging.getLogger(__name__)

ROBOFLOW_API_KEY = os.environ.get("ROBOFLOW_API_KEY", "oSKrqVSL4xdHdlufXvpE")
ROBOFLOW_API_URL = "https://serverless.roboflow.com"
ROBOFLOW_WORKSPACE = "harendras-workspace-qak91"
ROBOFLOW_WORKFLOW_ID = "detect-and-classify"


# ---------------------------------------------------------------------------
# Quality Grade Mapping
# ---------------------------------------------------------------------------

def map_quality_grade(condition_score: float) -> str:
    """Maps condition_score (0-100) to letter grade A-F."""
    if condition_score >= 90:
        return 'A'
    elif condition_score >= 75:
        return 'B'
    elif condition_score >= 55:
        return 'C'
    elif condition_score >= 35:
        return 'D'
    else:
        return 'F'


# ---------------------------------------------------------------------------
# Predictive Return Prevention
# ---------------------------------------------------------------------------

def predict_return_risk(product_data: dict) -> dict:
    """
    Calculates return risk score based on product factors.
    Returns risk_score (0-100), risk_level, and risk_factors breakdown.
    """
    factors = []
    score = 0.0

    # Factor 1: Condition score (lower = higher risk)
    condition = product_data.get('condition_score', 50)
    if condition < 40:
        score += 30
        factors.append({'factor': 'Low condition score', 'impact': 'high', 'detail': f'Score {condition}/100'})
    elif condition < 60:
        score += 15
        factors.append({'factor': 'Moderate condition', 'impact': 'medium', 'detail': f'Score {condition}/100'})
    else:
        factors.append({'factor': 'Good condition', 'impact': 'low', 'detail': f'Score {condition}/100'})

    # Factor 2: Price mismatch (original vs listing price)
    original_price = product_data.get('original_price', 0)
    listing_price = product_data.get('listing_price', original_price)
    if original_price > 0 and listing_price > 0:
        price_ratio = listing_price / original_price
        if price_ratio > 0.8:
            score += 20
            factors.append({'factor': 'High price relative to original', 'impact': 'high',
                           'detail': f'{int(price_ratio*100)}% of original'})
        elif price_ratio > 0.5:
            score += 10
            factors.append({'factor': 'Moderate pricing', 'impact': 'medium',
                           'detail': f'{int(price_ratio*100)}% of original'})

    # Factor 3: Category risk (electronics/clothing higher return rates)
    category = product_data.get('category', '').lower()
    high_risk_categories = ['electronics', 'clothing', 'beauty']
    medium_risk_categories = ['furniture', 'sports', 'toys']
    if category in high_risk_categories:
        score += 20
        factors.append({'factor': 'High-return category', 'impact': 'high', 'detail': category.title()})
    elif category in medium_risk_categories:
        score += 10
        factors.append({'factor': 'Moderate-return category', 'impact': 'medium', 'detail': category.title()})

    # Factor 4: Missing or poor description
    description = product_data.get('description', '')
    if len(description) < 20:
        score += 15
        factors.append({'factor': 'Insufficient description', 'impact': 'medium',
                       'detail': f'{len(description)} characters'})

    # Factor 5: No image
    if not product_data.get('has_image', False):
        score += 15
        factors.append({'factor': 'No product image', 'impact': 'medium', 'detail': 'Buyers cannot verify'})

    # Cap at 100
    score = min(100, score)

    # Determine level
    if score >= 70:
        level = 'high'
    elif score >= 40:
        level = 'medium'
    else:
        level = 'low'

    return {
        'risk_score': round(score, 1),
        'risk_level': level,
        'risk_factors': factors,
    }


# ---------------------------------------------------------------------------
# Roboflow Integration
# ---------------------------------------------------------------------------

def run_roboflow(image_path: str) -> dict:
    """
    Calls Roboflow workflow. Sends image as base64 to avoid path issues.
    Returns first result dict as-is. Returns empty dict on failure.
    """
    if not ROBOFLOW_API_KEY:
        return {}

    if not os.path.exists(image_path):
        print(f"[ROBOFLOW] Image not found: {image_path}")
        return {}

    try:
        import base64
        from inference_sdk import InferenceHTTPClient

        with open(image_path, "rb") as f:
            image_data = f.read()

        base64_image = base64.b64encode(image_data).decode("utf-8")

        client = InferenceHTTPClient(
            api_url=ROBOFLOW_API_URL,
            api_key=ROBOFLOW_API_KEY,
        )

        result = client.run_workflow(
            workspace_name=ROBOFLOW_WORKSPACE,
            workflow_id=ROBOFLOW_WORKFLOW_ID,
            images={"image": base64_image},
            use_cache=False,
        )

        print(f"[ROBOFLOW] Success! Output: {json.dumps(result, default=str)[:500]}")

        if isinstance(result, list) and len(result) > 0:
            return result[0] if isinstance(result[0], dict) else {}
        elif isinstance(result, dict):
            return result
        return {}

    except Exception as e:
        print(f"[ROBOFLOW] Error: {e}")
        return {}


def assess_product(name: str, category: str, original_price: float,
                   return_reason: str = '', description: str = '',
                   has_image: bool = False,
                   image_path: str = '') -> dict:
    """
    Calls Roboflow, maps output directly to product fields.
    Includes quality grade and return risk prediction.
    """

    if has_image and image_path:
        rf = run_roboflow(image_path)
    else:
        rf = {}

    if rf:
        damage_score = rf.get('damage_score', 0)
        confidence = rf.get('confidence', 0)
        condition_score = max(0.0, 100.0 - float(damage_score))

        quality_grade = map_quality_grade(condition_score)

        base_result = {
            'condition_score':      round(condition_score, 1),
            'condition_label':      rf.get('severity', 'Unknown'),
            'sustainability_score': round(condition_score * 0.9, 1),
            'recommendation':       rf.get('recommendation', ''),
            'confidence':           round(float(confidence) * 100, 1) if confidence <= 1.0 else round(float(confidence), 1),
            'ai_notes':             rf.get('explanation', ''),
            'damage_type':          rf.get('damage_type', ''),
            'severity':             rf.get('severity', ''),
            'quality_grade':        quality_grade,
            'co2_saved_kg':         round(condition_score * 0.08, 2),
            'water_saved_liters':   round(condition_score * 1.2, 2),
            'green_credits':        int(condition_score * 0.5),
        }
    else:
        base_result = {
            'condition_score':      0.0,
            'condition_label':      'No Analysis',
            'sustainability_score': 0.0,
            'recommendation':       'Upload image for analysis',
            'confidence':           0.0,
            'ai_notes':             'No image provided or vision API unavailable.',
            'damage_type':          '',
            'severity':             '',
            'quality_grade':        'F',
            'co2_saved_kg':         0.0,
            'water_saved_liters':   0.0,
            'green_credits':        0,
        }

    # Predictive return prevention
    risk_data = predict_return_risk({
        'condition_score': base_result['condition_score'],
        'original_price': original_price,
        'category': category,
        'description': description,
        'has_image': has_image,
    })

    base_result['return_risk_score'] = risk_data['risk_score']
    base_result['return_risk_level'] = risk_data['risk_level']
    base_result['return_risk_factors'] = json.dumps(risk_data['risk_factors'])

    return base_result
