"""双猫动作预演。按 30 秒排演，以两倍速导出 15 秒样片。"""

import argparse
from math import pi, sin
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT, FPS = 540, 960, 24
BLOCKING_SECONDS, SPEED = 30, 2
RATE = 48_000
FIRST_SQUEAK, SECOND_SQUEAK = 11.94, 27.24


def ease(t, start, end):
    phase = min(1, max(0, (t - start) / (end - start)))
    return phase * phase * (3 - 2 * phase)


def pulse(t, start, peak, end):
    return ease(t, start, peak) * (1 - ease(t, peak, end))


def bedroom():
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#413538")
    draw = ImageDraw.Draw(canvas)
    for row in range(520):
        f = row / 520
        color = tuple(round(a + (b-a)*f) for a, b in zip((46, 38, 49), (108, 74, 70)))
        draw.line((0, row, WIDTH, row), fill=color)
    draw.rounded_rectangle((64, 108, 344, 437), 12, fill="#56454b")
    draw.rectangle((80, 128, 328, 419), fill="#182634")
    draw.line((204, 132, 204, 417), fill="#695153", width=10)
    draw.line((85, 305, 323, 305), fill="#5d4a4d", width=8)
    for left, right, tint in [(20, 87, "#947078"), (53, 103, "#805c63"), (305, 382, "#8c666a")]:
        draw.polygon([(left, 88), (right, 106), (right-5, 503), (left-16, 516)], fill=tint)

    bloom = Image.new("RGBA", (WIDTH, HEIGHT))
    light = ImageDraw.Draw(bloom)
    light.ellipse((349, 164, 552, 428), fill=(252, 165, 80, 140))
    canvas.paste(bloom, (0, 0), bloom.filter(ImageFilter.GaussianBlur(42)).getchannel("A"))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((392, 430, 534, 546), fill="#624b45")
    draw.ellipse((440, 407, 501, 435), fill="#b98767")
    draw.line((473, 334, 473, 416), fill="#e5aa70", width=9)
    draw.polygon([(445, 274), (497, 274), (513, 341), (427, 341)], fill="#f6c47e")
    draw.ellipse((427, 333, 513, 348), fill="#ffe5a8")

    draw.polygon([(0, 501), (540, 510), (540, 960), (0, 960)], fill="#bc858b")
    for pillow in [(-55, 451, 206, 591), (351, 463, 602, 600)]:
        draw.rounded_rectangle(pillow, 57, fill="#d6a2a5", outline="#a97d81", width=3)
    draw.line([(0, 529), (98, 547), (262, 551), (448, 534), (540, 552)], fill="#d09ca0", width=7)
    for row in range(569, 980, 32):
        draw.line([(x, row + 3*sin(x/36+.1*row)) for x in range(-6, WIDTH+6, 6)], fill="#c59197", width=2)
    return canvas


ROOM = bedroom()


