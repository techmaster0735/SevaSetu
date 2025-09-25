#!/usr/bin/env python3
"""
SevaSetu Backend Startup Script
This script helps set up and run the SevaSetu backend application.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.7 or higher"""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required")
        return False
    print(f"✓ Python {sys.version.split()[0]} detected")
    return True

def check_mysql():
    """Check if MySQL is installed and running"""
    try:
        result = subprocess.run(['mysql', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ MySQL is installed")
            return True
    except FileNotFoundError:
        pass
    
    print("⚠ MySQL not found. Please install MySQL Server")
    print("  - Windows: Download from https://dev.mysql.com/downloads/mysql/")
    print("  - macOS: brew install mysql")
    print("  - Ubuntu: sudo apt-get install mysql-server")
    return False

def install_requirements():
    """Install Python requirements"""
    print("Installing Python requirements...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✓ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("✗ Failed to install requirements")
        return False

def setup_environment():
    """Set up environment variables"""
    env_file = Path('.env')
    env_example = Path('.env.example')
    
    if not env_file.exists() and env_example.exists():
        print("Setting up environment file...")
        shutil.copy(env_example, env_file)
        print("✓ .env file created from .env.example")
        print("⚠ Please edit .env file with your database and email credentials")
        return False
    elif env_file.exists():
        print("✓ .env file exists")
        return True
    else:
        print("⚠ No .env file found. Creating basic configuration...")
        with open('.env', 'w') as f:
            f.write("""# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=sevasetu_db

# Flask Configuration
SECRET_KEY=sevasetu-secret-key-2024
FLASK_ENV=development
FLASK_DEBUG=True

# Email Configuration (Optional - for email notifications)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=your-email@gmail.com
""")
        print("✓ Basic .env file created")
        print("⚠ Please edit .env file with your database credentials")
        return False

def setup_database():
    """Set up the database"""
    print("Setting up database...")
    try:
        subprocess.run([sys.executable, 'database_setup.py'], check=True)
        print("✓ Database setup completed")
        return True
    except subprocess.CalledProcessError:
        print("✗ Database setup failed")
        print("Please ensure MySQL is running and credentials in .env are correct")
        return False

def run_application():
    """Run the Flask application"""
    print("Starting SevaSetu backend server...")
    print("Server will be available at: http://localhost:5000")
    print("Admin login: admin@sevasetu.com / admin123")
    print("Press Ctrl+C to stop the server")
    
    try:
        # Import and run the app with all routes
        import app
        import api_routes  # This will register all the additional routes
        app.app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n✓ Server stopped")
    except Exception as e:
        print(f"✗ Failed to start server: {e}")

def main():
    """Main setup and run function"""
    print("=" * 50)
    print("SevaSetu Backend Setup & Startup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        return
    
    if not check_mysql():
        print("\nPlease install MySQL and try again.")
        return
    
    # Install requirements
    if not install_requirements():
        return
    
    # Setup environment
    env_ready = setup_environment()
    if not env_ready:
        print("\nPlease configure your .env file and run this script again.")
        return
    
    # Setup database
    if not setup_database():
        return
    
    print("\n" + "=" * 50)
    print("Setup completed successfully!")
    print("=" * 50)
    
    # Run the application
    run_application()

if __name__ == "__main__":
    main()