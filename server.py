import os
import yt_dlp
import re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import tempfile

# --- RAILWAY CLOUD ENGINE ---

PORT = int(os.environ.get('PORT', 5000))

LIBRARY_FOLDER = os.getcwd() 
MUSIC_PATH = os.path.join(LIBRARY_FOLDER, 'My_Sounds')

if not os.path.exists(MUSIC_PATH):
    os.makedirs(MUSIC_PATH)

app = Flask(__name__, static_folder=LIBRARY_FOLDER, static_url_path='')
CORS(app)

def clean_filename(title):
    clean = re.sub(r'[#@&/\\]', '', title)
    clean = re.sub(r'[^\w\s-]', '', clean)
    return clean.strip()[:60]

# --- ROUTES ---

@app.route('/')
def serve_app():
    return send_from_directory(LIBRARY_FOLDER, 'index.html')

@app.route('/api/download', methods=['POST'])
def download_sound():
    link = request.json.get('url')
    
    try:
        with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
            info = ydl.extract_info(link, download=False)
            safe_title = clean_filename(info.get('title', 'Unknown'))

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{MUSIC_PATH}/{safe_title}.%(ext)s',
            'writethumbnail': True,
            'postprocessors': [
                {'key': 'FFmpegExtractAudio','preferredcodec': 'mp3','preferredquality': '192'},
                {'key': 'FFmpegThumbnailsConvertor', 'format': 'jpg'},
            ],
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([link])
            
        return jsonify({'success': True, 'title': safe_title})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/library', methods=['GET'])
def get_library():
    files = []
    if os.path.exists(MUSIC_PATH):
        for f in os.listdir(MUSIC_PATH):
            if f.endswith('.mp3'):
                base = f.replace('.mp3', '')
                
                img_url = f'/My_Sounds/{base}.jpg'
                
                files.append({
                    'title': base,
                    'url': f'/My_Sounds/{f}',
                    'image': img_url
                })
    return jsonify(files)

@app.route('/My_Sounds/<path:filename>')
def stream_music(filename):
    return send_from_directory(MUSIC_PATH, filename)

if __name__ == '__main__':
    print(f'🚀 VibeVault Engine starting on port {PORT}...')
    app.run(host='0.0.0.0', port=PORT)