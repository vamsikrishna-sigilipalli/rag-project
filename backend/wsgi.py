import os
import sys

# Add project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

print("=" * 50)
print("🚀 KLU Chatbot Production Server Starting...")
print("📍 Using Waitress Production WSGI Server")
print("=" * 50)

try:
    from app import create_app

    app = create_app('production')
    print("✅ App created successfully!")

except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("💡 Checking available modules...")

    # Debug: List available modules
    print("Available modules in backend directory:")
    for file in os.listdir(project_root):
        if file.endswith('.py'):
            print(f"  - {file}")

    # Try alternative import
    try:
        # Add parent directory to path
        parent_dir = os.path.dirname(project_root)
        sys.path.insert(0, parent_dir)

        from backend.app import create_app

        app = create_app('production')
        print("✅ App created successfully with alternative import!")

    except ImportError as e2:
        print(f"❌ Alternative import also failed: {e2}")
        raise

if __name__ == '__main__':
    print("🌐 Starting production server...")
    app.run(host='0.0.0.0', port=5000)