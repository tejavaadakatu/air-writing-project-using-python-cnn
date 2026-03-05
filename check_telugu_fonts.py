import os
from PIL import Image, ImageDraw, ImageFont

def check_telugu_fonts():
    """Check which fonts support Telugu"""
    
    telugu_text = "తెలుగు నమస్కారం"
    
    fonts_to_check = [
        "C:/Windows/Fonts/gautami.ttf",
        "C:/Windows/Fonts/vani.ttf",
        "C:/Windows/Fonts/raavi.ttf",
        "fonts/gautami.ttf",
        "fonts/telugu.ttf",
        "C:/Windows/Fonts/arial.ttf"
    ]
    
    print("🔍 Checking Telugu font support...")
    
    for font_path in fonts_to_check:
        if os.path.exists(font_path):
            try:
                font = ImageFont.truetype(font_path, 20)
                print(f"✅ {font_path} - EXISTS")
                
                # Test rendering
                img = Image.new('RGB', (300, 50), color='white')
                draw = ImageDraw.Draw(img)
                draw.text((10, 10), telugu_text, font=font, fill='black')
                
                # Save test image
                filename = os.path.basename(font_path).replace('.ttf', '_telugu_test.png')
                img.save(filename)
                print(f"   📝 Test image saved: {filename}")
                
            except Exception as e:
                print(f"❌ {font_path} - ERROR: {e}")
        else:
            print(f"❌ {font_path} - NOT FOUND")
    
    print("\n💡 Check the generated PNG files to see which font displays Telugu correctly!")

if __name__ == "__main__":
    check_telugu_fonts()