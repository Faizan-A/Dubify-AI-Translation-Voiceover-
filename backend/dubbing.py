# import os
# import subprocess
# import whisper
# from googletrans import Translator
# from gtts import gTTS

# def transcribe_with_timestamps(audio_path):
#     model = whisper.load_model("tiny")
#     result = model.transcribe(audio_path)
#     return result["segments"]

# def translate_text(text, target_lang="hi"):
#     translator = Translator()
#     return translator.translate(text, dest=target_lang).text

# def generate_segment_audio(text, filename, lang="hi"):
#     tts = gTTS(text=text, lang=lang)
#     tts.save(filename)

# def adjust_audio_timing(input_audio, output_audio, target_duration):
#     result = subprocess.run(
#         ["ffprobe", "-v", "error", "-show_entries", "format=duration",
#          "-of", "default=noprint_wrappers=1:nokey=1", input_audio],
#         capture_output=True, text=True
#     )
#     actual_duration = float(result.stdout.strip())
#     speed = actual_duration / target_duration
#     speed = max(0.5, min(2.0, speed))
#     subprocess.run([
#         "ffmpeg", "-y", "-i", input_audio,
#         "-filter:a", f"atempo={speed}",
#         output_audio
#     ])

# def stitch_audio(segments, lang="hi", output_file="dubbed_final.wav"):
#     concat_list = []
#     temp_files = []
#     for seg in segments:
#         start, end, text = seg["start"], seg["end"], seg["text"]
#         duration = end - start
#         raw_file = f"seg_{seg['id']}_raw.wav"
#         adj_file = f"seg_{seg['id']}.wav"
#         translated = translate_text(text, target_lang=lang)
#         generate_segment_audio(translated, raw_file, lang=lang)
#         adjust_audio_timing(raw_file, adj_file, duration)
#         temp_files.append(adj_file)
#         concat_list.append(f"file '{adj_file}'")

#     with open("concat.txt", "w", encoding="utf-8") as f:
#         f.write("\n".join(concat_list))
#     subprocess.run([
#         "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt",
#         "-c", "copy", output_file
#     ])
#     return output_file

# def merge_audio_video(video_path, dubbed_audio, output_path):
#     subprocess.run([
#         "ffmpeg", "-y",
#         "-i", video_path,
#         "-i", dubbed_audio,
#         "-c:v", "copy",
#         "-map", "0:v:0",
#         "-map", "1:a:0",
#         "-shortest",
#         output_path
#     ])

# def process_video(video_path, output_path, lang="hi"):
#     os.makedirs("temp_audio", exist_ok=True)
#     audio_path = "temp_audio/input_audio.wav"
#     subprocess.run(["ffmpeg", "-y", "-i", video_path, "-q:a", "0", "-map", "a", audio_path])
#     segments = transcribe_with_timestamps(audio_path)
#     dubbed_audio = stitch_audio(segments, lang=lang, output_file="temp_audio/dubbed_final.wav")
#     merge_audio_video(video_path, dubbed_audio, output_path)








import os
import subprocess
import whisper
from googletrans import Translator
from gtts import gTTS

TEMP_DIR = "temp_audio"

def transcribe_with_timestamps(audio_path):
    model = whisper.load_model("tiny")
    result = model.transcribe(audio_path)
    return result["segments"]

def translate_text(text, target_lang):
    return Translator().translate(text, dest=target_lang).text

def generate_tts(text, out_path, lang):
    gTTS(text=text, lang=lang).save(out_path)

def stitch_audio(segments, lang):
    os.makedirs(TEMP_DIR, exist_ok=True)

    concat_file = os.path.join(TEMP_DIR, "concat.txt")
    concat_lines = []

    for i, seg in enumerate(segments):
        raw_mp3 = os.path.join(TEMP_DIR, f"seg_{i}_raw.mp3")
        seg_wav = os.path.join(TEMP_DIR, f"seg_{i}.wav")

        translated = translate_text(seg["text"], lang)
        generate_tts(translated, raw_mp3, lang)

        subprocess.run([
            "ffmpeg", "-y",
            "-i", raw_mp3,
            "-acodec", "pcm_s16le",
            seg_wav
        ], check=True)

        concat_lines.append(f"file '{os.path.abspath(seg_wav)}'")

    with open(concat_file, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_lines))

    final_audio = os.path.join(TEMP_DIR, "dubbed_final.wav")
    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", concat_file,
        "-acodec", "pcm_s16le",
        final_audio
    ], check=True)

    return final_audio

def process_video(video_path, output_path, lang):
    os.makedirs(TEMP_DIR, exist_ok=True)

    input_audio = os.path.join(TEMP_DIR, "input.wav")

    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        input_audio
    ], check=True)

    segments = transcribe_with_timestamps(input_audio)

    if not segments:
        raise RuntimeError("No speech detected in video")

    dubbed_audio = stitch_audio(segments, lang)

    subprocess.run([
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", dubbed_audio,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        output_path
    ], check=True)
