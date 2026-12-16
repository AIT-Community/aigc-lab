"""Offline two-pet dialogue rehearsal. Print image briefs or a timed prompt."""
import argparse
import json
import math
from pathlib import Path
import sys


EXAMPLES = Path(__file__).resolve().parents[1] / "assets" / "pet-dialogue"


def load_object(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} 顶层应为对象")
    return data


def text(value):
    if not isinstance(value, str) or not value.strip() or "@material:" in value:
        raise ValueError("请填写非空文字，清除旧任务的素材编号")
    return value.strip()


def seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"无效秒点 {value}")
    return value


def check_cast(cast):
    text(cast["group"])
    for role in ("left", "right"):
        for field in ("name", "image", "look", "portrait", "voice"):
            text(cast[role][field])
    for field in ("name", "look", "voice"):
        if cast["left"][field].strip() == cast["right"][field].strip():
            raise ValueError(f"请区分两位角色的 {field}")
    for field in ("image", "description", "camera", "ratio"):
        text(cast["scene"][field])


def check_timeline(story):
    text(story["opening"])
    text(story["title"])
    previous = 0
    for index, beat in enumerate(story["beats"], 1):
        end = seconds(beat["end"])
        if end <= previous or not beat["events"]:
            raise ValueError(f"第 {index} 拍缺少表演或结束时间未递增")
        lines = 0
        for event in beat["events"]:
            if not isinstance(event, list) or len(event) not in (2, 3) or event[0] not in ("L", "R", "LR"):
                raise ValueError(f"第 {index} 拍需要角色、动作和可选台词")
            for item in event[1:]:
                clean = text(item).replace("{group}", "")
                if "{" in clean or "}" in clean:
                    raise ValueError(f"第 {index} 拍存在未解析的称谓")
            if len(event) == 3:
                lines += 1
        if "speech_times" in beat:
            if len(beat["speech_times"]) != lines:
                raise ValueError(f"第 {index} 拍台词和发声窗口数量不符")
            last = previous
            for start, stop in beat["speech_times"]:
                if not last <= seconds(start) < seconds(stop) <= end:
                    raise ValueError(f"第 {index} 拍发声窗口越界或重叠")
                last = stop
        previous = end
    if not previous or previous != seconds(story["seconds"]):
        raise ValueError("最后一拍应落在全片结束时刻")


def image_briefs(cast):
    for role in ("left", "right"):
        pet = cast[role]
        print(f"【{pet['name']}】单只宠物，{pet['look']}。{pet['portrait']}。"
              "依照本只宠物的照片保留斑纹方向和比例。白底柔光，平视全身，耳尖与脚爪留边，脚底有接触阴影。")
    scene = cast["scene"]
    print(f"【空景】{scene['ratio']}，{scene['description']}。{scene['camera']}。"
          "按两只宠物实际体型留出位置和行动余量。只拍场地与固定物件，画面无人、无动物、无字。")


def references(args, cast):
    root = args.media_dir or args.cast.parent
    slots = [args.pair] if args.pair else [cast["left"]["image"], cast["right"]["image"]]
    slots.append(cast["scene"]["image"])
    paths = [(root / entry).resolve() for entry in slots]
    if len(set(paths)) != len(paths):
        raise ValueError("参考图路径重复。合照请用 --pair 显式指定")
    for index, path in enumerate(paths, 1):
        status = "文件存在，待看图" if path.is_file() and path.stat().st_size else "待备图"
        print(f"图{index} {status}  {path}", file=sys.stderr)
    if args.pair:
        return "图1左侧", "图1右侧", "图2"
    return "图1", "图2", "图3"


def prompt(cast, story, refs, fps, resolution):
    left, right, room = cast["left"], cast["right"], cast["scene"]
    actors = {"L": left["name"], "R": right["name"], "LR": "两只一起"}
    print(f"【{story['title']}】\n一、生成任务")
    print(f"{story['seconds']} 秒，{room['ratio']}，{resolution}，{fps} fps。"
          "家庭手机实拍感，单镜连续观察两只宠物。按下列时间表演。")
    print("二、视觉风格")
    print(f"手机自然数字成像，保留真实毛发、接触阴影和环境明暗。{room['camera']}。")
    print("三、主要主体")
    for pet, label, side in ((left, refs[0], "左"), (right, refs[1], "右")):
        print(f"{label}的{pet['name']}开场居{side}，{pet['look']}。声线为{pet['voice']}。")
    print("参考定妆的外形，姿势按开场调度。移动和遮挡后身份与声线跟随角色。只读台词栏内的原句，各一次。"
          "说话者口鼻轻动，听者用眼神和肢体回应。")
    print(f"四、场景状态\n{refs[2]}确定环境、视点与光线。{room['description']}。{story['opening']}")
    print("五、情绪目标")
    print(text(story.get("emotion", "让观众先看出两只的不同反应，最后一拍看清谁先露馅。")))
    print("六、分段脚本")
    start = 0
    for beat in story["beats"]:
        end = beat["end"]
        camera = beat.get("camera", "同一机位连续观察")
        print(f"\n[{start:g}–{end:g} 秒｜{camera}]")
        windows = iter(beat.get("speech_times", []))
        speakers = 0
        for role, action, *speech in beat["events"]:
            name = actors[role]
            movement = action.rstrip("。").replace("{group}", cast["group"])
            print(f"画面：{name}{movement}。")
            if speech:
                speakers += 1
                line = speech[0].replace("{group}", cast["group"])
                window = next(windows, None)
                interval = f"{window[0]:g}–{window[1]:g} 秒" if window else "依本拍事件顺序"
                print(f"台词：{name}／现场原声｜{interval}｜“{line}”")
        if not speakers:
            print("台词：无")
        if beat.get("sound"):
            print("声音：" + text(beat["sound"]))
        if speakers and "speech_times" not in beat:
            print(f"{start:g}–{end:g} 秒内有 {speakers} 句，逐句起止待试音。", file=sys.stderr)
        start = end
    print("\n【负面提示词】\n避免身份和声线互串、听者跟读、抢先反应、人类手指或嘴唇、棚拍背景、字幕、品牌标识和水印。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("art", "preview"))
    parser.add_argument("--cast", type=Path, default=EXAMPLES / "cast.json")
    parser.add_argument("--story", type=Path, default=EXAMPLES / "story.json")
    parser.add_argument("--media-dir", type=Path)
    parser.add_argument("--pair", type=Path, help="双宠合照，左侧对应 L，右侧对应 R")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--resolution", default="480p")
    args = parser.parse_args()
    cast = load_object(args.cast)
    check_cast(cast)
    if args.mode == "art":
        image_briefs(cast)
        return
    if args.fps <= 0:
        parser.error("帧率需要正整数")
    story = load_object(args.story)
    check_timeline(story)
    prompt(cast, story, references(args, cast), args.fps, text(args.resolution))


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, TypeError) as error:
        sys.exit(f"对话预演输入有误：{error}")