def kitten(draw, x, ground, *, gray, look, dip=0, brace=0, tap=0, lean=0, proud=0, blink=0, tail=0,
           paw_slide=0):
    main = "#858d9b" if gray else "#f8e5cc"
    cream = "#e7e2da" if gray else "#fff3df"
    edge = "#626a79" if gray else "#dbbfa5"
    shadow = "#94646b"
    draw.ellipse((x-72, ground-24, x+77, ground+12), fill=shadow)
    rear = x - 46*look
    tail_path = [(rear, ground-42), (rear-19*look, ground-55-tail*6),
                 (rear-31*look, ground-45-tail*10), (rear-28*look, ground-20-tail*9)]
    draw.line(tail_path, fill=edge, width=18, joint="curve")
    draw.line(tail_path, fill=main, width=13, joint="curve")
    draw.ellipse((x-64, ground-108, x+69, ground-9), fill=main, outline=edge, width=2)
    draw.ellipse((x-52, ground-52, x-13, ground+1), fill=main)
    draw.ellipse((x+17, ground-68, x+57, ground-9), fill=cream)

    target_paw = x + 29*look + brace*15*look + paw_slide
    tap_height = 26*tap
    fore = (target_paw, ground - tap_height)
    draw.line([(x+16*look, ground-56), (target_paw, ground-23-tap_height), fore],
              fill=cream, width=25, joint="curve")
    draw.ellipse((fore[0]-14, fore[1]-8, fore[0]+14, fore[1]+8), fill=cream, outline=edge)
    draw.ellipse((x-24, ground-21, x+9, ground+2), fill=cream, outline=edge)

    head_x = x + 23*look + lean*13
    head_y = ground - 105 + dip + abs(lean)*8
    ear_y = 52-13*proud
    draw.polygon([(head_x-43, head_y-17), (head_x-39-9*proud, head_y-ear_y),
                  (head_x-14, head_y-34)], fill=main)
    draw.polygon([(head_x+43, head_y-17), (head_x+39+9*proud, head_y-ear_y),
                  (head_x+14, head_y-34)], fill=main)
    for side in [-1, 1]:
        draw.polygon([(head_x+side*33, head_y-25), (head_x+side*(39+5*proud), head_y-ear_y+8),
                      (head_x+side*23, head_y-32)], fill="#cb9e99")
    draw.ellipse((head_x-54, head_y-43, head_x+54, head_y+38), fill=main, outline=edge, width=2)
    draw.ellipse((head_x-35, head_y+1, head_x+36, head_y+38), fill=cream)
    if gray:
        draw.polygon([(head_x-7, head_y-40), (head_x+3, head_y-39), (head_x+13, head_y+13),
                      (head_x-12, head_y+13)], fill=cream)

    for side in [-1, 1]:
        eye_x = head_x + side*20 + look*5
        eye_y = head_y - 4 + dip*.07
        eye_height = max(1.0, 9 - 6*proud - 8*blink)
        draw.ellipse((eye_x-8, eye_y-eye_height, eye_x+8, eye_y+eye_height), fill="#232c36")
        if eye_height > 3:
            draw.ellipse((eye_x-3, eye_y-eye_height+2, eye_x+.8, eye_y-eye_height+6), fill="#f6f6e7")
        if proud > .2:
            delta = side * 6 * proud
            draw.line((eye_x-9, eye_y-11+delta, eye_x+8, eye_y-11-delta), fill=edge, width=2)
    nose = (head_x + look*13, head_y+17)
    draw.polygon([(nose[0]-5, nose[1]-3), (nose[0]+5, nose[1]-3), (nose[0], nose[1]+3)], fill="#c98387")
    draw.arc((nose[0]-7, nose[1]+4, nose[0]+7, nose[1]+11), 30, 150, fill=edge, width=2)
    return nose


def draw_duck(draw, t, press):
    base = 744
    slide = round(39 * ease(t, FIRST_SQUEAK, FIRST_SQUEAK+.71))
    length = 61
    height = 30 - press * 10
    draw.ellipse((216+slide, base+4, 288+slide, base+15), fill="#95695e")
    draw.ellipse((218+slide, base-height+7, 218+slide+length, base+8), fill="#fadd4f", outline="#b78638", width=2)
    draw.ellipse((244+slide, base-height-13, 275+slide, base-height+10), fill="#ffe768", outline="#b78638", width=2)
    draw.ellipse((268+slide, base-height-1, 291+slide, base-height+7), fill="#ee9550")
    draw.ellipse((263+slide, base-height-8, 267+slide, base-height-4), fill="#332a23")
    draw.arc((222+slide, base-height+10, 264+slide, base+9), 200, 340, fill="#cf9c39", width=2)
    return 284+slide, round(base-height)


