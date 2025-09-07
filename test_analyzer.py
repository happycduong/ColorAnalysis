#!/usr/bin/env python3
"""
Test script for the Color Analysis Chatbot
This script tests the core functionality without requiring the web interface.
"""

import numpy as np
from color_analyzer import ColorAnalyzer

def create_test_images():
    """Create simple test images for demonstration."""
    # Create a more realistic skin-tone colored image (warm, medium depth)
    # Using a more natural skin tone color
    skin_tone = np.array([
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]],
        [[255, 220, 180], [255, 220, 180], [255, 220, 180], [255, 220, 180]]
    ], dtype=np.uint8)
    
    # Create a clothing image with warm colors (coral/orange)
    clothing_warm = np.array([
        [[255, 127, 80], [255, 127, 80], [255, 127, 80], [255, 127, 80]],
        [[255, 127, 80], [255, 127, 80], [255, 127, 80], [255, 127, 80]],
        [[255, 127, 80], [255, 127, 80], [255, 127, 80], [255, 127, 80]],
        [[255, 127, 80], [255, 127, 80], [255, 127, 80], [255, 127, 80]]
    ], dtype=np.uint8)
    
    # Create a clothing image with cool colors (blue)
    clothing_cool = np.array([
        [[100, 149, 237], [100, 149, 237], [100, 149, 237], [100, 149, 237]],
        [[100, 149, 237], [100, 149, 237], [100, 149, 237], [100, 149, 237]],
        [[100, 149, 237], [100, 149, 237], [100, 149, 237], [100, 149, 237]],
        [[100, 149, 237], [100, 149, 237], [100, 149, 237], [100, 149, 237]]
    ], dtype=np.uint8)
    
    return skin_tone, clothing_warm, clothing_cool

def test_color_analyzer():
    """Test the color analyzer with sample images."""
    print("🧪 Testing Color Analysis Chatbot...")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = ColorAnalyzer()
    
    # Create test images
    skin_tone, clothing_warm, clothing_cool = create_test_images()
    
    # Test 1: Warm clothing with warm skin tone (should be good match)
    print("\n📸 Test 1: Warm clothing with warm skin tone")
    print("-" * 40)
    
    person_colors = analyzer.extract_dominant_colors(skin_tone)
    clothing_colors = analyzer.extract_dominant_colors(clothing_warm)
    
    result = analyzer.analyze_color_compatibility(person_colors, clothing_colors)
    
    print(f"Rating: {result['rating']}")
    print(f"Score: {result['overall_score']:.2f}")
    print(f"Color Season: {result['color_season']}")
    print(f"Recommendation: {result['recommendation']}")
    
    if result['compatibility_scores']:
        print("\nFactors:")
        for factor in result['compatibility_scores'][0]['factors']:
            print(f"  {factor}")
    
    # Test 2: Cool clothing with warm skin tone (should be contrast)
    print("\n📸 Test 2: Cool clothing with warm skin tone")
    print("-" * 40)
    
    clothing_colors_cool = analyzer.extract_dominant_colors(clothing_cool)
    result_cool = analyzer.analyze_color_compatibility(person_colors, clothing_colors_cool)
    
    print(f"Rating: {result_cool['rating']}")
    print(f"Score: {result_cool['overall_score']:.2f}")
    print(f"Color Season: {result_cool['color_season']}")
    print(f"Recommendation: {result_cool['recommendation']}")
    
    if result_cool['compatibility_scores']:
        print("\nFactors:")
        for factor in result_cool['compatibility_scores'][0]['factors']:
            print(f"  {factor}")
    
    # Test skin tone analysis
    print("\n🔍 Skin Tone Analysis")
    print("-" * 40)
    skin_analysis = analyzer.analyze_skin_tone(person_colors)
    if skin_analysis:
        print(f"Undertone: {skin_analysis['undertone']}")
        print(f"Depth: {skin_analysis['depth']}")
        print(f"Hue: {skin_analysis['hue']:.1f}°")
        print(f"Saturation: {skin_analysis['saturation']:.1f}%")
        print(f"Value: {skin_analysis['value']:.1f}%")
    
    print("\n✅ Tests completed successfully!")
    print("\nTo run the full application:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the app: python app.py")
    print("3. Open browser: http://localhost:5000")

if __name__ == "__main__":
    test_color_analyzer()
