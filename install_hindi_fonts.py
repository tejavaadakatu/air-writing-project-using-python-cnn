import requests
import os

def download_hindi_fonts():
    """Download Hindi and Telugu fonts directly"""
    
    print("📥 Downloading Hindi and Telugu fonts...")
    
    # Create fonts directory
    if not os.path.exists("fonts"):
        os.makedirs("fonts")
    
    # Direct font URLs
    fonts = {
        "mangal.ttf": "https://github.com/google/fonts/raw/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",
        "telugu.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanstelugu/NotoSansTelugu-Regular.ttf",
        "gautami.ttf": "https://github.com/google/fonts/raw/main/ofl/notosanstelugu/NotoSansTelugu%5Bwdth%2Cwght%5D.ttf"
    }
    
    for filename, url in fonts.items():
        try:
            print(f"Downloading {filename}...")
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                with open(f"fonts/{filename}", "wb") as f:
                    f.write(response.content)
                print(f"✅ {filename} downloaded successfully")
            else:
                print(f"❌ Failed to download {filename}")
                
        except Exception as e:
            print(f"❌ Error downloading {filename}: {e}")
    
    # Alternative: Download from Windows fonts if available
    windows_fonts = [
        "C:/Windows/Fonts/mangal.ttf",
        "C:/Windows/Fonts/arial.ttf"
    ]
    
    print("\n📋 Checking Windows fonts...")
    for font_path in windows_fonts:
        if os.path.exists(font_path):
            print(f"✅ Found: {font_path}")
        else:
            print(f"❌ Not found: {font_path}")
    
    print(f"\n📁 Fonts saved in: {os.path.abspath('fonts')}")
    print("🚀 Run your app now - Hindi and Telugu should display properly!")

if __name__ == "__main__":
    download_hindi_fonts()