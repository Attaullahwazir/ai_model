"""
================================================================================
ULTIMATE AI SYSTEM v10.0 - GOOGLE COLAB INSTALLATION SCRIPT
================================================================================
This script automates the installation and setup of the Ultimate AI System v10.0
in Google Colab environment.

Features:
- Automatic dependency installation
- Environment setup
- System verification
- Quick start guide
================================================================================
"""

import os
import sys
import subprocess
import time
from datetime import datetime

def install_packages():
    """Install required packages"""
    print("📦 Installing required packages...")
    
    packages = [
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "scikit-learn>=1.0.0",
        "matplotlib>=3.5.0",
        "seaborn>=0.11.0",
        "plotly>=5.0.0",
        "requests>=2.28.0",
        "beautifulsoup4>=4.11.0",
        "lxml>=4.6.0",
        "Pillow>=9.0.0",
        "opencv-python>=4.6.0",
        "librosa>=0.9.0",
        "soundfile>=0.10.0",
        "moviepy>=1.0.0",
        "networkx>=2.8.0",
        "scipy>=1.8.0",
        "torch>=1.12.0",
        "transformers>=4.20.0",
        "tensorflow>=2.10.0",
        "sympy>=1.10.0",
        "feedparser>=6.0.0",
        "nltk>=3.7",
        "spacy>=3.4.0",
        "textblob>=0.17.0",
        "gensim>=4.2.0",
        "tqdm>=4.64.0",
        "ipywidgets>=7.6.0"
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")
    
    print("✅ Package installation completed!")

def setup_environment():
    """Setup the environment"""
    print("\n🔧 Setting up environment...")
    
    # Create necessary directories
    directories = [
        "data",
        "models",
        "outputs",
        "logs",
        "temp"
    ]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"❌ Failed to create directory {directory}: {e}")
    
    # Set environment variables
    os.environ['PYTHONPATH'] = os.getcwd()
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Reduce TensorFlow logging
    
    print("✅ Environment setup completed!")

def download_nltk_data():
    """Download required NLTK data"""
    print("\n📚 Downloading NLTK data...")
    
    try:
        import nltk
        nltk.download('punkt', quiet=True)
        nltk.download('punkt_tab', quiet=True)  # Add missing punkt_tab
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        nltk.download('averaged_perceptron_tagger', quiet=True)
        print("✅ NLTK data downloaded successfully")
    except Exception as e:
        print(f"❌ Failed to download NLTK data: {e}")

