import os
from flask import Flask, render_template, request, jsonify
import cv2
import numpy as np
from PIL import Image
import io
import base64
from color_analyzer import ColorAnalyzer
from shopping_analyzer import ShoppingLinkAnalyzer
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize color analyzer and shopping analyzer
color_analyzer = ColorAnalyzer()
shopping_analyzer = ShoppingLinkAnalyzer()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # Get uploaded files
        person_image = request.files.get('person_image')
        clothing_image = request.files.get('clothing_image')
        
        if not person_image or not clothing_image:
            return jsonify({'error': 'Both person and clothing images are required'}), 400
        
        # Read images
        person_img = Image.open(person_image.stream)
        clothing_img = Image.open(clothing_image.stream)
        
        # Convert to numpy arrays
        person_array = np.array(person_img)
        clothing_array = np.array(clothing_img)
        
        # Analyze colors
        person_colors = color_analyzer.extract_dominant_colors(person_array)
        clothing_colors = color_analyzer.extract_clothing_colors(clothing_array)
        
        # Get color analysis
        analysis_result = color_analyzer.analyze_color_compatibility(person_colors, clothing_colors)
        
        # Ensure all values are JSON serializable
        def make_json_serializable(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, dict):
                return {key: make_json_serializable(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [make_json_serializable(item) for item in obj]
            else:
                return obj
        
        # Clean the result for JSON serialization
        clean_result = make_json_serializable(analysis_result)
        
        return jsonify(clean_result)
        
    except Exception as e:
        import traceback
        print(f"Error in analyze: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/analyze_shopping', methods=['POST'])
def analyze_shopping():
    try:
        # Get uploaded person image and shopping link
        person_image = request.files.get('person_image')
        shopping_link = request.form.get('shopping_link')
        
        if not person_image or not shopping_link:
            return jsonify({'error': 'Both person image and shopping link are required'}), 400
        
        # Validate URL
        if not shopping_link.startswith(('http://', 'https://')):
            return jsonify({'error': 'Please provide a valid URL starting with http:// or https://'}), 400
        
        # Read person image
        person_img = Image.open(person_image.stream)
        person_array = np.array(person_img)
        
        # Extract person colors
        person_colors = color_analyzer.extract_dominant_colors(person_array)
        
        # Extract product information from shopping link
        product_info = shopping_analyzer.extract_product_info(shopping_link)
        
        if 'error' in product_info:
            return jsonify({'error': product_info['error']}), 500
        
        # Analyze product colors
        print(f"=== CALLING ANALYZE_PRODUCT_COLORS ===")
        analysis_result = shopping_analyzer.analyze_product_colors(
            product_info, person_colors, color_analyzer
        )
        print(f"=== ANALYSIS_RESULT RECEIVED ===")
        print(f"Analysis result keys: {list(analysis_result.keys())}")
        print(f"Color options in result: {'color_options' in analysis_result}")
        if 'color_options' in analysis_result:
            print(f"Color options count: {len(analysis_result['color_options'])}")
        
        if 'error' in analysis_result:
            return jsonify({'error': analysis_result['error']}), 500
        
        # Ensure all values are JSON serializable
        def make_json_serializable(obj):
            if isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, dict):
                return {key: make_json_serializable(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [make_json_serializable(item) for item in obj]
            else:
                return obj
        
        # Clean the result for JSON serialization
        clean_result = make_json_serializable(analysis_result)
        
        # Debug: Log what we're sending
        print(f"=== SENDING RESPONSE ===")
        print(f"Keys in response: {list(clean_result.keys())}")
        print(f"Color options count: {len(clean_result.get('color_options', []))}")
        print(f"Overall score: {clean_result.get('overall_score', 'N/A')}")
        
        return jsonify(clean_result)
        
    except Exception as e:
        import traceback
        print(f"Error in analyze_shopping: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Shopping analysis failed: {str(e)}'}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Use environment variables for production
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    
    app.run(debug=debug_mode, host=host, port=port)
