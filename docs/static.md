# Module: static/

This folder is for static assets (images, CSS, JS). In this project, Tailwind CSS is loaded via CDN in the templates, and the bus background image is referenced by URL.

## Usage
- Place any custom static files here if needed (e.g., custom JS, images)
- Reference static files in templates using Flask's `url_for('static', filename='...')` if you add any
- Currently, all assets are loaded via CDN or external URLs
