import os
from flask import Flask, render_template, request, jsonify, redirect
import yt_dlp

# UPDATED: Explicitly telling Flask to look in the main folder for index.html
app = Flask(__name__, template_folder='.', static_folder='.')

@app.route('/')
def home():
    return render_template('index.html')

# Internal endpoint for your frontend
@app.route('/api/info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    video_url = data.get('url')
    
    if not video_url:
        return jsonify({'error': 'Please paste a link first!'}), 400

    ydl_opts = {
        'format': 'best[ext=mp4]/best', 
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            return jsonify({
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration_string'),
                'download_url': info.get('url')
            })
    except Exception as e:
        return jsonify({'error': "Could not fetch details. Please verify the URL."}), 500

# Public Developer API (Supports CORS so external websites can fetch download links)
@app.route('/api/download', methods=['GET'])
def api_download():
    video_url = request.args.get('url')
    redirect_mode = request.args.get('redirect', 'false').lower() == 'true'

    if not video_url:
        return jsonify({'error': 'Missing "url" query parameter.'}), 400

    ydl_opts = {
        'format': 'best[ext=mp4]/best',
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            download_url = info.get('url')
            
            # If developer requests direct redirect for 1-click downloads
            if redirect_mode and download_url:
                return redirect(download_url)
                
            response = jsonify({
                'success': True,
                'title': info.get('title'),
                'thumbnail': info.get('thumbnail'),
                'duration': info.get('duration_string'),
                'download_url': download_url
            })
            response.headers.add('Access-Control-Allow-Origin', '*') # Enable CORS
            return response
            
    except Exception as e:
        response = jsonify({'success': False, 'error': str(e)})
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response, 500

if __name__ == '__main__':
    # Zeabur uses port environment variables to run apps
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)