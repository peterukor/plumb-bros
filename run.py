# ============================================================
# run.py - Entry point for the PlumbBros app
#
# Run this file to start the development server:
#   python run.py
#
# Or use the Flask CLI:
#   flask --app run run
# ============================================================

from app import create_app

# Create the Flask application using the factory function
app = create_app()

if __name__ == "__main__":
    # Only runs when you execute this file directly (not via flask CLI)
    # debug=True means the server restarts automatically when you save a file
    # and shows detailed error pages in the browser
    app.run(debug=True)
