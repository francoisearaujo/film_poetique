from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont
import os, textwrap

# Dossier contenant tes images
IMAGE_FOLDER = "images"
AUDIO_FILE = "piano piano.mp3"
OUTPUT = "film_final.mp4"

WIDTH, HEIGHT = 1280, 720
PHOTO_DURATION = 10
FADE_DURATION = 1

texts = [
    "Devant cette photo, le temps semble s’arrêter.",
    "C’est une de ces images qui restent gravées, une sorte d’ancre flottante dans l’océan de ma mémoire.",
    "Ma fille, toute petite encore, blottie dans mes bras.",
    "Ses yeux grands ouverts sur le monde, des éclats de lumière pure.",
    "Encore ignorants du chaos des jours, des questions qui viendront plus tard.",
    "Ses petits doigts qui s’agrippent à moi comme pour s’assurer que tout est bien réel.",
    "Mais elle le sait. C’est pour cela qu’elle regarde ailleurs.",
    "Et moi, je la tiens avec toute la tendresse dont je suis capable.",
    "Cette photo, c’est la sérénité de l’instant, où nos cœurs battent à l’unisson.",
    "Dans ses bras minuscules, je retrouve une version de moi que j’avais presque oubliée.",
    "« Donnez à ceux que vous aimez des ailes pour voler, des racines pour revenir et des raisons de rester. »\n\nMusique : Adoración Araujo"
]

def make_text_overlay(text, duration):
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fond doux derrière le texte
    draw.rectangle((80, 520, 1200, 690), fill=(0, 0, 0, 120))

    wrapped = textwrap.fill(text, width=55)

    try:
        font = ImageFont.truetype("DejaVuSerif-Italic.ttf", 34)
    except:
        font = ImageFont.load_default()

    # Petites fleurs en bas
    flowers = "✿ ✽ ❀ ✿ ✽ ❀"
    draw.text((90, 500), flowers, font=font, fill=(255, 220, 180, 180))

    # Texte
    draw.multiline_text(
        (110, 545),
        wrapped,
        font=font,
        fill=(255, 245, 230, 255),
        spacing=8
    )

    img.save("text_overlay.png")

    return (
        ImageClip("text_overlay.png")
        .set_duration(duration)
        .fadein(1)
    )

def prepare_image(path):
    img = Image.open(path).convert("RGB")
    img.thumbnail((WIDTH, HEIGHT))

    canvas = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    x = (WIDTH - img.width) // 2
    y = (HEIGHT - img.height) // 2
    canvas.paste(img, (x, y))

    out = "temp_frame.jpg"
    canvas.save(out, quality=95)
    return out

image_files = sorted([
    os.path.join(IMAGE_FOLDER, f)
    for f in os.listdir(IMAGE_FOLDER)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
])

clips = []

for i, img_path in enumerate(image_files):
    frame = prepare_image(img_path)

    base = (
        ImageClip(frame)
        .set_duration(PHOTO_DURATION)
        .fadein(FADE_DURATION)
        .fadeout(FADE_DURATION)
    )

    text = texts[i] if i < len(texts) else ""
    overlay = make_text_overlay(text, PHOTO_DURATION)

    clip = CompositeVideoClip([base, overlay])
    clips.append(clip)

video = concatenate_videoclips(clips, method="compose", padding=-FADE_DURATION)

audio = AudioFileClip(AUDIO_FILE)

if audio.duration < video.duration:
    audio = afx.audio_loop(audio, duration=video.duration)
else:
    audio = audio.subclip(0, video.duration)

audio = audio.audio_fadein(2).audio_fadeout(4)

video = video.set_audio(audio)

video.write_videofile(
    OUTPUT,
    fps=24,
    codec="libx264",
    audio_codec="aac",
    preset="medium",
    bitrate="3000k"
)