# run_api.py
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Add api directory to path
api_path = project_root / 'api'
if str(api_path) not in sys.path:
    sys.path.insert(0, str(api_path))

from api.app import app

if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🚀 OIL PRICE IMPACT API                                 ║
    ║     Version: 1.0.0                                          ║
    ║                                                              ║
    ║     Server running at: http://localhost:5000               ║
    ║     API Documentation: http://localhost:5000/api/health    ║
    ║                                                              ║
    ║     Press CTRL+C to stop                                   ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )