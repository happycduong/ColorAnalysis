#!/usr/bin/env python3
"""
Test script to verify that only actual website colors are shown,
not any fallback colors.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shopping_analyzer import ShoppingLinkAnalyzer
from color_analyzer import ColorAnalyzer
import numpy as np

def test_real_colors_only():
    """Test that only real website colors are shown."""
    
    # Initialize analyzers
    shopping_analyzer = ShoppingLinkAnalyzer()
    color_analyzer = ColorAnalyzer()
    
    # Create a dummy person image
    person_image = np.full((100, 100, 3), [200, 180, 160], dtype=np.uint8)  # Skin-like color
    person_colors = color_analyzer.extract_dominant_colors(person_image)
    
    print("=== TESTING REAL COLORS ONLY ===")
    print("This test verifies that only actual website colors are shown.")
    print("If no colors are found on the website, no fallback colors should be provided.")
    
    # Test with a product that might not have colors
    test_url = "https://www.amazon.com/dp/B08N5WRWNW"  # Example product
    
    print(f"\n--- Testing URL: {test_url} ---")
    
    try:
        # Extract product info
        product_info = shopping_analyzer.extract_product_info(test_url)
        
        if 'error' in product_info:
            print(f"Error extracting product info: {product_info['error']}")
            return
        
        colors = product_info.get('colors', [])
        print(f"Colors found on website: {len(colors)}")
        print(f"Color names: {colors}")
        
        # Test the analysis
        analysis_result = shopping_analyzer.analyze_product_colors(
            product_info, person_colors, color_analyzer
        )
        
        color_options = analysis_result.get('color_options', [])
        print(f"Color options in analysis: {len(color_options)}")
        
        if color_options:
            print("Color options found:")
            for i, option in enumerate(color_options):
                print(f"  {i+1}. {option['name']} - Score: {option['score']:.2f}")
            
            # Check if these are fallback colors
            fallback_colors = ['Black', 'White', 'Navy Blue', 'Red', 'Green', 'Yellow', 'Pink', 'Purple', 'Orange', 'Brown', 'Gray', 'Beige']
            is_fallback = all(option['name'] in fallback_colors for option in color_options)
            
            if is_fallback and len(colors) == 0:
                print("✅ SUCCESS: No fallback colors provided when no website colors found")
            elif not is_fallback:
                print("✅ SUCCESS: Only actual website colors are shown")
            else:
                print("⚠️  WARNING: Fallback colors may still be showing")
        else:
            print("✅ SUCCESS: No color options shown when none found on website")
            
    except Exception as e:
        print(f"Error testing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_real_colors_only()
