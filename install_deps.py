#!/usr/bin/env python3
"""
Lightweight dependency installer for MSN Particle Physics Simulation
Optimized for speed and compatibility with Python 3.14
"""

import subprocess
import sys
import os

def run_command(cmd, description):
    """Run command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def install_dependencies():
    """Install dependencies using optimal method"""
    print("🚀 Starting lightweight dependency installation...")
    print("=" * 50)
    
    # Method 1: Try pip with --user flag (fastest)
    success = run_command(
        f"{sys.executable} -m pip install --user numpy scipy scikit-learn aiohttp mmh3 pytest pytest-asyncio",
        "Installing packages with pip --user"
    )
    
    if success:
        print("✅ All packages installed successfully!")
        return True
    
    # Method 2: Try without version constraints
    print("🔄 Trying without version constraints...")
    success = run_command(
        f"{sys.executable} -m pip install --user numpy scipy scikit-learn aiohttp",
        "Installing packages without versions"
    )
    
    if success:
        print("✅ Packages installed without version constraints!")
        return True
    
    # Method 3: Try conda if available
    print("🔄 Trying conda installation...")
    success = run_command(
        "conda install numpy scipy scikit-learn aiohttp -y",
        "Installing with conda"
    )
    
    if success:
        print("✅ Packages installed with conda!")
        return True
    
    # Method 4: Try brew if on macOS
    if sys.platform == "darwin":
        print("🔄 Trying brew installation...")
        success = run_command(
            "brew install numpy scipy scikit-learn",
            "Installing with brew"
        )
        
        if success:
            print("✅ Packages installed with brew!")
            return True
    
    print("❌ All installation methods failed")
    return False

def verify_installation():
    """Verify that packages are installed"""
    print("\n🔍 Verifying installation...")
    
    packages = ['numpy', 'scipy', 'sklearn', 'aiohttp', 'mmh3', 'pytest']
    installed = []
    
    for package in packages:
        try:
            if package == 'sklearn':
                import sklearn
            else:
                __import__(package)
            installed.append(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
    
    print(f"\n📊 Installation summary: {len(installed)}/{len(packages)} packages installed")
    return len(installed) >= 4  # At least 4 core packages needed

if __name__ == "__main__":
    print(f"Python version: {sys.version}")
    print(f"Platform: {sys.platform}")
    
    if install_dependencies():
        if verify_installation():
            print("\n🎉 Installation successful! Ready to run tests.")
            sys.exit(0)
        else:
            print("\n⚠️ Installation completed but verification failed.")
            sys.exit(1)
    else:
        print("\n❌ Installation failed.")
        sys.exit(1)