def toy(draw, t, visual_cues):
    first = pulse(t, 11.23, FIRST_SQUEAK, 12.34)
    second = pulse(t, 26.68, SECOND_SQUEAK, 27.76)
    beak_x, beak_y = draw_duck(draw, t, max(first, second))
    if visual_cues:
        loud = max(pulse(t, FIRST_SQUEAK, FIRST_SQUEAK+.14, FIRST_SQUEAK+.70),
                   pulse(t, SECOND_SQUEAK, SECOND_SQUEAK+.14, SECOND_SQUEAK+.70))
        if loud > .14:
            for reach in [12, 21]:
                draw.arc((beak_x-reach, beak_y-2*reach, beak_x+reach, beak_y+4),
                         271, 357, fill="#fff0bd", width=max(1, round(loud*4)))


def bedding(draw, reveal, t, visual_cues):
    draw.polygon([(181, 775), (224, 689), (433, 703), (465, 807), (382, 840), (221, 830)],
                 fill="#e6b478", outline="#ad795c", width=3)
    draw.line([(182, 787), (221, 829), (382, 838), (463, 808)], fill="#f0cc8f", width=4)
    if t < 13.37:
        toy(draw, t, visual_cues)
    edge = 279 - 74 * reveal
    fold = [(173, 760), (211, 693-29*reveal), (edge, 684+34*reveal),
            (edge+6, 759), (200, 790)]
    draw.polygon(fold, fill="#d09b69", outline="#a87757", width=3)
    draw.line([fold[1], fold[2], fold[3]], fill="#f1cb96", width=4)


