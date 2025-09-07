import cv2
import numpy as np
from sklearn.cluster import KMeans
from collections import Counter
import colorsys

class ColorAnalyzer:
    def __init__(self):
        self.color_seasons = {
            'spring': {
                'warm': True,
                'light': True,
                'bright': True,
                'colors': ['coral', 'peach', 'golden yellow', 'mint green', 'light blue']
            },
            'summer': {
                'warm': False,
                'light': True,
                'bright': False,
                'colors': ['rose pink', 'lavender', 'powder blue', 'sage green', 'soft gray']
            },
            'autumn': {
                'warm': True,
                'light': False,
                'bright': False,
                'colors': ['terracotta', 'olive green', 'mustard yellow', 'brown', 'orange']
            },
            'winter': {
                'warm': False,
                'light': False,
                'bright': True,
                'colors': ['navy blue', 'emerald green', 'true red', 'black', 'white']
            }
        }
    
    def extract_clothing_colors(self, image, n_colors=5):
        """Extract clothing colors while avoiding background colors."""
        # Convert to HSV for better color analysis
        hsv_image = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        
        # Create a mask to focus on the center area (likely where clothing is)
        height, width = image.shape[:2]
        center_y, center_x = height // 2, width // 2
        
        # Create a mask for the center area (clothing is usually in the center)
        mask = np.zeros((height, width), dtype=np.uint8)
        center_size = min(height, width) // 2
        cv2.rectangle(mask, 
                     (center_x - center_size, center_y - center_size),
                     (center_x + center_size, center_y + center_size), 
                     255, -1)
        
        # Apply mask to focus on center area
        masked_image = cv2.bitwise_and(image, image, mask=mask)
        
        # Get non-zero pixels (clothing area)
        clothing_pixels = masked_image[mask > 0]
        
        if len(clothing_pixels) == 0:
            # Fallback to original method if no clothing pixels found
            return self.extract_dominant_colors(image, n_colors)
        
        # Use K-means on clothing pixels only
        kmeans = KMeans(n_clusters=n_colors, random_state=42)
        kmeans.fit(clothing_pixels)
        
        # Get the colors and their counts
        colors = kmeans.cluster_centers_.astype(int)
        labels = kmeans.labels_
        color_counts = Counter(labels)
        
        # Sort colors by frequency and filter out very light/white colors (likely background)
        sorted_colors = []
        for color, count in sorted(zip(colors, color_counts.values()), 
                                 key=lambda x: x[1], reverse=True):
            # Filter out very light colors that might be background
            if not (color[0] > 240 and color[1] > 240 and color[2] > 240):  # Not white/very light
                sorted_colors.append(color)
        
        # If we filtered out too many, add some back
        if len(sorted_colors) < 3:
            sorted_colors = [color for color, count in sorted(zip(colors, color_counts.values()), 
                                                           key=lambda x: x[1], reverse=True)]
        
        return sorted_colors[:n_colors]
    
    def extract_dominant_colors(self, image, n_colors=5):
        """Extract dominant colors from an image using K-means clustering."""
        # Reshape image to 2D array of pixels
        pixels = image.reshape(-1, 3)
        
        # Use K-means to find dominant colors
        kmeans = KMeans(n_clusters=n_colors, random_state=42)
        kmeans.fit(pixels)
        
        # Get the colors and their counts
        colors = kmeans.cluster_centers_.astype(int)
        labels = kmeans.labels_
        color_counts = Counter(labels)
        
        # Sort colors by frequency
        sorted_colors = sorted(zip(colors, color_counts.values()), 
                             key=lambda x: x[1], reverse=True)
        
        return [color for color, count in sorted_colors]
    
    def rgb_to_hsv(self, rgb_color):
        """Convert RGB color to HSV."""
        r, g, b = rgb_color[0] / 255.0, rgb_color[1] / 255.0, rgb_color[2] / 255.0
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        return h * 360, s * 100, v * 100  # Convert to degrees and percentages
    
    def analyze_skin_tone(self, colors):
        """Analyze skin tone from dominant colors."""
        # Look for skin-like colors (warm, medium saturation)
        skin_colors = []
        for color in colors:
            h, s, v = self.rgb_to_hsv(color)
            
            # Expanded skin tone ranges to be more inclusive
            # Include more variations of skin tones
            if ((0 <= h <= 60 or 300 <= h <= 360) and 5 <= s <= 80 and 20 <= v <= 95):
                skin_colors.append((h, s, v))
        
        if not skin_colors:
            # If no skin colors detected, try to use the most dominant color
            # that could be skin-like
            for color in colors:
                h, s, v = self.rgb_to_hsv(color)
                if v > 30 and s < 80:  # Reasonable brightness and not too saturated
                    skin_colors.append((h, s, v))
                    break
        
        if not skin_colors:
            return None
        
        # Calculate average skin tone characteristics
        avg_h = np.mean([c[0] for c in skin_colors])
        avg_s = np.mean([c[1] for c in skin_colors])
        avg_v = np.mean([c[2] for c in skin_colors])
        
        # Determine undertone
        if 0 <= avg_h <= 50:       # yellow, peach, golden tones
            undertone = 'warm'
        elif 160 <= avg_h <= 300:  # blue/purple tones
            undertone = 'cool'
        else:                      # neutral/olive range
            undertone = 'neutral'

        
        # Determine depth
        if avg_v > 65:
            depth = 'light'
        elif avg_v < 35:
            depth = 'deep'
        else:
            depth = 'medium'
        
        return {
            'undertone': undertone,
            'depth': depth,
            'hue': float(avg_h),
            'saturation': float(avg_s),
            'value': float(avg_v)
        }
    
    def analyze_clothing_colors(self, colors):
        """Analyze clothing colors."""
        clothing_analysis = []
        
        for color in colors:
            h, s, v = self.rgb_to_hsv(color)
            
            # Determine color characteristics
            if h < 15 or h > 345:
                hue_category = 'warm'
            else:
                hue_category = 'cool'
            
            if v > 70:
                value_category = 'light'
            elif v < 40:
                value_category = 'dark'
            else:
                value_category = 'medium'
            
            if s > 60:
                saturation_category = 'bright'
            elif s < 30:
                saturation_category = 'muted'
            else:
                saturation_category = 'medium'
            
            clothing_analysis.append({
                'color': color,
                'hue': h,
                'saturation': s,
                'value': v,
                'hue_category': hue_category,
                'value_category': value_category,
                'saturation_category': saturation_category
            })
        
        return clothing_analysis
    
    def calculate_color_harmony(self, skin_tone, clothing_color):
        """Calculate color harmony score between skin tone and clothing color."""
        if not skin_tone:
            return 0.5, ["Unable to detect skin tone from the provided image"]  # Neutral score if no skin tone detected
        
        # Get skin tone characteristics
        skin_h, skin_s, skin_v = skin_tone['hue'], skin_tone['saturation'], skin_tone['value']
        skin_undertone = skin_tone['undertone']
        skin_depth = skin_tone['depth']
        
        # Get clothing color characteristics
        cloth_h, cloth_s, cloth_v = clothing_color['hue'], clothing_color['saturation'], clothing_color['value']
        cloth_hue_cat = clothing_color['hue_category']
        cloth_value_cat = clothing_color['value_category']
        cloth_sat_cat = clothing_color['saturation_category']
        
        score = 0.0
        factors = []
        
        # Factor 1: Undertone compatibility (40% weight)
        if skin_undertone == cloth_hue_cat:
            score += 0.4
            factors.append("✓ Undertone match: Your warm skin tone works well with warm colors")
        elif skin_undertone != cloth_hue_cat:
            score += 0.2
            factors.append("⚠ Undertone contrast: Your skin tone creates interesting contrast with this color")
        
        # Factor 2: Value contrast (30% weight)
        if skin_depth == 'light' and cloth_value_cat == 'dark':
            score += 0.3
            factors.append("✓ Good contrast: Light skin with dark clothing creates flattering contrast")
        elif skin_depth == 'deep' and cloth_value_cat == 'light':
            score += 0.3
            factors.append("✓ Good contrast: Deep skin with light clothing creates flattering contrast")
        elif skin_depth == cloth_value_cat:
            score += 0.1
            factors.append("⚠ Similar value: Consider adding contrast with accessories")
        else:
            score += 0.2
            factors.append("✓ Moderate contrast: This creates a balanced look")
        
        # Factor 3: Saturation harmony (20% weight)
        if cloth_sat_cat == 'bright' and skin_s > 50:
            score += 0.2
            factors.append("✓ Bright colors complement your vibrant skin tone")
        elif cloth_sat_cat == 'muted' and skin_s < 50:
            score += 0.2
            factors.append("✓ Muted colors work well with your softer skin tone")
        else:
            score += 0.15
            factors.append("✓ Balanced saturation: This creates a harmonious look")
        
        # Factor 4: Color theory (10% weight)
        # Complementary colors (opposite on color wheel)
        hue_diff = abs(skin_h - cloth_h)
        if 150 <= hue_diff <= 210:
            score += 0.1
            factors.append("✓ Complementary colors: Creates dynamic contrast")
        # Analogous colors (adjacent on color wheel)
        elif hue_diff <= 30:
            score += 0.1
            factors.append("✓ Analogous colors: Creates harmonious unity")
        else:
            score += 0.05
            factors.append("✓ Good color relationship: Works well together")
        
        return score, factors
    
    def get_color_season_recommendation(self, skin_tone):
        """Get color season recommendation based on skin tone analysis."""
        if not skin_tone:
            return "Unable to determine color season from the provided image."
        
        undertone = skin_tone['undertone']
        depth = skin_tone['depth']
        saturation = skin_tone['saturation']
        
        if undertone == 'warm':
            if depth == 'light':
                return 'Spring'
            else:
                return 'Autumn'
        else:  # cool undertone
            if depth == 'light':
                return 'Summer'
            else:
                return 'Winter'
    
    def get_personal_color_characteristics(self, skin_tone):
        """Get detailed personal color characteristics."""
        if not skin_tone:
            return {
                'color_season': 'Unable to determine',
                'undertone': 'Unable to determine',
                'depth': 'Unable to determine',
                'saturation': 'Unable to determine',
                'description': 'Unable to analyze skin tone from the provided image.'
            }
        
        undertone = skin_tone['undertone']
        depth = skin_tone['depth']
        saturation = skin_tone['saturation']
        
        # Determine color season
        if undertone == 'warm':
            if depth == 'light':
                color_season = 'Spring'
            else:
                color_season = 'Autumn'
        else:  # cool undertone
            if depth == 'light':
                color_season = 'Summer'
            else:
                color_season = 'Winter'
        
        # Determine saturation characteristic
        if saturation > 60:
            saturation_char = 'bright'
        elif saturation < 30:
            saturation_char = 'muted'
        else:
            saturation_char = 'medium'
        
        # Create detailed description
        descriptions = {
            'Spring': 'You have a warm, light skin tone with bright, clear colors. You look best in warm, bright, and light colors.',
            'Summer': 'You have a cool, light skin tone with soft, muted colors. You look best in cool, light, and muted colors.',
            'Autumn': 'You have a warm, deep skin tone with rich, earthy colors. You look best in warm, deep, and muted colors.',
            'Winter': 'You have a cool, deep skin tone with clear, bold colors. You look best in cool, deep, and bright colors.'
        }
        
        return {
            'color_season': color_season,
            'undertone': undertone,
            'depth': depth,
            'saturation': saturation_char,
            'description': descriptions.get(color_season, 'Color season analysis complete.'),
            'best_colors': self.color_seasons.get(color_season.lower(), {}).get('colors', [])
        }
    
    def analyze_color_compatibility(self, person_colors, clothing_colors):
        """Main analysis function that combines all color analysis."""
        # Analyze skin tone from person image
        skin_tone = self.analyze_skin_tone(person_colors)
        
        # Get personal color characteristics
        personal_characteristics = self.get_personal_color_characteristics(skin_tone)
        
        # Analyze clothing colors
        clothing_analysis = self.analyze_clothing_colors(clothing_colors)
        
        # Calculate compatibility scores for each clothing color
        compatibility_scores = []
        for clothing_color in clothing_analysis:
            score, factors = self.calculate_color_harmony(skin_tone, clothing_color)
            compatibility_scores.append({
                'color': clothing_color['color'].tolist(),
                'score': score,
                'factors': factors
            })
        
        # Calculate overall score
        overall_score = np.mean([cs['score'] for cs in compatibility_scores])
        
        # Determine rating
        if overall_score >= 0.8:
            rating = "Excellent"
            recommendation = "This color combination is very flattering for you!"
        elif overall_score >= 0.6:
            rating = "Good"
            recommendation = "This color works well with your skin tone."
        elif overall_score >= 0.4:
            rating = "Fair"
            recommendation = "This color is acceptable but not optimal."
        else:
            rating = "Poor"
            recommendation = "This color may not be the most flattering choice."
        
        return {
            'overall_score': float(overall_score),
            'rating': rating,
            'recommendation': recommendation,
            'personal_characteristics': personal_characteristics,
            'skin_tone_analysis': skin_tone,
            'clothing_analysis': [
                {
                    'color': color_analysis['color'].tolist(),
                    'hue': float(color_analysis['hue']),
                    'saturation': float(color_analysis['saturation']),
                    'value': float(color_analysis['value']),
                    'hue_category': color_analysis['hue_category'],
                    'value_category': color_analysis['value_category'],
                    'saturation_category': color_analysis['saturation_category']
                }
                for color_analysis in clothing_analysis
            ],
            'compatibility_scores': compatibility_scores
        }
