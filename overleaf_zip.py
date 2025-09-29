import os
import zipfile
from datetime import datetime

def create_overleaf_zip():
    """Create a minimal zip file with only essential files."""
    
    # Essential files only
    essential_files = [
        'own-bib.bib',
        'metrics.tex',
        'Publication_lists.tex',
          'settings.sty'
    ]
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"overleaf_minimal_{timestamp}.zip"
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        files_added = 0
        
        for file in essential_files:
            if os.path.exists(file):
                zipf.write(file, file)
                files_added += 1
                print(f"Added: {file}")
            else:
                print(f"Warning: {file} not found")
        
        # Add any .tex files found
        import glob
        for tex_file in glob.glob('*.tex'):
            if tex_file not in essential_files:
                zipf.write(tex_file, tex_file)
                files_added += 1
                print(f"Added: {tex_file}")
    
    print(f"\nMinimal zip file created: {zip_filename}")
    print(f"Total files added: {files_added}")
    return zip_filename

if __name__ == "__main__":
    print("Overleaf Zip Creator")
    print("===================")
    
    zip_file = create_overleaf_zip()

    