def render(t, clean, font):
    scene = ROOM.copy()
    draw = ImageDraw.Draw(scene)
    reveal = ease(t, 6.54, 9.53)
    bedding(draw, reveal, t, not clean)
    guard = pulse(t, 1.26, 4.40, 8.6)
    first_press = pulse(t, 10.6, FIRST_SQUEAK, 12.75)
    startled = pulse(t, FIRST_SQUEAK, 12.75, 15.15)
    hide = ease(t, 13.37, 18.53)
    peek = ease(t, 19.51, 22.65)
    duck_back = ease(t, SECOND_SQUEAK+.08, 28.06)

    gray_x = 379 + 38*startled - 142*hide + 38*peek - 51*duck_back
    gray_floor = 775 - 55*startled - 41*hide
    gray_floor += 6*pulse(t, 14.6, 15.3, 16.48)
    gray_squint = .93*guard + .77*peek*(1-duck_back)
    gray_look = -.9 + .65*hide
    proud_tap = pulse(t, 1.43, 2.78, 4.08)
    face_saving_paw = pulse(t, 21.1, 23.95, 26.05)
    kitten(draw, gray_x, gray_floor, gray=True, look=gray_look, dip=36*duck_back-7*guard,
           brace=.6*guard, tap=proud_tap+.9*startled, lean=.81*startled-.23*hide,
           proud=gray_squint, blink=.21*duck_back, tail=1.6*startled,
           paw_slide=-24*face_saving_paw)
    if t >= 13.37:
        toy(draw, t, not clean)

    forward = ease(t, .38, 3.5)
    white_x = 118 + 41*forward + 53*ease(t, 13.55, 17.82)
    rising = 13*pulse(t, 7.62, 9.12, 13.1)
    turn = ease(t, 16.9, 20.0) * (1-ease(t, 23.51, 25.6))
    second_press = pulse(t, 26.72, SECOND_SQUEAK, 27.78)
    throw = pulse(t, 6.45, 8.93, 10.68)
    white_look = .92 - .45*turn
    kitten(draw, white_x, 775, gray=False, look=white_look, dip=rising,
           tap=.36*throw + .78*first_press + .78*second_press,
           brace=.33*first_press, blink=pulse(t, 18.54, 18.93, 19.35), lean=.34*turn,
           tail=.18*sin(t/1.4), paw_slide=28*throw + 48*first_press + 37*second_press)

    push = .132 + ease(t, 16.9, 24.2) * .08
    view_width = round(WIDTH * (1 - push))
    view_height = round(HEIGHT * (1 - push))
    left = (WIDTH - view_width) // 2
    top = min(HEIGHT - view_height, round(HEIGHT*push*.89))
    if push > 0:
        scene = scene.crop((left, top, left+view_width, top+view_height))
        scene = scene.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    if not clean:
        if 2.5 <= t < 6.05:
            caption = "这儿我说了算！"
        elif 20.48 <= t < 26.88:
            caption = "我是在保护你。"
        else:
            caption = ""
        if caption:
            draw = ImageDraw.Draw(scene)
            draw.text((WIDTH//2, 873), caption, font=font, anchor="mm", fill="#fff3dd",
                      stroke_width=2, stroke_fill="#382d39")
    return scene


def write_audio(path):
    signal = np.zeros(RATE * BLOCKING_SECONDS)
    for time, duration, gain in [(4.07, .21, .055), (FIRST_SQUEAK, .43, .40), (SECOND_SQUEAK, .38, .38)]:
        size = round(RATE * duration)
        t = np.arange(size) / RATE
        if time < 5:
            sound = np.sin(2*pi*166*t) * np.exp(-t*34)
        else:
            phase = 2*pi*(1050*t + 186*(1-np.exp(-t/.11))*.11 - 310*t*t)
            sound = np.sin(phase) + .31*np.sin(2*phase) + .1*np.sin(3*phase)
            sound *= np.minimum(t/.021, 1) * np.exp(-t*6.8) * np.minimum((duration-t)/.06, 1)
        start = round(time * RATE)
        signal[start:start+size] += gain*sound
    with wave.open(str(path), "wb") as tracks:
        tracks.setnchannels(1)
        tracks.setsampwidth(2)
        tracks.setframerate(RATE)
        tracks.writeframes(np.rint(np.clip(signal, -.98, .98)*32767).astype("<i2").tobytes())


def load_font(path):
    candidates = [path] if path else [
        "msyhbd.ttc", "PingFang.ttc", "NotoSansCJK-Bold.ttc", "SourceHanSansSC-Bold.otf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(str(candidate), 29)
        except OSError:
            continue
    raise SystemExit("请用 --font 指定可用的中文字体，或用 --clean 输出无字版。")


def export(clean, directory, font_path):
    directory = directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    font = None if clean else load_font(font_path)
    source = directory / ("blocking-clean.mp4" if clean else "blocking.mp4")
    preview = directory / ("animatic-clean.mp4" if clean else "animatic.mp4")
    if source.exists() or preview.exists():
        raise SystemExit("已有同名排演或样片，请用 --out 指定新目录。")
    with TemporaryDirectory(prefix=".cat-render-", dir=directory) as workspace:
        temp = Path(workspace).resolve()
        assert temp.parent == directory
        master = temp / "master.mp4"
        sample = temp / "sample.mp4"
        command = [
            "ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS), "-i", "-",
        ]
        if clean:
            command += ["-an"]
        else:
            score = temp / "squeak.wav"
            write_audio(score)
            command += ["-i", str(score), "-c:a", "aac", "-b:a", "96k"]
        command += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(master)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as writer:
            for frame in range(BLOCKING_SECONDS * FPS):
                writer.stdin.write(render(frame / FPS, clean, font).tobytes())
            writer.stdin.close()
            if writer.wait():
                raise SystemExit("30 秒排演编码失败")
        command = [
            "ffmpeg", "-v", "error", "-n", "-i", str(master), "-vf", f"setpts=PTS/{SPEED},fps={FPS}",
        ]
        command += ["-an"] if clean else ["-af", f"atempo={SPEED}", "-c:a", "aac", "-b:a", "96k"]
        command += ["-t", str(BLOCKING_SECONDS // SPEED), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(sample)]
        subprocess.run(command, check=True)
        master.replace(source)
        sample.replace(preview)
    return source, preview


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean", action="store_true", help="导出同节奏的干净画面参考")
    parser.add_argument("--font", type=Path, help="支持中文的字体文件")
    parser.add_argument("--out", type=Path, default=Path("renders"), help="本地生成目录")
    args = parser.parse_args()
    for artifact in export(args.clean, args.out, args.font):
        print(artifact)
