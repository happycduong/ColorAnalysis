#!/usr/bin/env python3
"""
Debug script to test Reformation color extraction specifically for Corinne.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from shopping_analyzer import ShoppingLinkAnalyzer
import re

def test_reformation_pattern():
    """Test the Reformation color pattern matching."""
    
    # Sample text from the Reformation website
    sample_text = """
    Fior Di Latte Color:Fior Di Latte Corinne Color:Corinne Mole Color:Mole
    """
    
    print("=== TESTING REFORMATION PATTERN MATCHING ===")
    print(f"Sample text: {sample_text}")
    
    # Test the current pattern
    color_pattern = r'([A-Za-z\s]+?)\s+Color:\1'
    matches = re.findall(color_pattern, sample_text)
    
    print(f"Pattern matches: {matches}")
    
    # Test filtering
    valid_colors = []
    for match in matches:
        color_name = match.strip()
        print(f"Testing color: '{color_name}'")
        
        # Check if it contains color words
        has_color_word = any(color_word in color_name.lower() for color_word in [
            'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
            'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream',
            'coral', 'mint', 'lavender', 'rose', 'gold', 'silver', 'bronze',
            'maroon', 'burgundy', 'teal', 'turquoise', 'olive', 'khaki',
            'denim', 'charcoal', 'ivory', 'pearl', 'champagne', 'copper',
            'platinum', 'amber', 'crimson', 'emerald', 'sapphire', 'ruby',
            'sage', 'forest', 'midnight', 'camel', 'taupe', 'blush', 'sage',
            'moss', 'rust', 'wine', 'berry', 'coral', 'peach', 'apricot',
            'sand', 'stone', 'ash', 'slate', 'ink', 'jet', 'snow', 'bone',
            # Reformation-specific creative color names
            'fior', 'di', 'latte', 'corinne', 'mole', 'chianti', 'dachshund'
        ])
        
        print(f"  Has color word: {has_color_word}")
        
        # Check exclusions
        has_exclusion = any(exclude in color_name.lower() for exclude in [
            'sustainability', 'email', 'text', 'stores', 'plans', 'got', 'you', 'via',
            'dress', 'pump', 'knit', 'fit', 'details', 'and', 'we', 'have', 'big',
            'our', 'the', 'product', 'price', 'size', 'guide', 'help', 'final', 'sale',
            'shipping', 'returns', 'contact', 'about', 'careers', 'affiliates', 'faq',
            'sign', 'in', 'order', 'lookup', 'united', 'states', 'copyright', 'terms',
            'privacy', 'accessibility', 'sitemap', 'supply', 'chain', 'california'
        ])
        
        print(f"  Has exclusion: {has_exclusion}")
        
        if (color_name and 
            len(color_name) <= 30 and 
            len(color_name) >= 2 and
            has_color_word and
            not has_exclusion):
            valid_colors.append(color_name)
            print(f"  ✓ VALID COLOR: '{color_name}'")
        else:
            print(f"  ✗ INVALID COLOR: '{color_name}'")
    
    print(f"\nFinal valid colors: {valid_colors}")

if __name__ == "__main__":
    test_reformation_pattern()
