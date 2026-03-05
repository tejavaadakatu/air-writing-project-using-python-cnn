import zipfile
import os

def zip_project():
    """Zip the project excluding virtual environment"""
    
    project_name = "Air-Writing-Project"
    zip_filename = f"{project_name}.zip"
    
    # Files and folders to exclude
    exclude_items = {
        'nvenv',           # Virtual environment
        '__pycache__',     # Python cache
        '.git',            # Git folder
        '*.pyc',           # Compiled Python files
        '*.pyo',           # Optimized Python files
        '.DS_Store',       # macOS files
        'Thumbs.db',       # Windows thumbnails
        zip_filename       # Don't include the zip file itself
    }
    
    print(f"📦 Creating {zip_filename}...")
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk('.'):
            # Remove excluded directories from dirs list
            dirs[:] = [d for d in dirs if d not in exclude_items]
            
            for file in files:
                # Skip excluded files
                if any(file.endswith(ext.replace('*', '')) for ext in exclude_items if '*' in ext):
                    continue
                if file in exclude_items:
                    continue
                
                file_path = os.path.join(root, file)
                arc_path = os.path.relpath(file_path, '.')
                
                zipf.write(file_path, arc_path)
                print(f"  ✅ Added: {arc_path}")
    
    print(f"\n🎉 Project zipped successfully: {zip_filename}")
    print(f"📁 Size: {os.path.getsize(zip_filename) / (1024*1024):.2f} MB")

if __name__ == "__main__":
    zip_project()