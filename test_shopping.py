#!/usr/bin/env python3
"""
Test script for the Shopping Link Analysis functionality
"""

import numpy as np
from color_analyzer import ColorAnalyzer
from shopping_analyzer import ShoppingLinkAnalyzer

def test_shopping_analyzer():
    """Test the shopping analyzer with sample data."""
    print("🛒 Testing Shopping Link Analysis...")
    print("=" * 50)
    
    # Initialize analyzers
    color_analyzer = ColorAnalyzer()
    shopping_analyzer = ShoppingLinkAnalyzer()
    
    # Create test person image (skin tone)
    skin_tone = np.array([
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]]
    ], dtype=np.uint8)
    
    # Extract person colors
    person_colors = color_analyzer.extract_dominant_colors(skin_tone)
    
    # Test with a sample product info (simulating extracted data)
    sample_product_info = {
        'title': 'Test T-Shirt',
        'colors': ['Red', 'Blue', 'Green', 'Black'],
        'main_image': 'https://example.com/test-image.jpg',
        'url': 'https://example.com/product',
        'platform': 'Test Store'
    }
    
    print("\n📦 Testing Product Analysis")
    print("-" * 40)
    
    # Analyze product colors
    result = shopping_analyzer.analyze_product_colors(
        sample_product_info, person_colors, color_analyzer
    )
    
    if 'error' not in result:
        print(f"Product: {result['product_info']['title']}")
        print(f"Platform: {result['product_info']['platform']}")
        print(f"Available Colors: {', '.join(result['product_info']['colors'])}")
        
        if result['recommendations']:
            print(f"\n🎯 Best Color: {result['recommendations']['best_color']}")
            print(f"Best Score: {result['recommendations']['best_score']:.2f}")
            print(f"Best Rating: {result['recommendations']['best_rating']}")
            
            print("\n📊 All Colors Ranked:")
            for i, color in enumerate(result['recommendations']['all_colors_ranked']):
                print(f"  {i+1}. {color['color']}: {color['rating']} ({color['score']:.2f})")
        else:
            print("No color recommendations available.")
    else:
        print(f"Error: {result['error']}")
    
    print("\n✅ Shopping analysis test completed!")
    print("\nTo test with real shopping links:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python app.py")
    print("3. Open browser: http://localhost:5000")
    print("4. Upload your photo and paste a shopping link")

if __name__ == "__main__":
    test_shopping_analyzer()
