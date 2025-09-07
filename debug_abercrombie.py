#!/usr/bin/env python3
"""
Debug script to inspect Abercrombie page structure and find actual color elements.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

def inspect_abercrombie_page():
    """Inspect the Abercrombie page to find actual color elements."""
    
    # Initialize Chrome driver
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        url = "https://www.abercrombie.com/shop/us/p/halter-cowl-neck-scarf-top-60778324?seq=03&source=googleshopping&cmp=PLA%3AEVG%3A20%3AA%3AD%3AUS%3AX%3AGGL%3AX%3ASHOP%3AX%3AX%3AX%3AX%3Ax%3AANF_Google_Shopping_DC_PLA_US_Tops_X_All+products_PRODUCT_GROUP&gclsrc=aw.ds&gad_source=1&gad_campaignid=17296424375&gbraid=0AAAAADeAqWMEFNLNfuuuUTW5mUf_lR7QI&gclid=CjwKCAjw2vTFBhAuEiwAFaScwvAPyE0i-LsKj9ozV4iYK2JDlRuggNPdh4_19Oi-Aj0nxvFKCq_qAxoC7G4QAvD_BwE"
        
        print("=== INSPECTING ABERCROMBIE PAGE STRUCTURE ===")
        print(f"URL: {url}")
        
        driver.get(url)
        time.sleep(8)  # Give more time for dynamic content
        
        print("\n--- Looking for color-related elements ---")
        
        # Look for common color selection patterns
        color_patterns = [
            # Common color selection patterns
            "[class*='color']",
            "[class*='swatch']", 
            "[class*='variant']",
            "[class*='option']",
            "[data-testid*='color']",
            "[data-testid*='Color']",
            "[aria-label*='color']",
            "[aria-label*='Color']",
            "[title*='color']",
            "[title*='Color']",
            # Look for buttons that might be color selectors
            "button",
            # Look for spans that might contain color names
            "span",
            # Look for divs that might contain color options
            "div"
        ]
        
        for pattern in color_patterns:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, pattern)
                print(f"\nPattern '{pattern}': found {len(elements)} elements")
                
                # Show first 10 elements for inspection
                for i, elem in enumerate(elements[:10]):
                    try:
                        text = elem.text.strip()
                        classes = elem.get_attribute("class") or ""
                        testid = elem.get_attribute("data-testid") or ""
                        aria_label = elem.get_attribute("aria-label") or ""
                        title = elem.get_attribute("title") or ""
                        
                        if text or classes or testid or aria_label or title:
                            print(f"  Element {i+1}:")
                            print(f"    Text: '{text}'")
                            print(f"    Class: '{classes}'")
                            print(f"    Data-testid: '{testid}'")
                            print(f"    Aria-label: '{aria_label}'")
                            print(f"    Title: '{title}'")
                            print()
                    except:
                        continue
                        
            except Exception as e:
                print(f"Error with pattern '{pattern}': {e}")
        
        print("\n--- Looking for specific color names ---")
        # Look for elements containing common color names
        color_names = ['black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream']
        
        for color in color_names:
            try:
                # Look for elements containing this color name
                elements = driver.find_elements(By.XPATH, f"//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{color}')]")
                if elements:
                    print(f"\nFound {len(elements)} elements containing '{color}':")
                    for i, elem in enumerate(elements[:5]):  # Show first 5
                        try:
                            text = elem.text.strip()
                            classes = elem.get_attribute("class") or ""
                            testid = elem.get_attribute("data-testid") or ""
                            if text and len(text) < 50:  # Only show reasonable text
                                print(f"  {i+1}. '{text}' (class: '{classes}', testid: '{testid}')")
                        except:
                            continue
            except Exception as e:
                print(f"Error searching for '{color}': {e}")
        
        print("\n--- Page source inspection ---")
        # Get page source and look for color-related content
        page_source = driver.page_source
        color_keywords = ['color', 'swatch', 'variant', 'option']
        
        for keyword in color_keywords:
            if keyword in page_source.lower():
                print(f"Found '{keyword}' in page source")
                # Find lines containing this keyword
                lines = page_source.split('\n')
                for line in lines:
                    if keyword in line.lower() and len(line.strip()) > 0:
                        print(f"  {line.strip()[:200]}...")  # Show first 200 chars
                        break
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()

if __name__ == "__main__":
    inspect_abercrombie_page()
