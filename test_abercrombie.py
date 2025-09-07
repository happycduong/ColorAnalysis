#!/usr/bin/env python3
"""
Test script specifically for the Abercrombie & Fitch link provided by the user.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shopping_analyzer import ShoppingLinkAnalyzer
from color_analyzer import ColorAnalyzer
import numpy as np

def test_abercrombie_link():
    """Test the specific Abercrombie link provided by the user."""
    
    # Initialize analyzers
    shopping_analyzer = ShoppingLinkAnalyzer()
    color_analyzer = ColorAnalyzer()
    
    # Create a dummy person image
    person_image = np.full((100, 100, 3), [200, 180, 160], dtype=np.uint8)  # Skin-like color
    person_colors = color_analyzer.extract_dominant_colors(person_image)
    
    # The specific Abercrombie link provided by the user
    test_url = "https://www.abercrombie.com/shop/us/p/halter-cowl-neck-scarf-top-60778324?seq=03&source=googleshopping&cmp=PLA%3AEVG%3A20%3AA%3AD%3AUS%3AX%3AGGL%3AX%3ASHOP%3AX%3AX%3AX%3AX%3Ax%3AANF_Google_Shopping_DC_PLA_US_Tops_X_All+products_PRODUCT_GROUP&gclsrc=aw.ds&gad_source=1&gad_campaignid=17296424375&gbraid=0AAAAADeAqWMEFNLNfuuuUTW5mUf_lR7QI&gclid=CjwKCAjw2vTFBhAuEiwAFaScwvAPyE0i-LsKj9ozV4iYK2JDlRuggNPdh4_19Oi-Aj0nxvFKCq_qAxoC7G4QAvD_BwE"
    
    print("=== TESTING ABERCROMBIE LINK ===")
    print(f"URL: {test_url}")
    print("Expected: Should find 3 colors as mentioned by the user")
    
    try:
        # Extract product info
        print("\n--- Extracting product info ---")
        product_info = shopping_analyzer.extract_product_info(test_url)
        
        if 'error' in product_info:
            print(f"❌ Error extracting product info: {product_info['error']}")
            return
        
        print(f"✅ Product title: {product_info.get('title', 'N/A')}")
        print(f"✅ Platform: {product_info.get('platform', 'N/A')}")
        
        colors = product_info.get('colors', [])
        print(f"✅ Colors found on website: {len(colors)}")
        print(f"✅ Color names: {colors}")
        
        if len(colors) == 0:
            print("❌ PROBLEM: No colors found, but user says there should be 3")
            print("This indicates the color extraction selectors need improvement.")
        elif len(colors) == 3:
            print("✅ SUCCESS: Found exactly 3 colors as expected!")
        else:
            print(f"⚠️  Found {len(colors)} colors (expected 3)")
        
        # Test the analysis
        if colors:
            print("\n--- Testing color analysis ---")
            analysis_result = shopping_analyzer.analyze_product_colors(
                product_info, person_colors, color_analyzer
            )
            
            color_options = analysis_result.get('color_options', [])
            print(f"✅ Color options in analysis: {len(color_options)}")
            
            if color_options:
                print("Color options found:")
                for i, option in enumerate(color_options):
                    print(f"  {i+1}. {option['name']} - Score: {option['score']:.2f} - Rating: {option['rating']}")
            else:
                print("❌ No color options in analysis result")
        else:
            print("Skipping analysis since no colors were found")
            
    except Exception as e:
        print(f"❌ Error testing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_abercrombie_link()
