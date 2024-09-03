import os
import datetime
import logging
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
import pysrt
from mtranslate import translate
import assemblyai as aai
import subprocess

def time_to_seconds(time_obj):
    return time_obj.hours * 3600 + time_obj.minutes * 60 + time_obj.seconds + time_obj.milliseconds / 1000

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


def translate_to_french(text):
    return translate(text, "fr")

def ensure_directory_exists(path):
    os.makedirs(path, exist_ok=True)

def reencode_video(input_path, output_path):
    command = [
        'ffmpeg',
        '-i', input_path,
        '-c:v', 'libx264',
        '-c:a', 'aac',
        '-strict', '-2',
        output_path
    ]
    subprocess.run(command, check=True)

def process_with_api(video_path, output_path, api_key):
    # Configurer le niveau de journalisation
    logging.basicConfig(level=logging.WARNING)
    
    aai.settings.api_key = api_key
    video = VideoFileClip(video_path)
    audio = video.audio
    current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    wav_filename = f"temp_audio_{current_time}.wav"
    audio.write_audiofile(wav_filename)

    transcriber = aai.Transcriber()
    transcript = transcriber.transcribe(wav_filename)
    
    if transcript is None or transcript.id is None:
        raise ValueError("Transcription failed or no transcript was returned from the API.")

    try:
        subtitles = transcript.export_subtitles_srt()
    except Exception as e:
        raise ValueError(f"Failed to export SRT: {str(e)}")

    if subtitles:
        srt_filename = f"temp_subtitles_{current_time}.srt"
        with open(srt_filename, "w", encoding='utf-8') as f:
            f.write(subtitles)

        subtitles = pysrt.open(srt_filename, encoding='utf-8')
        for subtitle in subtitles:
            subtitle.text = translate_to_french(subtitle.text)
        subtitles.save(srt_filename, encoding='utf-8')

        subtitle_clips = create_subtitle_clips(subtitles, video.size)
        final_clip = CompositeVideoClip([video] + subtitle_clips)

        temp_output_path = f"temp_video_{current_time}.mp4"
        output_dir = os.path.dirname(output_path)
        ensure_directory_exists(output_dir)

        final_clip.write_videofile(temp_output_path, codec='libx264', fps=video.fps)

        # Réencoder la vidéo pour garantir la compatibilité avec Safari mobile
        reencode_video(temp_output_path, output_path)

        os.remove(wav_filename)
        os.remove(srt_filename)
        os.remove(temp_output_path)
    else:
        raise ValueError("No subtitles were generated.")

