# 🎨 Color Analysis Chatbot

A sophisticated web application that analyzes clothing colors against your personal color analysis to provide personalized fashion recommendations.

## Features

- **Personal Color Analysis**: Automatically detects your skin tone and undertone from photos
- **Clothing Color Analysis**: Analyzes the colors in clothing items
- **Shopping Link Analysis**: Analyzes products from shopping links and recommends the best color
- **Compatibility Scoring**: Provides detailed ratings and explanations
- **Color Season Recommendations**: Suggests your color season (Spring, Summer, Autumn, Winter)
- **Modern UI**: Beautiful, responsive interface with drag-and-drop functionality

## How It Works

1. **Upload Your Photo**: Upload a clear photo of yourself (face/upper body works best)
2. **Choose Analysis Method**:
   - **Option A**: Upload a photo of the clothing item you want to analyze
   - **Option B**: Paste a shopping link (Amazon, Target, Walmart, etc.)
3. **Get Analysis**: The AI analyzes color compatibility and provides detailed feedback
4. **Review Results**: See your rating, color season, and specific recommendations
5. **For Shopping Links**: Get ranked color recommendations for all available options

## Installation

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Open Your Browser**:
   Navigate to `http://localhost:5000`

## Technical Details

### Color Analysis Algorithm

The application uses advanced color theory and machine learning to:

- **Extract Dominant Colors**: Uses K-means clustering to identify the most prominent colors
- **Skin Tone Detection**: Analyzes hue, saturation, and value to determine undertone (warm/cool) and depth (light/medium/deep)
- **Color Harmony Scoring**: Evaluates compatibility based on:
  - Undertone matching (40% weight)
  - Value contrast (30% weight)
  - Saturation harmony (20% weight)
  - Color theory relationships (10% weight)

### Color Seasons

- **Spring**: Warm, light, bright colors
- **Summer**: Cool, light, muted colors
- **Autumn**: Warm, deep, muted colors
- **Winter**: Cool, deep, bright colors

### Ratings

- **Excellent (80-100%)**: Very flattering color combination
- **Good (60-79%)**: Works well with your skin tone
- **Fair (40-59%)**: Acceptable but not optimal
- **Poor (0-39%)**: May not be the most flattering choice

## File Structure

```
├── app.py                 # Main Flask application
├── color_analyzer.py      # Core color analysis engine
├── shopping_analyzer.py   # Shopping link analysis and web scraping
├── test_analyzer.py       # Test script for color analysis
├── test_shopping.py       # Test script for shopping analysis
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Web interface
└── uploads/              # Temporary file storage
```

## Usage Tips

1. **Photo Quality**: Use well-lit photos with clear visibility of your face/neck area
2. **Clothing Photos**: Ensure the clothing item is clearly visible and not obscured
3. **Shopping Links**: Works with Amazon, Target, Walmart, and other major retailers
4. **Multiple Items**: You can analyze multiple clothing items by uploading them one at a time
5. **Lighting**: Natural lighting provides the most accurate color analysis
6. **Color Variations**: For shopping links, the system will rank all available colors for you

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Troubleshooting

- **Upload Issues**: Ensure images are in common formats (JPEG, PNG, etc.)
- **Analysis Errors**: Try using different photos with better lighting
- **Server Issues**: Restart the application if it becomes unresponsive

## Future Enhancements

- Batch analysis for multiple clothing items
- Virtual try-on capabilities
- Integration with online shopping platforms
- Advanced color palette recommendations
- Seasonal color analysis

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.
