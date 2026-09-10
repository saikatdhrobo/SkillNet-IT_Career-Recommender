import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import create_app

# Determine environment
env = os.environ.get('FLASK_ENV', 'development')

# Create the application instance
app = create_app(env)

if __name__ == '__main__':
    # Start the development server
    port = int(os.environ.get('PORT', 5000))
    app.run(host='127.0.0.1', port=port, debug=app.config['DEBUG'])
