#!/usr/bin/env python3
import sys
import os

print("Testing color extraction...")

try:
    from shopping_analyzer import ShoppingLinkAnalyzer
    print("✓ Shopping analyzer imported")
    
    # Test with a sample URL
    analyzer = ShoppingLinkAnalyzer()
    
    # Test the extract_product_info method
    test_url = "https://example.com/test"
    print(f"Testing with URL: {test_url}")
    
    # This should show debug output
    result = analyzer.extract_product_info(test_url)
    print(f"Result keys: {list(result.keys())}")
    print(f"Colors found: {result.get('colors', [])}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("Test complete")