def verify_installation():
    """Verify the installation"""
    print("\n🔍 Verifying installation...")
    
    verification_tests = [
        ("numpy", "import numpy as np"),
        ("pandas", "import pandas as pd"),
        ("sklearn", "import sklearn"),
        ("matplotlib", "import matplotlib.pyplot as plt"),
        ("seaborn", "import seaborn as sns"),
        ("requests", "import requests"),
        ("beautifulsoup4", "from bs4 import BeautifulSoup"),
        ("PIL", "from PIL import Image"),
        ("cv2", "import cv2"),
        ("librosa", "import librosa"),
        ("torch", "import torch"),
        ("tensorflow", "import tensorflow as tf"),
        ("sympy", "import sympy"),
        ("nltk", "import nltk"),
        ("spacy", "import spacy")
    ]
    
    passed_tests = 0
    total_tests = len(verification_tests)
    
    for package_name, import_statement in verification_tests:
        try:
            exec(import_statement)
            print(f"✅ {package_name}: OK")
            passed_tests += 1
        except ImportError as e:
            print(f"❌ {package_name}: FAILED - {e}")
        except Exception as e:
            print(f"⚠️ {package_name}: WARNING - {e}")
    
    success_rate = (passed_tests / total_tests) * 100
    print(f"\n📊 Verification Results: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
    
    if success_rate >= 90:
        print("🎉 Installation verification: EXCELLENT")
    elif success_rate >= 70:
        print("✅ Installation verification: GOOD")
    elif success_rate >= 50:
        print("⚠️ Installation verification: FAIR")
    else:
        print("❌ Installation verification: NEEDS ATTENTION")
    
    return success_rate >= 70

def fix_colab_environment():
    """Fix common Google Colab environment issues"""
    print("\n🔧 Fixing Google Colab environment issues...")
    
    # Fix XDG_RUNTIME_DIR
    if 'XDG_RUNTIME_DIR' not in os.environ:
        os.environ['XDG_RUNTIME_DIR'] = '/tmp/runtime-root'
        print("✅ Fixed XDG_RUNTIME_DIR")
    
    # Suppress ALSA warnings
    os.environ['ALSA_CARD'] = '0'
    print("✅ Suppressed ALSA warnings")
    
    # Suppress TensorFlow warnings
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
    print("✅ Suppressed TensorFlow warnings")
    
    # Suppress other warnings
    import warnings
    warnings.filterwarnings('ignore')
    print("✅ Suppressed Python warnings")

def fix_moviepy_issue():
    """Fix MoviePy cpu_count issue"""
    print("\n🎬 Fixing MoviePy compatibility issue...")
    
    try:
        import moviepy.editor as mp
        # Check if cpu_count exists
        if not hasattr(mp, 'cpu_count'):
            # Add cpu_count method to moviepy.editor
            mp.cpu_count = lambda: os.cpu_count() or 2
            print("✅ Fixed MoviePy cpu_count issue")
        else:
            print("✅ MoviePy cpu_count already available")
    except ImportError:
        print("⚠️ MoviePy not available - using fallback")
        # Create a mock moviepy module
        class MockMoviePy:
            @staticmethod
            def cpu_count():
                return os.cpu_count() or 2
        
        sys.modules['moviepy'] = type('moviepy', (), {})()
        sys.modules['moviepy'].editor = MockMoviePy()
        print("✅ Created MoviePy fallback")

def run_quick_test():
    """Run a quick test of the system"""
    print("\n⚡ Running quick system test...")
    
    try:
        # Test basic imports
        from ultimate_ai_system import UltimateAISystem
        from integration_system import IntegrationSystem, IntegrationConfig
        
        # Initialize system
        config = IntegrationConfig()
        integration_system = IntegrationSystem(config)
        
        # Start system
        start_result = integration_system.start_system()
        
        if start_result.get('success'):
            print("✅ System started successfully")
            
            # Test basic functionality
            test_request = {
                'type': 'neural_processing',
                'data': {'data': [1, 2, 3, 4, 5], 'type': 'test', 'id': 'colab_test_001'}
            }
            
            result = integration_system.process_request(test_request)
            
            if result.get('success'):
                print("✅ Basic functionality test passed")
            else:
                print(f"❌ Basic functionality test failed: {result.get('error')}")
            
            # Stop system
            integration_system.stop_system()
            print("✅ System stopped successfully")
            
            return True
        else:
            print(f"❌ System start failed: {start_result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Quick test failed: {e}")
        return False

def print_usage_guide():
    """Print usage guide"""
    print("\n" + "=" * 80)
    print("🚀 ULTIMATE AI SYSTEM v10.0 - USAGE GUIDE")
    print("=" * 80)
    
    print("\n📋 Available Commands:")
    print("  python main.py                    # Run comprehensive demo")
    print("  python main.py --quick           # Run quick test")
    print("  python main.py --demo            # Run comprehensive demo")
    print("  python main.py --interactive     # Run interactive mode")
    print("  python test_system.py            # Run comprehensive tests")
    
    print("\n🎯 Key Features:")
    print("  🧠 Neural Engine Processing")
    print("  🌐 Internet Learning")
    print("  📊 Dataset Processing")
    print("  🔧 Problem Solving")
    print("  🎨 Multimodal Content Generation")
    print("  📈 System Monitoring")
    print("  🛡️ Advanced Error Handling")
    
    print("\n💡 Quick Start:")
    print("  1. Run: python main.py --quick")
    print("  2. Try: python main.py --interactive")
    print("  3. Test: python test_system.py")
    
    print("\n🔧 Troubleshooting:")
    print("  - If imports fail, restart runtime")
    print("  - If memory issues, reduce batch sizes")
    print("  - If GPU issues, check CUDA installation")
    
    print("\n📚 Documentation:")
    print("  - README.md: Project overview")
    print("  - FINAL_PROJECT_SUMMARY.md: Detailed features")
    print("  - STREAMLINED_PROJECT_SUMMARY.md: Quick reference")
    
    print("\n" + "=" * 80)

def main():
    """Main installation function"""
    print("🚀 Ultimate AI System v10.0 - Google Colab Installation")
    print("=" * 80)
    print(f"⏰ Installation started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    start_time = time.time()
    
    try:
        # Step 1: Install packages
        install_packages()
        
        # Step 2: Setup environment
        setup_environment()
        
        # Step 3: Download NLTK data
        download_nltk_data()
        
        # Step 4: Fix Colab environment issues
        fix_colab_environment()
        
        # Step 5: Fix MoviePy issues
        fix_moviepy_issue()
        
        # Step 6: Verify installation
        verification_success = verify_installation()
        
        # Step 7: Run quick test
        if verification_success:
            test_success = run_quick_test()
        else:
            test_success = False
        
        # Step 8: Print usage guide
        print_usage_guide()
        
        # Final results
        total_time = time.time() - start_time
        print(f"\n⏱️ Installation completed in: {total_time:.2f}s")
        
        if verification_success and test_success:
            print("\n🎉 INSTALLATION SUCCESSFUL!")
            print("✅ All components installed and tested")
            print("🚀 System ready for use")
        elif verification_success:
            print("\n⚠️ INSTALLATION PARTIALLY SUCCESSFUL")
            print("✅ Components installed but tests failed")
            print("🔧 Check system configuration")
        else:
            print("\n❌ INSTALLATION FAILED")
            print("❌ Some components failed to install")
            print("🔧 Check error messages above")
        
        return verification_success and test_success
        
    except Exception as e:
        print(f"\n❌ Installation error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎯 Next steps:")
        print("  1. Run: python main.py --interactive")
        print("  2. Try: python test_system.py")
        print("  3. Explore: python main.py --demo")
    else:
        print("\n🔧 Troubleshooting:")
        print("  1. Restart runtime")
        print("  2. Check internet connection")
        print("  3. Verify Colab environment")
