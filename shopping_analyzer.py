import requests
from bs4 import BeautifulSoup
import re
import json
from urllib.parse import urlparse, urljoin
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import io
from PIL import Image
import numpy as np

class ShoppingLinkAnalyzer:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def get_driver(self):
        """Initialize Chrome driver for dynamic content."""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    
    def extract_product_info(self, url):
        """Extract product information and color variations from shopping links."""
        domain = urlparse(url).netloc.lower()
        
        if 'amazon' in domain:
            return self.extract_amazon_product(url)
        elif 'target' in domain:
            return self.extract_target_product(url)
        elif 'walmart' in domain:
            return self.extract_walmart_product(url)
        elif 'zara' in domain:
            return self.extract_zara_product(url)
        elif 'h&m' in domain or 'hm.com' in domain:
            return self.extract_hm_product(url)
        elif 'thereformation' in domain:
            return self.extract_reformation_product(url)
        elif 'abercrombie' in domain:
            return self.extract_abercrombie_product(url)
        else:
            return self.extract_generic_product(url)

    
    def extract_amazon_product(self, url):
        """Extract product info from Amazon."""
        try:
            driver = self.get_driver()
            driver.get(url)
            time.sleep(3)
            
            # Get product title
            title = ""
            try:
                title_elem = driver.find_element(By.ID, "productTitle")
                title = title_elem.text.strip()
            except:
                pass
            
            # Get color variations - focus only on actual product color options
            colors = []
            try:
                # Comprehensive selectors for Amazon product color options
                color_selectors = [
                    # Amazon-specific selectors
                    "[data-action='select-color']",  # Amazon's color selection buttons
                    ".color-name",  # Color name elements
                    "[data-color-name]",  # Elements with color name data
                    ".swatch-name",  # Swatch name elements
                    ".color-swatch",  # Color swatch elements
                    "button[aria-label*='color']",  # Buttons with color in aria-label
                    "button[title*='color']",  # Buttons with color in title
                    "[data-asin] button[aria-label*='color']",  # Color buttons within product area
                    "#variation_color_name button",  # Color variation buttons
                    "#color_name button",  # Alternative color variation selector
                    "[data-attribute='color'] button",  # Color attribute buttons
                    "[data-attribute='Color'] button",  # Color attribute buttons (capitalized)
                    
                    # More general Amazon selectors
                    "[class*='color'] button",  # Buttons within color elements
                    "[class*='swatch'] button",  # Buttons within swatch elements
                    ".a-button-text",  # Amazon button text
                    ".a-button-inner",  # Amazon button inner text
                    "[class*='variation'] button",  # Variation buttons
                    "[class*='option'] button",  # Option buttons
                    
                    # Additional selectors for different Amazon layouts
                    "span[class*='color']",  # Color spans
                    "div[class*='color']",  # Color divs
                    "li[class*='color']",  # Color list items
                    "[role='button'][aria-label*='color']",  # Role-based color buttons
                    "button[data-value]",  # Buttons with data values
                    "span[data-value]",  # Spans with data values
                    
                    # Additional text-based selectors (will be handled in general approach)
                    "button",  # Any button for text checking
                    "span"     # Any span for text checking
                ]
                
                print(f"Amazon: Trying {len(color_selectors)} selectors...")
                
                for i, selector in enumerate(color_selectors):
                    try:
                        color_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                        print(f"Selector {i+1} '{selector}': found {len(color_elements)} elements")
                        
                        for elem in color_elements:
                            # Skip if element is not visible
                            if not elem.is_displayed():
                                continue
                                
                            color_name = (elem.get_attribute("title") or 
                                        elem.get_attribute("data-color-name") or 
                                        elem.get_attribute("aria-label") or
                                        elem.get_attribute("data-value") or
                                        elem.text.strip())
                            
                            print(f"  Found text: '{color_name}'")
                            
                            # More lenient filtering - focus on excluding obvious non-colors
                            if (color_name and 
                                len(color_name) < 50 and 
                                len(color_name) > 1 and
                                color_name.lower() not in ['select', 'choose', 'option', 'size', 'quantity', 'add to cart', 'buy now', 'view', 'details', 'more', 'less', 'image', 'photo', 'picture'] and
                                not color_name.isdigit() and
                                not color_name.startswith('http') and
                                not color_name.endswith('.com') and
                                not any(exclude in color_name.lower() for exclude in [
                                    '©', 'amazon', '2025', 'privacy', 'terms', 'contact', 'help', 
                                    'shipping', 'returns', 'sign', 'bag', 'search', 'menu', 'cart',
                                    'footer', 'header', 'nav', 'copyright', 'all rights reserved',
                                    'sponsored', 'advertisement', 'promotion', 'sale', 'discount',
                                    'review', 'rating', 'star', 'customer', 'feedback', 'prime', 'free shipping'
                                ]) and
                                # More lenient color validation - allow any reasonable text that could be a color
                                (any(color_word in color_name.lower() for color_word in [
                                    'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                    'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream',
                                    'coral', 'mint', 'lavender', 'rose', 'gold', 'silver', 'bronze',
                                    'maroon', 'burgundy', 'teal', 'turquoise', 'olive', 'khaki',
                                    'denim', 'charcoal', 'ivory', 'pearl', 'champagne', 'copper',
                                    'platinum', 'amber', 'crimson', 'emerald', 'sapphire', 'ruby'
                                ]) or
                                # Allow any reasonable text pattern
                                (re.match(r'^[A-Za-z\s\-]+$', color_name.strip()) and 
                                 len(color_name.strip()) <= 30 and
                                 len(color_name.strip()) >= 2))):
                                
                                # Clean up the color name
                                color_name = color_name.strip().replace('Color:', '').replace('color:', '').replace('Colour:', '').replace('colour:', '')
                                if color_name and color_name not in colors:
                                    colors.append(color_name)
                                    print(f"  ✓ Added color: '{color_name}'")
                    except Exception as selector_error:
                        print(f"Error with selector '{selector}': {selector_error}")
                        continue
                
                # If we still don't have colors, try a more general approach
                if not colors:
                    print("No colors found with specific selectors, trying general approach...")
                    try:
                        # Look for any buttons or spans that might contain color names
                        general_elements = driver.find_elements(By.CSS_SELECTOR, "button, span, div")
                        for elem in general_elements[:50]:  # Limit to first 50 elements
                            if not elem.is_displayed():
                                continue
                                
                            text = elem.text.strip()
                            if (text and 
                                len(text) < 30 and 
                                len(text) > 1 and
                                any(color_word in text.lower() for color_word in [
                                    'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                    'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream'
                                ]) and
                                text.lower() not in ['select', 'choose', 'option', 'size', 'quantity']):
                                if text not in colors:
                                    colors.append(text)
                                    print(f"  ✓ Added general color: '{text}'")
                    except Exception as e:
                        print(f"General color search error: {e}")
                
                # Limit to reasonable number of colors (max 15)
                colors = colors[:15]
                        
                print(f"Amazon: Final result - Found {len(colors)} colors: {colors}")
            except Exception as e:
                print(f"Amazon color extraction error: {e}")
                pass
            
            # Get main product image
            main_image = ""
            try:
                img_elem = driver.find_element(By.ID, "landingImage")
                main_image = img_elem.get_attribute("src")
            except:
                try:
                    img_elem = driver.find_element(By.CSS_SELECTOR, "#main-image")
                    main_image = img_elem.get_attribute("src")
                except:
                    pass
            
            driver.quit()
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Amazon'
            }
            
        except Exception as e:
            if 'driver' in locals():
                driver.quit()
            return {'error': f'Failed to extract Amazon product: {str(e)}'}
    
    def extract_target_product(self, url):
        """Extract product info from Target."""
        try:
            driver = self.get_driver()
            driver.get(url)
            time.sleep(3)
            
            title = ""
            try:
                title_elem = driver.find_element(By.CSS_SELECTOR, "h1[data-test='product-title']")
                title = title_elem.text.strip()
            except:
                pass
            
            colors = []
            try:
                color_elements = driver.find_elements(By.CSS_SELECTOR, "[data-test='color-swatch']")
                for elem in color_elements:
                    color_name = elem.get_attribute("aria-label") or elem.text.strip()
                    if color_name:
                        colors.append(color_name)
            except:
                pass
            
            main_image = ""
            try:
                img_elem = driver.find_element(By.CSS_SELECTOR, "[data-test='hero-image'] img")
                main_image = img_elem.get_attribute("src")
            except:
                pass
            
            driver.quit()
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Target'
            }
            
        except Exception as e:
            if 'driver' in locals():
                driver.quit()
            return {'error': f'Failed to extract Target product: {str(e)}'}
    
    def extract_walmart_product(self, url):
        """Extract product info from Walmart."""
        try:
            driver = self.get_driver()
            driver.get(url)
            time.sleep(3)
            
            title = ""
            try:
                title_elem = driver.find_element(By.CSS_SELECTOR, "h1[data-testid='product-title']")
                title = title_elem.text.strip()
            except:
                pass
            
            colors = []
            try:
                color_elements = driver.find_elements(By.CSS_SELECTOR, "[data-testid='color-swatch']")
                for elem in color_elements:
                    color_name = elem.get_attribute("aria-label") or elem.text.strip()
                    if color_name:
                        colors.append(color_name)
            except:
                pass
            
            main_image = ""
            try:
                img_elem = driver.find_element(By.CSS_SELECTOR, "[data-testid='hero-image'] img")
                main_image = img_elem.get_attribute("src")
            except:
                pass
            
            driver.quit()
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Walmart'
            }
            
        except Exception as e:
            if 'driver' in locals():
                driver.quit()
            return {'error': f'Failed to extract Walmart product: {str(e)}'}
    
    def extract_zara_product(self, url):
        """Extract product info from Zara."""
        return self.extract_generic_product(url)
    
    def extract_hm_product(self, url):
        """Extract product info from H&M."""
        return self.extract_generic_product(url)
    
    def extract_reformation_product(self, url):
        """Extract product info from Reformation."""
        try:
            driver = self.get_driver()
            driver.get(url)
            time.sleep(5)  # Give more time for dynamic content
            
            # Get product title
            title = ""
            try:
                title_elem = driver.find_element(By.CSS_SELECTOR, "h1")
                title = title_elem.text.strip()
            except:
                pass
            
            # Get color variations - Reformation specific approach
            colors = []
            try:
                print("Reformation: Starting color extraction...")
                
                # First, try to find the color selection area by looking for text patterns
                # Reformation displays colors as "ColorName Color:ColorName"
                page_text = driver.page_source
                
                # Look for the specific pattern from the website: "Fior Di Latte Color:Fior Di Latte Corinne Color:Corinne Mole Color:Mole"
                import re
                
                # More precise pattern to match color names followed by "Color:" and the same name
                # This pattern looks for actual color names that are repeated after "Color:"
                color_pattern = r'([A-Za-z\s]+?)\s+Color:\1'
                matches = re.findall(color_pattern, page_text)
                
                # Filter matches to only include actual color names
                valid_colors = []
                for match in matches:
                    color_name = match.strip()
                    # Only accept color names that are reasonable length and contain actual color words
                    if (color_name and 
                        len(color_name) <= 30 and 
                        len(color_name) >= 2 and
                        # Must contain actual color-related words or be known Reformation colors
                        any(color_word in color_name.lower() for color_word in [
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
                            'fior', 'di', 'latte', 'corinne', 'mole', 'chianti', 'dachshund',
                            'granite', 'pear', 'compost', 'jett', 'nikki', 'cashmere'
                        ]) and
                        # Exclude common non-color words and product descriptions
                        not any(exclude in color_name.lower() for exclude in [
                            'sustainability', 'email', 'text', 'stores', 'plans', 'got', 'you', 'via',
                            'dress', 'pump', 'knit', 'fit', 'details', 'and', 'we', 'have', 'big',
                            'our', 'the', 'product', 'price', 'size', 'guide', 'help', 'final', 'sale',
                            'shipping', 'returns', 'contact', 'about', 'careers', 'affiliates', 'faq',
                            'sign', 'in', 'order', 'lookup', 'united', 'states', 'copyright', 'terms',
                            'privacy', 'accessibility', 'sitemap', 'supply', 'chain', 'california',
                            'recycled', 'cashmere', 'crew', 'turtleneck', 'sweater', 'blend', 'fine',
                            'gauge', 'hand', 'wash', 'dry', 'flat', 'made', 'china', 'model', 'wearing',
                            'waist', 'hips', 'bust', 'hemming', 'fabric', 'care', 'impact', 'better',
                            'materials', 'virgins', 'climate', 'action', 'smart', 'report', 'oversharing',
                            'quarterly', 'progress', 'together', 'read', 'home', 'dresses', 'wow', 'still',
                            'here', 'essential', 'ref', 'info', 'looking', 'committed', 'customer', 'love',
                            'make', 'great', 'emails', 'required', 'up', 'sell', 'share', 'info', 'jett',
                            'nikki', 'turtleneck', 'crew', 'sweater', 'knit', 'blend', 'fine', 'gauge'
                        ]) and
                        # Additional validation - exclude anything with numbers, percentages, or dollar signs
                        not re.search(r'[0-9%$]', color_name) and
                        # Exclude anything that looks like a product name (multiple words that don't form a color)
                        not (len(color_name.split()) > 2 and not any(color_word in color_name.lower() for color_word in [
                            'fior di latte', 'midnight blue', 'navy blue', 'light blue', 'dark blue',
                            'light green', 'dark green', 'light pink', 'dark red', 'forest green'
                        ]))):
                        valid_colors.append(color_name)
                
                if valid_colors:
                    print(f"Found valid color pattern matches: {valid_colors}")
                    for color_name in valid_colors:
                        if color_name not in colors:
                            colors.append(color_name)
                            print(f"  ✓ Added color from pattern: '{color_name}'")
                
                # If pattern matching didn't work, try element-based extraction
                if not colors:
                    print("Pattern matching failed, trying element-based extraction...")
                    
                    # Look for color selection elements with more comprehensive selectors
                    color_selectors = [
                        # Reformation-specific selectors
                        "[class*='color-swatch']",  # Color swatch elements
                        "[class*='color-option']",  # Color option elements
                        "[class*='variant-color']",  # Color variant elements
                        "[class*='product-variant']",  # Product variant elements
                        "[class*='variant-selector']",  # Variant selector elements
                        
                        # General color selection patterns
                        "button[title*='color']",  # Buttons with color in title
                        "button[aria-label*='color']",  # Buttons with color in aria-label
                        "[data-color]",  # Elements with color data
                        "[data-variant]",  # Elements with variant data
                        ".swatch[title]",  # Swatch elements with titles
                        ".color-selector button",  # Color selector buttons
                        ".variant-selector button",  # Variant selector buttons
                        
                        # Look for spans and divs that might contain color names
                        "span",  # Any span for text checking
                        "div",   # Any div for text checking
                        "button" # Any button for text checking
                    ]
                    
                    for selector in color_selectors:
                        try:
                            color_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                            print(f"Selector '{selector}': found {len(color_elements)} elements")
                            
                            for elem in color_elements:
                                # Skip if element is not visible
                                if not elem.is_displayed():
                                    continue
                                    
                                color_name = (
                                    elem.get_attribute("title") or 
                                    elem.get_attribute("alt") or 
                                    elem.get_attribute("aria-label") or
                                    elem.get_attribute("data-color") or
                                    elem.get_attribute("data-variant") or
                                    elem.text.strip()
                                )
                                
                                print(f"  Found text: '{color_name}'")
                                
                                # Enhanced filtering for Reformation - be very strict about actual color names
                                if (color_name and 
                                    len(color_name) <= 30 and 
                                    len(color_name) >= 2 and
                                    color_name.lower() not in ['select', 'choose', 'color', 'option', 'size', 'quantity', 'add to cart', 'buy now', 'view', 'details', 'more', 'less', 'image', 'photo', 'picture'] and
                                    not any(exclude in color_name.lower() for exclude in [
                                        '©', 'reformation', '2025', 'privacy', 'terms', 'contact', 'help', 
                                        'shipping', 'returns', 'sign', 'bag', 'search', 'menu', 'cart',
                                        'footer', 'header', 'nav', 'copyright', 'all rights reserved',
                                        'final sale', 'help', 'size guide', 'quantity', 'add to bag',
                                        'sponsored', 'advertisement', 'promotion', 'sale', 'discount',
                                        'review', 'rating', 'star', 'customer', 'feedback', 'free shipping',
                                        'product-price-text-wrapper', 'member', 'original', 'discount',
                                        'sustainability', 'email', 'text', 'stores', 'plans', 'got', 'you', 'via',
                                        'dress', 'pump', 'knit', 'fit', 'details', 'and', 'we', 'have', 'big',
                                        'our', 'the', 'product', 'price', 'size', 'guide', 'help', 'final', 'sale',
                                        'shipping', 'returns', 'contact', 'about', 'careers', 'affiliates', 'faq',
                                        'sign', 'in', 'order', 'lookup', 'united', 'states', 'copyright', 'terms',
                                        'privacy', 'accessibility', 'sitemap', 'supply', 'chain', 'california',
                                        'maven', 'natasha', 'jamen', 'model', 'wearing', 'waist', 'hips', 'bust',
                                        'hemming', 'fabric', 'care', 'dry', 'clean', 'only', 'made', 'usa',
                                        'impact', 'better', 'materials', 'not', 'virgins', 'climate', 'action',
                                        'wash', 'smart', 'report', 'oversharing', 'quarterly', 'progress', 'together',
                                        'read', 'home', 'dresses', 'wow', 'still', 'here', 'essential', 'ref', 'info',
                                        'looking', 'stores', 'faq', 'committed', 'customer', 'love', 'email', 'text',
                                        'make', 'great', 'emails', 'required', 'sign', 'up', 'sell', 'share', 'info',
                                        'recycled', 'cashmere', 'crew', 'turtleneck', 'sweater', 'blend', 'fine',
                                        'gauge', 'hand', 'wash', 'dry', 'flat', 'made', 'china', 'jett', 'nikki'
                                    ]) and
                                    not color_name.isdigit() and
                                    not color_name.startswith('http') and
                                    not color_name.endswith('.html') and
                                    not color_name.endswith('.com') and
                                    not color_name.startswith('$') and  # Exclude prices
                                    not color_name.startswith('+') and  # Exclude size indicators
                                    # Additional validation - exclude anything with numbers, percentages, or dollar signs
                                    not re.search(r'[0-9%$]', color_name) and
                                    # STRICT validation - must contain actual color words or be known Reformation colors
                                    any(color_word in color_name.lower() for color_word in [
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
                                        'fior', 'di', 'latte', 'corinne', 'mole', 'chianti', 'dachshund',
                                        'granite', 'pear', 'compost', 'jett', 'nikki'
                                    ])):
                                    
                                    # Clean up the color name
                                    color_name = color_name.strip().replace('Color:', '').replace('color:', '').replace('Colour:', '').replace('colour:', '')
                                    if color_name and color_name not in colors:
                                        colors.append(color_name)
                                        print(f"  ✓ Added color: '{color_name}'")
                        except Exception as selector_error:
                            print(f"Error with selector '{selector}': {selector_error}")
                            continue
                
                # If we still don't have colors, try a more general text search
                if not colors:
                    print("Element-based extraction failed, trying general text search...")
                    try:
                        # Look for any elements that might contain color names
                        all_elements = driver.find_elements(By.CSS_SELECTOR, "*")
                        for elem in all_elements[:200]:  # Limit to first 200 elements
                            try:
                                text = elem.text.strip()
                                if (text and 
                                    len(text) <= 30 and 
                                    len(text) >= 2 and
                                    # Look for Reformation-specific color patterns
                                    any(pattern in text.lower() for pattern in [
                                        'fior di latte', 'corinne', 'mole', 'chianti', 'dachshund'
                                    ]) and
                                    text.lower() not in ['select', 'choose', 'option', 'size', 'quantity'] and
                                    # Exclude common non-color words
                                    not any(exclude in text.lower() for exclude in [
                                        'sustainability', 'email', 'text', 'stores', 'plans', 'got', 'you', 'via',
                                        'dress', 'pump', 'knit', 'fit', 'details', 'and', 'we', 'have', 'big',
                                        'our', 'the', 'product', 'price', 'size', 'guide', 'help', 'final', 'sale',
                                        'shipping', 'returns', 'contact', 'about', 'careers', 'affiliates', 'faq',
                                        'sign', 'in', 'order', 'lookup', 'united', 'states', 'copyright', 'terms',
                                        'privacy', 'accessibility', 'sitemap', 'supply', 'chain', 'california',
                                        'maven', 'natasha', 'jamen', 'model', 'wearing', 'waist', 'hips', 'bust'
                                    ])):
                                    if text not in colors:
                                        colors.append(text)
                                        print(f"  ✓ Added color from text search: '{text}'")
                            except:
                                continue
                    except Exception as e:
                        print(f"General text search error: {e}")
                
                # Limit to reasonable number of colors (max 15)
                colors = colors[:15]
                        
                print(f"Reformation: Final result - Found {len(colors)} colors: {colors}")
            except Exception as e:
                print(f"Reformation color extraction error: {e}")
                pass
            
            # Get main product image
            main_image = ""
            try:
                img_selectors = [
                    "img[class*='product']",
                    "img[class*='main']",
                    "img[class*='hero']",
                    "img"
                ]
                for selector in img_selectors:
                    try:
                        img_elem = driver.find_element(By.CSS_SELECTOR, selector)
                        main_image = img_elem.get_attribute("src")
                        if main_image:
                            break
                    except:
                        continue
            except:
                pass
            
            driver.quit()
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Reformation'
            }
            
        except Exception as e:
            if 'driver' in locals():
                driver.quit()
            return {'error': f'Failed to extract Reformation product: {str(e)}'}
    
    def extract_abercrombie_product(self, url):
        """Extract product info from Abercrombie & Fitch."""
        try:
            driver = self.get_driver()
            driver.get(url)
            time.sleep(8)  # Give more time for dynamic content to load
            
            # Get product title
            title = ""
            try:
                title_selectors = [
                    "h1[data-testid='product-title']",
                    "h1.product-title",
                    "h1[class*='title']",
                    "h1"
                ]
                for selector in title_selectors:
                    try:
                        title_elem = driver.find_element(By.CSS_SELECTOR, selector)
                        title = title_elem.text.strip()
                        if title:
                            break
                    except:
                        continue
            except:
                pass
            
            # Get color variations - Abercrombie specific selectors
            colors = []
            try:
                # First, try to find the color selection area specifically
                # Look for swatch tile groups and color selection areas
                color_area_selectors = [
                    "[data-testid='swatch-tile-group']",  # Main swatch group
                    "[class*='swatch-tile-group']",       # Swatch tile group class
                    "[class*='color-selector']",          # Color selector area
                    "[class*='product-variant']",         # Product variant area
                    "[class*='variant-selector']",        # Variant selector area
                    "[class*='product-options']",          # Product options area
                    "[class*='product-attributes']",      # Product attributes area
                ]
                
                # Try to find the main color selection container first
                color_container = None
                for selector in color_area_selectors:
                    try:
                        containers = driver.find_elements(By.CSS_SELECTOR, selector)
                        for container in containers:
                            if container.is_displayed():
                                # Check if this container has color-related content
                                container_text = container.text.lower()
                                if any(keyword in container_text for keyword in ['color', 'select', 'brown', 'black', 'white', 'blue', 'red', 'green']):
                                    color_container = container
                                    print(f"Found color container with selector: {selector}")
                                    break
                        if color_container:
                            break
                    except:
                        continue
                
                # If we found a color container, focus on it
                if color_container:
                    # Look for color options within the container
                    container_selectors = [
                        "button",                        # Color selection buttons
                        "span",                          # Color name spans
                        "div",                           # Color name divs
                        "[class*='swatch']",            # Swatch elements
                        "[class*='option']",             # Option elements
                        "[class*='variant']",            # Variant elements
                        "[data-color]",                  # Elements with color data
                        "[data-variant]",                # Elements with variant data
                        "[data-value]",                  # Elements with value data
                        "[aria-label]",                  # Elements with aria labels
                        "[title]",                       # Elements with titles
                    ]
                    
                    for selector in container_selectors:
                        try:
                            color_elements = color_container.find_elements(By.CSS_SELECTOR, selector)
                            for elem in color_elements:
                                if not elem.is_displayed():
                                    continue
                                    
                                color_name = (
                                    elem.get_attribute("title") or 
                                    elem.get_attribute("alt") or 
                                    elem.get_attribute("aria-label") or
                                    elem.get_attribute("data-color") or
                                    elem.get_attribute("data-variant") or
                                    elem.get_attribute("data-value") or
                                    elem.get_attribute("data-testid") or
                                    elem.text.strip()
                                )
                                
                                # Enhanced filtering for actual color names
                                if (color_name and 
                                    len(color_name) < 50 and 
                                    len(color_name) > 1 and
                                    color_name.lower() not in ['select', 'choose', 'option', 'size', 'quantity', 'add to cart', 'buy now', 'view', 'details', 'more', 'less', 'image', 'photo', 'picture'] and
                                    not any(exclude in color_name.lower() for exclude in [
                                        '©', 'abercrombie', '2025', 'privacy', 'terms', 'contact', 'help', 
                                        'shipping', 'returns', 'sign', 'bag', 'search', 'menu', 'cart',
                                        'footer', 'header', 'nav', 'copyright', 'all rights reserved',
                                        'sponsored', 'advertisement', 'promotion', 'sale', 'discount',
                                        'review', 'rating', 'star', 'customer', 'feedback', 'free shipping',
                                        'size guide', 'add to bag', 'wishlist', 'share', 'swatch', 'tile',
                                        'group', 'borderless', 'tertiary', 'light', 'square', 'subcopy',
                                        'grid', 'secondary', 'original', 'member', 'primary', 'discount',
                                        'product-price-text-wrapper', 'member', 'original', 'discount'
                                    ]) and
                                    not color_name.isdigit() and
                                    not color_name.startswith('http') and
                                    not color_name.endswith('.html') and
                                    not color_name.endswith('.com') and
                                    not color_name.startswith('$') and  # Exclude prices
                                    not color_name.startswith('+') and  # Exclude size indicators
                                    # STRICT color validation - must contain actual color words
                                    any(color_word in color_name.lower() for color_word in [
                                        'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                        'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream',
                                        'coral', 'mint', 'lavender', 'rose', 'gold', 'silver', 'bronze',
                                        'maroon', 'burgundy', 'teal', 'turquoise', 'olive', 'khaki',
                                        'denim', 'charcoal', 'ivory', 'pearl', 'champagne', 'copper',
                                        'platinum', 'amber', 'crimson', 'emerald', 'sapphire', 'ruby',
                                        'sage', 'forest', 'midnight', 'camel', 'taupe', 'blush', 'sage',
                                        'moss', 'rust', 'wine', 'berry', 'coral', 'peach', 'apricot',
                                        'sand', 'stone', 'ash', 'slate', 'ink', 'jet', 'snow', 'bone'
                                    ])):
                                    
                                    # Clean up the color name
                                    color_name = color_name.strip().replace('Color:', '').replace('color:', '').replace('Colour:', '').replace('colour:', '')
                                    if color_name and color_name not in colors:
                                        colors.append(color_name)
                                        print(f"  ✓ Added color from container: '{color_name}'")
                        except Exception as selector_error:
                            print(f"Error with container selector '{selector}': {selector_error}")
                            continue
                
                # If we didn't find colors in a specific container, try the general approach
                if not colors:
                    print("No colors found in container, trying general approach...")
                    # Abercrombie-specific color selectors - focus on actual color selection elements
                    color_selectors = [
                        # Try to find actual color selection elements first
                        "[data-testid*='color']",        # Any color test IDs
                        "[data-testid*='Color']",        # Any Color test IDs (capitalized)
                        "[aria-label*='color']",         # Any color aria-labels
                        "[aria-label*='Color']",         # Any Color aria-labels (capitalized)
                        "[title*='color']",              # Any color titles
                        "[title*='Color']",              # Any Color titles (capitalized)
                        
                        # Look for color swatch/option elements
                        "[class*='color-swatch']",       # Color swatch classes
                        "[class*='color-option']",       # Color option classes
                        "[class*='ColorSwatch']",        # Capitalized color swatch
                        "[class*='ColorOption']",         # Capitalized color option
                        "[class*='swatch'][class*='color']",  # Swatch with color
                        "[class*='option'][class*='color']",  # Option with color
                        
                        # Look for variant elements that might contain colors
                        "[class*='variant'][class*='color']",  # Variant with color
                        "[class*='product-variant']",    # Product variant
                        "[class*='variant-selector']",   # Variant selector
                        
                        # Look for buttons and interactive elements
                        "button[class*='color']",        # Color buttons
                        "button[class*='swatch']",        # Swatch buttons
                        "button[class*='variant']",      # Variant buttons
                        "[role='button'][class*='color']",  # Role-based color buttons
                        "[role='option'][class*='color']",  # Role-based color options
                        
                        # Look for spans and divs that might contain color names
                        "span[class*='color']",          # Color spans
                        "div[class*='color']",           # Color divs
                        "li[class*='color']",            # Color list items
                        
                        # Additional patterns for Abercrombie
                        "[data-color]",                  # Elements with color data
                        "[data-variant]",                # Elements with variant data
                        "[data-value]",                  # Elements with value data
                        
                        # Fallback - look for any elements that might contain color text
                        "button",                        # Any button for text checking
                        "span",                          # Any span for text checking
                        "div",                           # Any div for text checking
                        "li"                            # Any list item for text checking
                    ]
                
                    print(f"Abercrombie: Trying {len(color_selectors)} selectors...")
                    
                    for i, selector in enumerate(color_selectors):
                        try:
                            color_elements = driver.find_elements(By.CSS_SELECTOR, selector)
                            print(f"Selector {i+1} '{selector}': found {len(color_elements)} elements")
                            
                            for elem in color_elements:
                                # Skip if element is not visible
                                if not elem.is_displayed():
                                    continue
                                    
                                color_name = (
                                    elem.get_attribute("title") or 
                                    elem.get_attribute("alt") or 
                                    elem.get_attribute("aria-label") or
                                    elem.get_attribute("data-color") or
                                    elem.get_attribute("data-variant") or
                                    elem.get_attribute("data-value") or
                                    elem.get_attribute("data-testid") or
                                    elem.text.strip()
                                )
                                
                                print(f"  Found text: '{color_name}'")
                                
                                # Enhanced filtering for Abercrombie - be more strict about actual colors
                                if (color_name and 
                                    len(color_name) < 50 and 
                                    len(color_name) > 1 and
                                    color_name.lower() not in ['select', 'choose', 'option', 'size', 'quantity', 'add to cart', 'buy now', 'view', 'details', 'more', 'less', 'image', 'photo', 'picture'] and
                                    not any(exclude in color_name.lower() for exclude in [
                                        '©', 'abercrombie', '2025', 'privacy', 'terms', 'contact', 'help', 
                                        'shipping', 'returns', 'sign', 'bag', 'search', 'menu', 'cart',
                                        'footer', 'header', 'nav', 'copyright', 'all rights reserved',
                                        'sponsored', 'advertisement', 'promotion', 'sale', 'discount',
                                        'review', 'rating', 'star', 'customer', 'feedback', 'free shipping',
                                        'size guide', 'add to bag', 'wishlist', 'share', 'swatch', 'tile',
                                        'group', 'borderless', 'tertiary', 'light', 'square', 'subcopy',
                                        'grid', 'secondary', 'original', 'member', 'primary', 'discount'
                                    ]) and
                                    not color_name.isdigit() and
                                    not color_name.startswith('http') and
                                    not color_name.endswith('.html') and
                                    not color_name.endswith('.com') and
                                    not color_name.startswith('$') and  # Exclude prices
                                    not color_name.startswith('+') and  # Exclude size indicators
                                    # STRICT color validation - must contain actual color words
                                    any(color_word in color_name.lower() for color_word in [
                                        'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                        'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream',
                                        'coral', 'mint', 'lavender', 'rose', 'gold', 'silver', 'bronze',
                                        'maroon', 'burgundy', 'teal', 'turquoise', 'olive', 'khaki',
                                        'denim', 'charcoal', 'ivory', 'pearl', 'champagne', 'copper',
                                        'platinum', 'amber', 'crimson', 'emerald', 'sapphire', 'ruby',
                                        'sage', 'forest', 'midnight', 'camel', 'taupe', 'blush', 'sage',
                                        'moss', 'rust', 'wine', 'berry', 'coral', 'peach', 'apricot',
                                        'sand', 'stone', 'ash', 'slate', 'ink', 'jet', 'snow', 'bone'
                                    ])):
                                    
                                    # Clean up the color name
                                    color_name = color_name.strip().replace('Color:', '').replace('color:', '').replace('Colour:', '').replace('colour:', '')
                                    if color_name and color_name not in colors:
                                        colors.append(color_name)
                                        print(f"  ✓ Added color: '{color_name}'")
                        except Exception as selector_error:
                            print(f"Error with selector '{selector}': {selector_error}")
                            continue
                    
                    # If we still don't have colors, try a more general approach
                    if not colors:
                        print("No colors found with specific selectors, trying general approach...")
                        try:
                            # Look for any buttons or spans that might contain color names
                            general_elements = driver.find_elements(By.CSS_SELECTOR, "button, span, div, li")
                            for elem in general_elements[:100]:  # Limit to first 100 elements
                                if not elem.is_displayed():
                                    continue
                                    
                                text = elem.text.strip()
                                if (text and 
                                    len(text) < 30 and 
                                    len(text) > 1 and
                                    any(color_word in text.lower() for color_word in [
                                        'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                        'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream'
                                    ]) and
                                    text.lower() not in ['select', 'choose', 'option', 'size', 'quantity'] and
                                    not any(exclude in text.lower() for exclude in [
                                        'add to cart', 'buy now', 'size guide', 'wishlist', 'share'
                                    ])):
                                    if text not in colors:
                                        colors.append(text)
                                        print(f"  ✓ Added general color: '{text}'")
                        except Exception as e:
                            print(f"General color search error: {e}")
                
                # Limit to reasonable number of colors (max 15)
                colors = colors[:15]
                        
                print(f"Abercrombie: Final result - Found {len(colors)} colors: {colors}")
            except Exception as e:
                print(f"Abercrombie color extraction error: {e}")
                pass
            
            # Get main product image
            main_image = ""
            try:
                img_selectors = [
                    "img[data-testid='product-image']",
                    "img[class*='product-image']",
                    "img[class*='main-image']",
                    "img[class*='hero-image']",
                    "img"
                ]
                for selector in img_selectors:
                    try:
                        img_elem = driver.find_element(By.CSS_SELECTOR, selector)
                        main_image = img_elem.get_attribute("src")
                        if main_image:
                            break
                    except:
                        continue
            except:
                pass
            
            driver.quit()
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Abercrombie & Fitch'
            }
            
        except Exception as e:
            if 'driver' in locals():
                driver.quit()
            return {'error': f'Failed to extract Abercrombie product: {str(e)}'}
    
    def extract_generic_product(self, url):
        try:
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to find product title
            title = ""
            title_selectors = [
                'h1[class*="product"]',
                'h1[class*="title"]',
                '.product-title',
                '.product-name',
                'h1'
            ]
            
            for selector in title_selectors:
                try:
                    title_elem = soup.select_one(selector)
                    if title_elem:
                        title = title_elem.text.strip()
                        break
                except:
                    continue
            
            # Try to find color variations with more specific selectors for actual product colors
            colors = []
            color_selectors = [
                # Specific color-related selectors
                '[class*="color-swatch"]',  # Color swatch elements
                '[class*="color-option"]',  # Color option elements
                '[class*="variant-color"]',  # Color variant elements
                '[class*="color-variant"]',  # Alternative color variant
                '[data-color]',  # Elements with color data
                '[data-variant]',  # Elements with variant data
                '[data-value]',  # Elements with value data
                'button[title*="color"]',  # Buttons with color in title
                'button[aria-label*="color"]',  # Buttons with color in aria-label
                '.swatch[title]',  # Swatch elements with titles
                '.color-selector button',  # Color selector buttons
                '.variant-selector button',  # Variant selector buttons
                '[class*="color"] button',  # Buttons within color elements
                '[class*="swatch"] button',  # Buttons within swatch elements
                
                # More general selectors for different e-commerce platforms
                'button[class*="color"]',  # Color buttons
                'span[class*="color"]',  # Color spans
                'div[class*="color"]',  # Color divs
                'li[class*="color"]',  # Color list items
                'a[class*="color"]',  # Color links
                
                # Variation and option selectors
                '[class*="variation"] button',  # Variation buttons
                '[class*="option"] button',  # Option buttons
                '[class*="choice"] button',  # Choice buttons
                '[class*="selection"] button',  # Selection buttons
                
                # Data attribute selectors
                '[data-attribute="color"]',  # Color attribute elements
                '[data-attribute="Color"]',  # Color attribute elements (capitalized)
                '[data-name*="color"]',  # Elements with color in data-name
                '[data-label*="color"]',  # Elements with color in data-label
                
                # Role-based selectors
                '[role="button"][aria-label*="color"]',  # Role-based color buttons
                '[role="option"][aria-label*="color"]',  # Role-based color options
                
                # Text-based selectors (will be handled in general approach)
                'button',  # Any button for text checking
                'span',    # Any span for text checking
                
                # General fallback selectors (more restrictive)
                'button[class*="swatch"]',  # Swatch buttons
                'span[class*="swatch"]',    # Swatch spans
                'div[class*="swatch"]',     # Swatch divs
                'button[class*="variant"]', # Variant buttons
                'span[class*="variant"]',   # Variant spans
                'div[class*="variant"]'    # Variant divs
            ]
            
            print(f"Generic: Trying {len(color_selectors)} selectors...")
            
            for i, selector in enumerate(color_selectors):
                try:
                    color_elements = soup.select(selector)
                    print(f"Selector {i+1} '{selector}': found {len(color_elements)} elements")
                    
                    for elem in color_elements:
                        # Try multiple ways to extract color name
                        color_text = (
                            elem.get('title') or 
                            elem.get('alt') or 
                            elem.get('aria-label') or 
                            elem.get('data-color') or
                            elem.get('data-variant') or
                            elem.get('data-value') or
                            elem.text.strip()
                        )
                        
                        print(f"  Found text: '{color_text}'")
                        
                        # More lenient filtering - focus on excluding obvious non-colors
                        if (color_text and 
                            len(color_text) < 50 and 
                            len(color_text) > 1 and
                            color_text.lower() not in ['select', 'choose', 'option', 'size', 'quantity', 'add to cart', 'buy now', 'view', 'details', 'more', 'less', 'image', 'photo', 'picture'] and
                            not any(exclude in color_text.lower() for exclude in [
                                '©', 'reformation', '2025', 'privacy', 'terms', 'contact', 'help', 
                                'shipping', 'returns', 'sign', 'bag', 'search', 'menu', 'cart',
                                'footer', 'header', 'nav', 'copyright', 'all rights reserved',
                                'final sale', 'help', 'size guide', 'quantity', 'add to bag',
                                'sponsored', 'advertisement', 'promotion', 'sale', 'discount',
                                'review', 'rating', 'star', 'customer', 'feedback', 'prime', 'free shipping'
                            ]) and
                            not color_text.isdigit() and
                            not color_text.startswith('http') and
                            not color_text.endswith('.html') and
                            not color_text.endswith('.com') and
                            # More lenient color validation - allow any reasonable text that could be a color
                            (any(color_word in color_text.lower() for color_word in [
                                'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream',
                                'coral', 'mint', 'lavender', 'rose', 'gold', 'silver', 'bronze',
                                'maroon', 'burgundy', 'teal', 'turquoise', 'olive', 'khaki',
                                'denim', 'charcoal', 'ivory', 'pearl', 'champagne', 'copper',
                                'platinum', 'amber', 'crimson', 'emerald', 'sapphire', 'ruby'
                            ]) or
                            # Allow any reasonable text pattern
                            (re.match(r'^[A-Za-z\s\-]+$', color_text.strip()) and 
                             len(color_text.strip()) <= 30 and
                             len(color_text.strip()) >= 2))):
                            
                            # Clean up the color name
                            color_text = color_text.replace('Color:', '').replace('color:', '').replace('Colour:', '').replace('colour:', '').strip()
                            if color_text and color_text not in colors:
                                colors.append(color_text)
                                print(f"  ✓ Added color: '{color_text}'")
                except Exception as selector_error:
                    print(f"Error with selector '{selector}': {selector_error}")
                    continue
            
            # If we still don't have colors, try a more general approach
            if not colors:
                print("No colors found with specific selectors, trying general approach...")
                try:
                    # Look for any elements that might contain color names
                    general_elements = soup.select("button, span, div, a")
                    for elem in general_elements[:100]:  # Limit to first 100 elements
                        text = elem.text.strip()
                        if (text and 
                            len(text) < 30 and 
                            len(text) > 1 and
                            any(color_word in text.lower() for color_word in [
                                'black', 'white', 'red', 'blue', 'green', 'yellow', 'pink', 'purple', 
                                'orange', 'brown', 'gray', 'grey', 'beige', 'navy', 'tan', 'cream'
                            ]) and
                            text.lower() not in ['select', 'choose', 'option', 'size', 'quantity']):
                            if text not in colors:
                                colors.append(text)
                                print(f"  ✓ Added general color: '{text}'")
                except Exception as e:
                    print(f"General color search error: {e}")
            
            # Remove duplicates and limit to reasonable number
            colors = list(set(colors))[:15]
            
            print(f"Generic extractor: Found {len(colors)} colors: {colors}")
            
            # Don't add fallback colors - only use what's actually on the page
            # If no colors found, return empty list
            
            # Try to find main product image
            main_image = ""
            img_selectors = [
                'img[class*="product"]',
                'img[class*="main"]',
                '.product-image img',
                '.main-image img'
            ]
            
            for selector in img_selectors:
                try:
                    img_elem = soup.select_one(selector)
                    if img_elem:
                        main_image = img_elem.get('src') or img_elem.get('data-src')
                        if main_image:
                            if not main_image.startswith('http'):
                                main_image = urljoin(url, main_image)
                            break
                except:
                    continue
            
            return {
                'title': title,
                'colors': colors,
                'main_image': main_image,
                'url': url,
                'platform': 'Generic'
            }
            
        except Exception as e:
            return {'error': f'Failed to extract generic product: {str(e)}'}
    
    def download_image(self, image_url):
        """Download image from URL and convert to numpy array."""
        try:
            response = self.session.get(image_url, timeout=10)
            if response.status_code == 200:
                image = Image.open(io.BytesIO(response.content))
                return np.array(image)
            else:
                return None
        except Exception as e:
            print(f"Failed to download image: {str(e)}")
            return None
    
    def analyze_product_colors(self, product_info, person_colors, color_analyzer):
        """Analyze all available colors for a product and recommend the best one."""
        print(f"=== ANALYZE_PRODUCT_COLORS CALLED ===")
        print(f"Product info keys: {list(product_info.keys())}")
        print(f"Person colors count: {len(person_colors)}")
        
        if 'error' in product_info:
            print(f"Error in product_info: {product_info['error']}")
            return {'error': product_info['error']}
        
        # First, analyze the person's skin tone to get personal characteristics
        skin_tone = color_analyzer.analyze_skin_tone(person_colors)
        personal_characteristics = color_analyzer.get_personal_color_characteristics(skin_tone)
        
        results = {
            'product_info': product_info,
            'personal_characteristics': personal_characteristics,
            'color_analysis': [],
            'recommendations': []
        }
        
        # Use actual product colors instead of synthetic ones
        product_colors = product_info.get('colors', [])
        print(f"DEBUG: Product info keys: {list(product_info.keys())}")
        print(f"DEBUG: Raw product colors: {product_colors}")
        
        # If we have actual product colors, use ONLY those (don't pad with synthetic)
        if product_colors and len(product_colors) > 0:
            print(f"Using {len(product_colors)} actual product colors: {product_colors}")
            # Use ALL actual product colors, don't limit to 10
            colors_to_analyze = []
            for color_name in product_colors:
                rgb_value = self.get_color_rgb(color_name)
                colors_to_analyze.append((color_name, rgb_value))
            
            # If we still have too many colors, limit to top 15 most relevant ones
            if len(colors_to_analyze) > 15:
                print(f"Limiting from {len(colors_to_analyze)} to 15 colors")
                colors_to_analyze = colors_to_analyze[:15]
        else:
            print("No product colors found - returning empty results")
            # Don't provide fallback colors - only show actual website colors
            results['color_options'] = []
            results['overall_score'] = 0
            results['rating'] = 'No colors found'
            results['recommendation'] = 'No color options were found for this product on the website.'
            results['compatibility_scores'] = []
            return results
        
        print(f"Total colors to analyze: {len(colors_to_analyze)}")
        
        # Analyze each color variation
        for color_name, color_rgb in colors_to_analyze:
            # Create a synthetic image with the color
            synthetic_image = self.create_synthetic_color_image(color_rgb)
            clothing_colors = color_analyzer.extract_dominant_colors(synthetic_image)
            
            # Format clothing colors properly for analysis
            formatted_clothing_colors = [np.array(color_rgb)]  # Use the original RGB color
            
            analysis = color_analyzer.analyze_color_compatibility(person_colors, formatted_clothing_colors)
            
            results['color_analysis'].append({
                'color_name': color_name,
                'image_url': product_info.get('main_image', ''),
                'analysis': analysis
            })
        
        # Sort colors by score and provide recommendations
        if results['color_analysis']:
            sorted_colors = sorted(
                results['color_analysis'], 
                key=lambda x: x['analysis']['overall_score'], 
                reverse=True
            )
            
            best_color = sorted_colors[0]
            results['recommendations'] = {
                'best_color': best_color['color_name'],
                'best_score': best_color['analysis']['overall_score'],
                'best_rating': best_color['analysis']['rating'],
                'all_colors_ranked': [
                    {
                        'color': color['color_name'],
                        'score': color['analysis']['overall_score'],
                        'rating': color['analysis']['rating']
                    }
                    for color in sorted_colors
                ]
            }
            
            # Add color_options for frontend compatibility with detailed explanations
            # Remove duplicates by color name
            seen_colors = set()
            unique_colors = []
            for color in sorted_colors:
                if color['color_name'] not in seen_colors:
                    seen_colors.add(color['color_name'])
                    unique_colors.append(color)
            
            results['color_options'] = []
            for i, color in enumerate(unique_colors):
                color_rgb = self.get_color_rgb(color['color_name'])
                explanation = self.generate_color_explanation(
                    color['color_name'], 
                    color['analysis']['overall_score'],
                    personal_characteristics
                )
                
                results['color_options'].append({
                    'name': color['color_name'],
                    'score': color['analysis']['overall_score'],
                    'hex': self.rgb_to_hex(color_rgb),
                    'rating': color['analysis']['rating'],
                    'explanation': explanation,
                    'rank': i + 1
                })
            
            # Add overall compatibility score based on best color
            results['overall_score'] = best_color['analysis']['overall_score']
            results['rating'] = best_color['analysis']['rating']
            
            # Create detailed recommendation with explanation
            best_explanation = self.generate_color_explanation(
                best_color['color_name'], 
                best_color['analysis']['overall_score'],
                personal_characteristics
            )
            results['recommendation'] = f"The {best_color['color_name']} color is the best match for your skin tone. {best_explanation}"
            
            # Generate compatibility factors based on personal characteristics
            factors = self.generate_compatibility_factors(best_color['color_name'], personal_characteristics)
            
            results['compatibility_scores'] = [{
                'score': best_color['analysis']['overall_score'],
                'rating': best_color['analysis']['rating'],
                'color': best_color['color_name'],
                'factors': factors
            }]
        else:
            # If no color analysis, create empty color_options
            results['color_options'] = []
            results['overall_score'] = 0
            results['rating'] = 'Unknown'
            results['recommendation'] = 'No color analysis available.'
            results['compatibility_scores'] = []
        
        print(f"=== SHOPPING ANALYZER RESULTS ===")
        print(f"Results keys: {list(results.keys())}")
        print(f"Color options count: {len(results.get('color_options', []))}")
        if results.get('color_options'):
            print(f"First color option: {results['color_options'][0]}")
        
        return results
    
    def generate_synthetic_colors(self, detected_colors):
        """Generate synthetic color variations based on detected colors or common options."""
        synthetic_colors = {}
        
        # Always include common clothing colors as base options
        common_colors = {
            'Black': [0, 0, 0],
            'White': [255, 255, 255],
            'Navy Blue': [0, 32, 96],
            'Red': [220, 20, 60],
            'Green': [34, 139, 34],
            'Yellow': [255, 255, 0],
            'Pink': [255, 192, 203],
            'Purple': [128, 0, 128],
            'Orange': [255, 165, 0],
            'Brown': [139, 69, 19],
            'Gray': [128, 128, 128],
            'Beige': [245, 245, 220]
        }
        
        # Start with common colors
        synthetic_colors = common_colors.copy()
        
        # If we have detected colors, add them too
        if detected_colors:
            for color_name in detected_colors:
                # Map color names to RGB values
                rgb_value = self.get_color_rgb(color_name)
                synthetic_colors[color_name] = rgb_value
        
        return synthetic_colors
    
    def get_color_rgb(self, color_name):
        """Convert color name to RGB values."""
        color_mapping = {
            'black': [0, 0, 0],
            'white': [255, 255, 255],
            'red': [220, 20, 60],
            'blue': [0, 0, 255],
            'green': [34, 139, 34],
            'yellow': [255, 255, 0],
            'pink': [255, 192, 203],
            'purple': [128, 0, 128],
            'orange': [255, 165, 0],
            'brown': [139, 69, 19],
            'gray': [128, 128, 128],
            'grey': [128, 128, 128],
            'beige': [245, 245, 220],
            'navy': [0, 32, 96],
            'navy blue': [0, 32, 96],
            'light blue': [173, 216, 230],
            'dark blue': [0, 0, 139],
            'light green': [144, 238, 144],
            'dark green': [0, 100, 0],
            'light pink': [255, 182, 193],
            'dark red': [139, 0, 0],
            'cream': [255, 253, 208],
            'tan': [210, 180, 140],
            'olive': [128, 128, 0],
            'maroon': [128, 0, 0],
            'burgundy': [128, 0, 32],
            'coral': [255, 127, 80],
            'teal': [0, 128, 128],
            'turquoise': [64, 224, 208],
            'lavender': [230, 230, 250],
            'mint': [245, 255, 250],
            'rose': [255, 228, 225],
            'gold': [255, 215, 0],
            'silver': [192, 192, 192],
            'charcoal': [54, 69, 79],
            'camel': [193, 154, 107],
            'khaki': [240, 230, 140],
            'denim': [21, 96, 189],
            'indigo': [75, 0, 130],
            'violet': [238, 130, 238],
            'magenta': [255, 0, 255],
            'cyan': [0, 255, 255],
            'lime': [50, 205, 50],
            'amber': [255, 191, 0],
            'crimson': [220, 20, 60],
            'scarlet': [255, 36, 0],
            'emerald': [31, 78, 47],
            'sapphire': [15, 82, 186],
            'ruby': [155, 17, 30],
            'pearl': [240, 234, 214],
            'ivory': [255, 255, 240],
            'champagne': [247, 231, 206],
            'copper': [184, 115, 51],
            'bronze': [205, 127, 50],
            'platinum': [229, 228, 226],
            # Reformation-specific colors
            'chianti': [128, 0, 32],  # Deep red wine color
            'camel': [193, 154, 107],  # Light brown
            'dachshund': [139, 69, 19]  # Brown (like the dog breed)
        }
        
        # Normalize color name for matching
        normalized_name = color_name.lower().strip()
        
        # Try exact match first
        if normalized_name in color_mapping:
            return color_mapping[normalized_name]
        
        # Try partial matches
        for key, value in color_mapping.items():
            if key in normalized_name or normalized_name in key:
                return value
        
        # Default to a neutral gray if no match found
        return [128, 128, 128]
    
    def rgb_to_hex(self, rgb_color):
        """Convert RGB color to hex format."""
        if isinstance(rgb_color, list) and len(rgb_color) >= 3:
            r, g, b = int(rgb_color[0]), int(rgb_color[1]), int(rgb_color[2])
            return f"#{r:02x}{g:02x}{b:02x}"
        return "#808080"  # Default gray
    
    def generate_color_explanation(self, color_name, score, personal_characteristics):
        """Generate detailed explanation for why a color works with the person's skin tone."""
        season = personal_characteristics.get('color_season', 'Unknown')
        undertone = personal_characteristics.get('undertone', 'Unknown')
        depth = personal_characteristics.get('depth', 'Unknown')
        saturation = personal_characteristics.get('saturation', 'Unknown')
        
        # Color-specific explanations based on personal characteristics
        explanations = {
            'Black': {
                'Spring': "Black can be too harsh for your light, warm Spring coloring. It may wash you out.",
                'Summer': "Black works well with your cool Summer undertones, creating elegant contrast.",
                'Autumn': "Black provides good contrast with your warm Autumn coloring, but softer dark colors might be better.",
                'Winter': "Black is ideal for your high-contrast Winter coloring, creating dramatic elegance.",
                'default': "Black provides strong contrast and sophistication."
            },
            'White': {
                'Spring': "Pure white can be too stark for your warm Spring coloring. Cream or off-white would be better.",
                'Summer': "White works beautifully with your cool Summer undertones, creating a fresh, clean look.",
                'Autumn': "Pure white may be too harsh for your warm Autumn coloring. Ivory or cream would complement you better.",
                'Winter': "White creates stunning contrast with your Winter coloring, emphasizing your natural clarity.",
                'default': "White provides clean, fresh contrast."
            },
            'Navy Blue': {
                'Spring': "Navy can work with your Spring coloring, but brighter blues would be more flattering.",
                'Summer': "Navy is excellent for your cool Summer undertones, providing sophisticated depth.",
                'Autumn': "Navy works well with your warm Autumn coloring, creating rich contrast.",
                'Winter': "Navy is ideal for your Winter coloring, providing strong, elegant contrast.",
                'default': "Navy offers sophisticated depth and versatility."
            },
            'Red': {
                'Spring': "Bright, warm reds complement your Spring coloring beautifully, enhancing your natural warmth.",
                'Summer': "Cool, muted reds work better with your Summer undertones than bright red.",
                'Autumn': "Rich, warm reds are ideal for your Autumn coloring, enhancing your natural warmth.",
                'Winter': "Bright, true reds create stunning contrast with your Winter coloring.",
                'default': "Red adds energy and confidence to your look."
            },
            'Green': {
                'Spring': "Fresh, bright greens complement your Spring coloring, enhancing your natural vibrancy.",
                'Summer': "Cool, muted greens work well with your Summer undertones.",
                'Autumn': "Rich, warm greens are ideal for your Autumn coloring, enhancing your natural warmth.",
                'Winter': "Deep, cool greens create elegant contrast with your Winter coloring.",
                'default': "Green brings natural harmony and balance."
            },
            'Yellow': {
                'Spring': "Bright, warm yellows are ideal for your Spring coloring, enhancing your natural radiance.",
                'Summer': "Yellow can be challenging for Summer coloring. Soft, muted yellows work better.",
                'Autumn': "Golden yellows complement your Autumn coloring beautifully.",
                'Winter': "Bright yellow can work with your Winter coloring, but cooler tones might be better.",
                'default': "Yellow adds brightness and optimism to your look."
            },
            'Pink': {
                'Spring': "Warm, bright pinks complement your Spring coloring beautifully.",
                'Summer': "Cool, muted pinks are ideal for your Summer undertones.",
                'Autumn': "Warm, muted pinks work well with your Autumn coloring.",
                'Winter': "Bright, cool pinks create beautiful contrast with your Winter coloring.",
                'default': "Pink adds softness and femininity to your look."
            },
            'Purple': {
                'Spring': "Bright, warm purples can work with your Spring coloring.",
                'Summer': "Cool, muted purples are excellent for your Summer undertones.",
                'Autumn': "Rich, warm purples complement your Autumn coloring beautifully.",
                'Winter': "Deep, cool purples create elegant contrast with your Winter coloring.",
                'default': "Purple adds sophistication and creativity to your look."
            },
            'Orange': {
                'Spring': "Bright, warm oranges are ideal for your Spring coloring.",
                'Summer': "Orange can be challenging for Summer coloring. Soft, muted oranges work better.",
                'Autumn': "Rich, warm oranges are ideal for your Autumn coloring.",
                'Winter': "Orange can work with Winter coloring, but cooler tones might be better.",
                'default': "Orange adds warmth and energy to your look."
            },
            'Brown': {
                'Spring': "Light, warm browns work better with your Spring coloring than dark browns.",
                'Summer': "Cool, muted browns complement your Summer undertones.",
                'Autumn': "Rich, warm browns are ideal for your Autumn coloring.",
                'Winter': "Dark browns can work with your Winter coloring, providing sophisticated contrast.",
                'default': "Brown adds earthiness and stability to your look."
            },
            'Gray': {
                'Spring': "Gray can wash out your Spring coloring. Warmer grays work better.",
                'Summer': "Cool grays are ideal for your Summer undertones.",
                'Autumn': "Warm grays complement your Autumn coloring better than cool grays.",
                'Winter': "Cool grays create elegant contrast with your Winter coloring.",
                'default': "Gray provides sophisticated neutrality."
            },
            'Beige': {
                'Spring': "Warm beiges complement your Spring coloring beautifully.",
                'Summer': "Cool, muted beiges work well with your Summer undertones.",
                'Autumn': "Warm, rich beiges are ideal for your Autumn coloring.",
                'Winter': "Beige can work with Winter coloring, but deeper tones might be better.",
                'default': "Beige provides natural, understated elegance."
            }
        }
        
        # Get the explanation for this color
        color_explanations = explanations.get(color_name, {})
        if not color_explanations:
            # Generate dynamic explanation for unknown colors
            explanation = self.generate_dynamic_explanation(color_name, season, undertone, depth, saturation)
        else:
            explanation = color_explanations.get(season, color_explanations.get('default', f"This color works well with your {season} coloring."))
        
        # Add score-based context
        if score >= 1.0:
            score_context = "This color is perfect for your skin tone."
        elif score >= 0.8:
            score_context = "This color is an excellent match for your skin tone."
        elif score >= 0.6:
            score_context = "This color works well with your skin tone."
        elif score >= 0.4:
            score_context = "This color is okay for your skin tone, but not ideal."
        else:
            score_context = "This color may not be the best choice for your skin tone."
        
        return f"{explanation} {score_context}"
    
    def generate_compatibility_factors(self, color_name, personal_characteristics):
        """Generate specific compatibility factors for why a color works."""
        season = personal_characteristics.get('color_season', 'Unknown')
        undertone = personal_characteristics.get('undertone', 'Unknown')
        depth = personal_characteristics.get('depth', 'Unknown')
        saturation = personal_characteristics.get('saturation', 'Unknown')
        
        factors = []
        
        # Season-based factors
        if season == 'Autumn':
            factors.extend([
                f"The {color_name} color complements your warm Autumn undertones",
                f"This color enhances your natural warmth and depth",
                f"The {color_name} tone works harmoniously with your golden undertones"
            ])
        elif season == 'Spring':
            factors.extend([
                f"The {color_name} color brightens your light Spring complexion",
                f"This color enhances your natural radiance and warmth",
                f"The {color_name} tone complements your golden undertones"
            ])
        elif season == 'Summer':
            factors.extend([
                f"The {color_name} color harmonizes with your cool Summer undertones",
                f"This color enhances your natural coolness and clarity",
                f"The {color_name} tone works beautifully with your pink undertones"
            ])
        elif season == 'Winter':
            factors.extend([
                f"The {color_name} color creates striking contrast with your Winter coloring",
                f"This color enhances your natural clarity and depth",
                f"The {color_name} tone works powerfully with your cool undertones"
            ])
        
        # Color-specific factors
        color_lower = color_name.lower()
        if any(warm in color_lower for warm in ['red', 'orange', 'yellow', 'gold', 'amber', 'coral', 'peach', 'terracotta', 'rust', 'burgundy', 'maroon', 'brown', 'tan', 'beige', 'cream', 'custard']):
            factors.append(f"The warm {color_name} tone adds energy and vitality to your look")
        elif any(cool in color_lower for cool in ['blue', 'green', 'purple', 'violet', 'navy', 'teal', 'mint', 'sage', 'lavender', 'pink', 'rose', 'gray', 'silver']):
            factors.append(f"The cool {color_name} tone adds sophistication and elegance to your look")
        
        # Depth and saturation factors
        if depth == 'Deep':
            factors.append(f"The {color_name} color provides the depth and richness your coloring needs")
        elif depth == 'Light':
            factors.append(f"The {color_name} color brightens and lifts your light complexion")
        
        if saturation == 'High':
            factors.append(f"The vibrant {color_name} color matches your high-contrast coloring")
        elif saturation == 'Low':
            factors.append(f"The muted {color_name} color harmonizes with your soft coloring")
        
        return factors[:4]  # Limit to 4 factors for readability
    
    def generate_dynamic_explanation(self, color_name, season, undertone, depth, saturation):
        """Generate dynamic explanation for colors not in the predefined list."""
        # Color temperature analysis
        warm_colors = ['red', 'orange', 'yellow', 'gold', 'amber', 'coral', 'peach', 'terracotta', 'rust', 'burgundy', 'maroon', 'brown', 'tan', 'beige', 'cream', 'custard']
        cool_colors = ['blue', 'green', 'purple', 'violet', 'navy', 'teal', 'mint', 'sage', 'lavender', 'pink', 'rose', 'gray', 'silver']
        
        color_lower = color_name.lower()
        is_warm = any(warm in color_lower for warm in warm_colors)
        is_cool = any(cool in color_lower for cool in cool_colors)
        
        # Generate explanation based on color characteristics
        if is_warm:
            if season == 'Spring':
                return f"{color_name} is a warm color that complements your light, warm Spring coloring beautifully."
            elif season == 'Autumn':
                return f"{color_name} is ideal for your warm Autumn coloring, enhancing your natural warmth."
            elif season == 'Summer':
                return f"{color_name} is warm, which may clash with your cool Summer undertones."
            elif season == 'Winter':
                return f"{color_name} is warm, which may not provide enough contrast for your Winter coloring."
        elif is_cool:
            if season == 'Summer':
                return f"{color_name} is a cool color that works beautifully with your Summer undertones."
            elif season == 'Winter':
                return f"{color_name} provides excellent contrast with your Winter coloring."
            elif season == 'Spring':
                return f"{color_name} is cool, which may not enhance your warm Spring coloring."
            elif season == 'Autumn':
                return f"{color_name} is cool, which may clash with your warm Autumn undertones."
        else:
            # Neutral colors
            return f"{color_name} is a versatile color that works well with your {season} coloring."
    
    def create_synthetic_color_image(self, rgb_color):
        """Create a synthetic image with the specified color."""
        # Create a 100x100 image with the specified color
        height, width = 100, 100
        image = np.full((height, width, 3), rgb_color, dtype=np.uint8)
        return image
