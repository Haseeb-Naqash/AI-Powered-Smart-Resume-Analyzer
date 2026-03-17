"""
Setup script for AI-Powered Smart Resume Analyzer
Run this script to install dependencies and download required models
"""

import subprocess
import sys


def install_requirements():
    """Install required packages from requirements.txt"""
    print("📦 Installing dependencies from requirements.txt...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    print("✅ Dependencies installed successfully!")


def download_spacy_model():
    """Download spaCy English model"""
    print("📥 Downloading spaCy English model (en_core_web_sm)...")
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    print("✅ spaCy model downloaded successfully!")


def verify_installation():
    """Verify that all required packages are installed"""
    print("\n🔍 Verifying installation...")
    
    required_packages = [
        'streamlit', 'spacy', 'sklearn', 'pdfplumber', 'python-docx',
        'numpy', 'pandas'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Please run: pip install -r requirements.txt")
        return False
    
    # Verify spaCy model
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("  ✓ en_core_web_sm model")
    except OSError:
        print("  ✗ en_core_web_sm model")
        print("\nPlease run: python -m spacy download en_core_web_sm")
        return False
    
    print("\n✅ All dependencies verified successfully!")
    return True


def main():
    """Main setup function"""
    print("=" * 60)
    print("AI-Powered Smart Resume Analyzer - Setup")
    print("=" * 60)
    print()
    
    try:
        install_requirements()
        download_spacy_model()
        
        if verify_installation():
            print("\n" + "=" * 60)
            print("🎉 Setup complete!")
            print("=" * 60)
            print("\nTo run the application:")
            print("  streamlit run app.py")
            print("\nOr create a shortcut with the provided run script.")
            return 0
        else:
            return 1
            
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error during setup: {e}")
        print("Please check your internet connection and try again.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
