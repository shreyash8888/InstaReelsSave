import os
from flask import Flask, render_template, request, send_file, redirect, url_for
import yt_dlp

app = Flask(__name__)

# Ensure download directory exists
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

def download_reel(url):
    """Downloads Reel and returns the filename"""
    filename = f"reel_{os.urandom(4).hex()}.mp4"
    filepath = os.path.join(DOWNLOAD_FOLDER, filename)
    
    ydl_opts = {
        'format': 'best',
        'outtmpl': filepath,
        'max_filesize': 50 * 1024 * 1024, # 50MB limit
        'quiet': True,
        'cookiefile': 'cookies.txt', # Keep using your cookies!
        'noplaylist': True,
        # Fake an iPhone to avoid blocking
        'extractor_args': {'youtube': {'player_client': ['ios']}}
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
        
    return filepath

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        url = request.form.get('link')
        if not url:
            return "Please enter a URL", 400
        
        try:
            # Download the video to the server
            filepath = download_reel(url)
            # Send it to the user's browser
            return send_file(filepath, as_attachment=True)
        except Exception as e:
            return f"Error: {str(e)}", 500
            
    return render_template('index.html')

if __name__ == '__main__':
    # Render uses port 10000 or similar, but Flask defaults to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)