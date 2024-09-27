import os
import datetime
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
import pysrt
from mtranslate import translate
from faster_whisper import WhisperModel
from datetime import timedelta
from pydub import AudioSegment
from concurrent.futures import ThreadPoolExecutor
import logging
import subprocess

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

def to_subrip_time(seconds):
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    seconds = int(seconds % 60)
    milliseconds = int((seconds - int(seconds)) * 1000)
    return pysrt.SubRipTime(hours=hours, minutes=minutes, seconds=seconds, milliseconds=milliseconds)

def time_to_seconds(time_obj):
    return time_obj.hours * 3600 + time_obj.minutes * 60 + time_obj.seconds + time_obj.milliseconds / 1000

def translate_to_french(text):
    return translate(text, 'fr')

def ensure_directory_exists(path):
    if not os.path.exists(path):
        os.makedirs(path)

def add_suffix_to_filename(filename, suffix):
    """Ajoute un suffixe au nom du fichier avant l'extension."""
    name, ext = os.path.splitext(filename)
    return f"{name}_{suffix}{ext}"

def reencode_video(input_video, output_video):
    """
    Utilise FFmpeg pour réencoder la vidéo en utilisant le codec h264 pour la vidéo et aac pour l'audio.
    """
    try:
        # Commande FFmpeg pour réencoder la vidéo avec les bons codecs
        command = ['ffmpeg', '-i', input_video, '-vcodec', 'h264', '-acodec', 'aac', '-strict', '-2', output_video]
        subprocess.run(command, check=True)
        logger.info(f"Vidéo réencodée avec succès: {output_video}")
    except subprocess.CalledProcessError as e:
        logger.error(f"Erreur lors du réencodage de la vidéo avec FFmpeg: {str(e)}")
        raise

def create_subtitle_clips(subtitles, videosize, fontsize=24, font='Arial', color='white', bg_color='black', bg_opacity=0.75):
    subtitle_clips = []
    max_width_fraction = 0.9  # Make subtitle box width closer to video width
    min_width_fraction = 0.4  # Increase minimum width for short subtitles
    for subtitle in subtitles:
        start_time = time_to_seconds(subtitle.start)
        end_time = time_to_seconds(subtitle.end)
        duration = end_time - start_time
        video_width, video_height = videosize
        text = subtitle.text
        max_text_length_per_line = 40  # Maximum number of characters per line
        estimated_lines = (len(text) // max_text_length_per_line) + 1
        box_width_fraction = min(max_width_fraction, max(min_width_fraction, estimated_lines / 2))

        text_clip = TextClip(
            text,
            fontsize=fontsize,
            font=font,
            color=color,
            bg_color=bg_color,
            size=(video_width * box_width_fraction, None),
            method='caption'
        ).set_opacity(bg_opacity).set_start(start_time).set_duration(duration)

        # Place subtitles closer to the bottom of the screen
        subtitle_x_position = 'center'
        subtitle_y_position = video_height * 0.88
        text_position = (subtitle_x_position, subtitle_y_position)
        subtitle_clips.append(text_clip.set_position(text_position))
    return subtitle_clips

def process_without_api(video_path, output_path):
    video = VideoFileClip(video_path)
    audio = video.audio
    current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    wav_filename = f"temp_audio_{current_time}.wav"
    audio.write_audiofile(wav_filename)

    # Split audio into chunks
    audio_segment = AudioSegment.from_file(wav_filename)
    chunk_size = 25 * 1024 * 1024  # 25 MB
    chunks = []
    current_chunk = AudioSegment.empty()
    
    for i in range(0, len(audio_segment), 1000):
        segment = audio_segment[i:i+1000]
        if len(current_chunk) + len(segment) < chunk_size:
            current_chunk += segment
        else:
            chunks.append(current_chunk)
            current_chunk = segment

    if len(current_chunk) > 0:
        chunks.append(current_chunk)
    
    # Transcribe chunks
    model = WhisperModel("small", compute_type="float32")
    srt_files = []
    
    for idx, chunk in enumerate(chunks):
        chunk_filename = f"chunk_{idx}_{current_time}.wav"
        chunk.export(chunk_filename, format="wav")
        
        segments, _ = model.transcribe(chunk_filename)
        if not segments:
            raise ValueError("No transcription segments were returned.")
        
        filtered_segments = [segment for segment in segments if isinstance(segment.text, str) and segment.text.strip()]
        if not filtered_segments:
            raise ValueError("No usable transcription segments were found.")
        
        srt_filename = f"temp_subtitles_{idx}_{current_time}.srt"
        subs = []
        for index, segment in enumerate(filtered_segments):
            start_time = to_subrip_time(segment.start)
            end_time = to_subrip_time(segment.end)
            subs.append(pysrt.SubRipItem(index + 1, start=start_time, end=end_time, text=segment.text))
        subs = pysrt.SubRipFile(subs)
        subs.save(srt_filename, encoding='utf-8')
        
        srt_files.append(srt_filename)
        os.remove(chunk_filename)
    
    # Merge SRT files
    final_srt = pysrt.SubRipFile()
    for srt_file in srt_files:
        subtitles = pysrt.open(srt_file, encoding='utf-8')
        final_srt.extend(subtitles)
        os.remove(srt_file)

    # Translate subtitles to French
    with ThreadPoolExecutor() as executor:
        translated_texts = list(executor.map(translate_to_french, [subtitle.text for subtitle in final_srt]))
    
    for subtitle, translated_text in zip(final_srt, translated_texts):
        subtitle.text = translated_text
    
    final_srt_filename = f"final_subtitles_{current_time}.srt"
    final_srt.save(final_srt_filename, encoding='utf-8')
    
    # Create subtitle clips and merge with video
    subtitles = pysrt.open(final_srt_filename, encoding='utf-8')
    subtitle_clips = create_subtitle_clips(subtitles, video.size)
    final_clip = CompositeVideoClip([video] + subtitle_clips)
    
    # Save video with subtitles
    temp_output_path = add_suffix_to_filename(output_path, "temp")
    ensure_directory_exists(os.path.dirname(temp_output_path))
    final_clip.write_videofile(temp_output_path, codec='libx264', fps=video.fps, preset='fast')
    
    # Reencode video
    reencode_video(temp_output_path, output_path)
    
    # Remove temporary files
    os.remove(temp_output_path)
    os.remove(wav_filename)
    os.remove(final_srt_filename)

if __name__ == "__main__":
    video_path = "path_to_your_video.mp4"
    output_path = "path_to_output_video_traduction.mp4"
    process_without_api(video_path, output_path)
