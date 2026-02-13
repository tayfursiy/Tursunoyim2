from flask import Flask, request, jsonify
from flask_cors import CORS
import telegram
import os
import tempfile
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuration - Replace with your actual values
BOT_TOKEN = os.environ.get('8433299032:AAEBJVqcz37M16Be4a59lUdnebsotYalPmw')
CHANNEL_ID = os.environ.get('-1003810570724')  # Format: @channel_username or -100... for private channels

bot = telegram.Bot(token=BOT_TOKEN)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'webm'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[1]) as temp_file:
            file.save(temp_file.name)
            temp_file_path = temp_file.name
        
        try:
            # Determine file type and send to Telegram
            file_extension = filename.rsplit('.', 1)[1].lower()
            
            if file_extension in {'png', 'jpg', 'jpeg', 'gif'}:
                # Send as photo
                with open(temp_file_path, 'rb') as photo_file:
                    message = bot.send_photo(
                        chat_id=CHANNEL_ID,
                        photo=photo_file,
                        caption=filename
                    )
                file_id = message.photo[-1].file_id
                file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_id}"
                
            elif file_extension in {'mp4', 'mov', 'avi', 'webm'}:
                # Send as video
                with open(temp_file_path, 'rb') as video_file:
                    message = bot.send_video(
                        chat_id=CHANNEL_ID,
                        video=video_file,
                        caption=filename
                    )
                file_id = message.video.file_id
                file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_id}"
            
            return jsonify({
                'success': True,
                'message': 'File uploaded successfully',
                'file_id': file_id,
                'url': file_url
            })
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images', methods=['GET'])
def get_images():
    try:
        # Get channel messages (this is a simplified approach)
        # In a real implementation, you might want to cache these results
        images = []
        
        # Note: Getting all media from a channel requires more complex logic
        # This is a basic implementation that would need enhancement
        try:
            # Get recent messages from channel
            # Note: This requires the bot to be an admin in the channel
            messages = bot.get_chat_history(chat_id=CHANNEL_ID, limit=50)
            
            for message in messages:
                if message.photo:
                    file_id = message.photo[-1].file_id
                    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_id}"
                    images.append({
                        'url': file_url,
                        'caption': message.caption or 'No caption',
                        'file_id': file_id
                    })
        except Exception as e:
            # Fallback for when we can't access channel history
            print(f"Could not fetch channel history: {e}")
        
        return jsonify(images)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/videos', methods=['GET'])
def get_videos():
    try:
        videos = []
        
        try:
            # Get recent messages from channel
            messages = bot.get_chat_history(chat_id=CHANNEL_ID, limit=50)
            
            for message in messages:
                if message.video:
                    file_id = message.video.file_id
                    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_id}"
                    videos.append({
                        'url': file_url,
                        'caption': message.caption or 'No caption',
                        'file_id': file_id
                    })
        except Exception as e:
            # Fallback for when we can't access channel history
            print(f"Could not fetch channel history: {e}")
        
        return jsonify(videos)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
