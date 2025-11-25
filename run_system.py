"""
================================================================================
SIMPLE RUN SCRIPT FOR ULTIMATE AI SYSTEM
================================================================================
This script provides easy ways to run the system
================================================================================
"""

import sys
import os

def print_banner():
    """Print welcome banner"""
    print("=" * 80)
    print("🚀 ULTIMATE AI SYSTEM - LAUNCHER")
    print("=" * 80)
    print()
    print("Available modes:")
    print("  1. Quick Test (--quick)")
    print("  2. Comprehensive Demo (--demo)")
    print("  3. Interactive Mode (--interactive)")
    print("  4. Exit")
    print()

def run_quick_test():
    """Run quick test"""
    print("\n🧪 Running Quick Test...")
    import subprocess
    subprocess.run([sys.executable, "main.py", "--quick"])

def run_demo():
    """Run comprehensive demo"""
    print("\n🎬 Running Comprehensive Demo...")
    import subprocess
    subprocess.run([sys.executable, "main.py", "--demo"])

def run_interactive():
    """Run interactive mode"""
    print("\n💬 Running Interactive Mode...")
    import subprocess
    subprocess.run([sys.executable, "main.py", "--interactive"])

def main():
    """Main function"""
    while True:
        print_banner()
        choice = input("Enter your choice (1-4): ")
        
        if choice == "1":
            run_quick_test()
        elif choice == "2":
            run_demo()
        elif choice == "3":
            run_interactive()
        elif choice == "4":
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")
        
        print("\n" + "=" * 80)

if __name__ == "__main__":
    main()
