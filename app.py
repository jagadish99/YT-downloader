from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import yt_dlp
import os
import uuid

app = Flask(__name__)
app.secret_key = "secret123"   # needed for flash messages

# folder where downloads will be saved
DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def download_youtube(url, audio_only=False):
    """Download YouTube video/audio using yt-dlp and return filepath."""
    filename = str(uuid.uuid4())  # unique filename for each request
    output_template = os.path.join(DOWNLOAD_FOLDER, filename + ".%(ext)s")

    # default options
    ydl_opts = {
        'outtmpl': output_template,
        'noplaylist': True,      # prevent playlist downloads
        'playlistend': 1         # only first video if playlist is given
    }
    
    if audio_only:
        # configure for audio-only (mp3)
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': os.path.join(DOWNLOAD_FOLDER, filename + ".mp3")
        })
    else:
        # best video + audio
        ydl_opts.update({'format': 'bestvideo+bestaudio/best'})

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            ext = "mp3" if audio_only else info.get("ext", "mp4")
            return os.path.join(DOWNLOAD_FOLDER, filename + f".{ext}")
    except Exception as e:
        print("Download error:", e)
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        filetype = request.form.get("filetype")

        if not url:
            flash("⚠ Please enter a YouTube URL!")
            return redirect(url_for("index"))

        audio_only = (filetype == "audio")
        filepath = download_youtube(url, audio_only)

        if filepath and os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            flash("⚠ Download failed. Please check the URL.")
            return redirect(url_for("index"))

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
