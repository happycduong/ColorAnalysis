#!/usr/bin/env python3
"""
Test script to verify that color extraction now only returns actual product colors
instead of 70+ options from the entire page.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shopping_analyzer import ShoppingLinkAnalyzer
from color_analyzer import ColorAnalyzer
import numpy as np

def test_color_extraction():
    """Test color extraction with a sample shopping link."""
    
    # Initialize analyzers
    shopping_analyzer = ShoppingLinkAnalyzer()
    color_analyzer = ColorAnalyzer()
    
    # Test URLs (you can replace these with actual shopping links)
    test_urls = [
        "https://www.amazon.com/dp/B08N5WRWNW",  # Example Amazon product
        "https://www.target.com/p/women-s-t-shirt/-/A-123456789",  # Example Target product
    ]
    
    # Create a dummy person image (simple test)
    person_image = np.full((100, 100, 3), [200, 180, 160], dtype=np.uint8)  # Skin-like color
    person_colors = color_analyzer.extract_dominant_colors(person_image)
    
    print("=== TESTING COLOR EXTRACTION FIX ===")
    print(f"Person colors extracted: {len(person_colors)}")
    
    for url in test_urls:
        print(f"\n--- Testing URL: {url} ---")
        
        try:
            # Extract product info
            product_info = shopping_analyzer.extract_product_info(url)
            
            if 'error' in product_info:
                print(f"Error extracting product info: {product_info['error']}")
                continue
            
            colors = product_info.get('colors', [])
            print(f"Colors found: {len(colors)}")
            print(f"Color names: {colors}")
            
            # Test the analysis
            if colors:
                analysis_result = shopping_analyzer.analyze_product_colors(
                    product_info, person_colors, color_analyzer
                )
                
                color_options = analysis_result.get('color_options', [])
                print(f"Color options in analysis: {len(color_options)}")
                
                if color_options:
                    print("Top 3 color options:")
                    for i, option in enumerate(color_options[:3]):
                        print(f"  {i+1}. {option['name']} - Score: {option['score']:.2f}")
                
                # Verify we're not getting too many colors
                if len(color_options) > 20:
                    print(f"⚠️  WARNING: Still getting too many colors ({len(color_options)})")
                elif len(color_options) <= 15:
                    print(f"✅ SUCCESS: Reasonable number of colors ({len(color_options)})")
                else:
                    print(f"⚠️  CAUTION: Getting {len(color_options)} colors (should be ≤15)")
            else:
                print("No colors found for this product")
                
        except Exception as e:
            print(f"Error testing {url}: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_color_extraction()
