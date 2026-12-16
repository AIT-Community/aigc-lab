"""Check the review sequence and evidence for the current playable short-drama cut."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

ROUNDS = {
    "writer": ("goal", "cause", "payoff"),
    "director": ("performance", "blocking", "framing"),
    "continuity": ("state", "cut"),
    "editor": ("pacing", "sound"),
    "comedy": ("comic_setup", "comic_turn", "comic_reaction", "comic_payoff"),
}
METHODS = {
    "writer": {"script"},
    "director": {"frames", "playback"},
    "continuity": {"frames", "playback"},
    "editor": {"playback"},
    "comedy": {"blind_playback"},
}
SPAN_KEYS = {("director", "blocking"), ("continuity", "cut"),
             ("editor", "pacing"), ("comedy", "comic_payoff")}
DUO_CAT_EVIDENCE = {
    "writer": {"character_work", "comic_turn"},
    "director": {"reaction", "resumption"},
    "continuity": {"work_handoff"},
    "editor": set(),
    "comedy": {"character_appeal"},
}
AUDIO_CHECKS = {
    "silent": "silence_verified",
    "internal": "listened",
    "user": "user_pending",
}


class InvalidReview(ValueError):
    """The ledger does not support the claimed decision."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InvalidReview(message)


def has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def number(value: object) -> bool:
    return type(value) in {float, int} and math.isfinite(value)


def digest(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def load_ledger(path: Path) -> tuple[dict[str, Any], dict[str, Path], str]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(data, dict) and type(data.get("schema")) is int
            and data["schema"] == 1, "清单需使用 schema 1。")
    require(has_text(data.get("scope")), "请说明受审片段或集数。")
    require(data.get("phase") in ("preview", "film"), "phase 须为 preview 或 film。")
    require(number(data.get("seconds")) and data["seconds"] > 0, "请登记实际播放秒数。")
    require(data.get("audio_scope") in tuple(AUDIO_CHECKS), "请登记已约定的声音范围。")
    for field in ("makers", "locks"):
        items = data.get(field)
        require(isinstance(items, list) and all(has_text(item) for item in items),
                f"{field} 须为文本列表。")
    require(bool(data["makers"]), "请登记当前候选的制作人。")
    records = data.get("reviews")
    require(isinstance(records, list) and all(isinstance(item, dict) for item in records),
            "reviews 须为对象列表。")
    require(all(isinstance(item.get("snapshot"), str)
                and re.fullmatch(r"[0-9a-f]{64}", item["snapshot"]) for item in records),
            "每条审核记录都需登记有效的版本指纹。")
    if "duo_cat" in data:
        profile = data["duo_cat"]
        require(isinstance(profile, dict) and profile.keys() <= {"exchange_seconds"},
                "duo_cat 须为对象，仅支持单段短打闹的 exchange_seconds。")
        if "exchange_seconds" in profile:
            bounds = profile["exchange_seconds"]
            require(isinstance(bounds, list) and len(bounds) == 2 and all(number(x) for x in bounds)
                    and 0 < bounds[0] <= bounds[1] <= data["seconds"],
                    "exchange_seconds 须为有效的片内最短和最长时长。")
    files = data.get("files")
    require(isinstance(files, dict) and {"script", "board", "playable"} <= files.keys(),
            "files 需包含剧本、镜头表和实际播放文件。")
    base = path.parent.resolve()
    paths = {}
    inputs = {}
    for role, locator in files.items():
        require(has_text(role) and has_text(locator), "文件标识和路径须为非空文本。")
        relative = Path(locator)
        target = (base / relative).resolve()
        require(not relative.is_absolute() and target.is_relative_to(base)
                and target.is_file() and target.stat().st_size > 0,
                f"无法读取审核文件 {locator}。文件须非空且位于清单目录内。")
        paths[role] = target
        with target.open("rb") as handle:
            inputs[role] = [target.relative_to(base).as_posix(),
                            hashlib.file_digest(handle, "sha256").hexdigest()]
    header = {key: data[key] for key in ("schema", "scope", "phase", "seconds", "audio_scope", "locks", "makers")}
    if "duo_cat" in data:
        header["duo_cat"] = data["duo_cat"]
    return data, paths, digest({**header, "script_range": data.get("script_range"), "files": inputs})


def validate_evidence(evidence: object, role: str, seconds: float, script_range: list[int], passing: bool) -> None:
    require(isinstance(evidence, dict) and bool(evidence), f"{role} 缺证据。")
    for name, proof in evidence.items():
        require(isinstance(proof, dict) and has_text(proof.get("observation")),
                f"{role} / {name} 缺具体观察。")
        if role == "writer":
            line = proof.get("line")
            require(type(line) is int and script_range[0] <= line <= script_range[1],
                    f"{name} 的剧本行号超出受审范围。")
        else:
            interval = proof.get("time")
            require(isinstance(interval, list) and len(interval) == 2
                    and all(number(at) for at in interval)
                    and 0 <= interval[0] <= interval[1] <= seconds,
                    f"{role} / {name} 的证据时码超出当前版本。")
            if passing and (role, name) in SPAN_KEYS:
                require(interval[0] < interval[1], f"{role} / {name} 需跨帧时段。")


def check_duo_cat_evidence(profile: dict[str, Any], role: str, evidence: dict[str, Any]) -> None:
    required = DUO_CAT_EVIDENCE[role]
    missing = required - evidence.keys()
    require(not missing, f"{role} 缺双猫专项证据：{', '.join(sorted(missing))}。")
    bounds = profile.get("exchange_seconds")
    if bounds is None or role not in {"director", "editor"}:
        return
    require("exchange" in evidence, f"{role} 缺双方短打闹的起止证据。")
    start, end = evidence["exchange"]["time"]
    duration = end - start
    require(start < end and bounds[0] - 1e-9 <= duration <= bounds[1] + 1e-9,
            f"{role} 的短打闹实测 {duration:.2f} 秒，超出本段设定 {bounds[0]}–{bounds[1]} 秒。")
    if role == "director":
        require(evidence["reaction"]["time"][0] <= start <= end <= evidence["resumption"]["time"][1],
                "双方短打闹须接在失误反应之后，复工之前。")


def inspect(path: Path, through: str | None = None) -> dict[str, Any]:
    data, files, snapshot = load_ledger(path)
    rounds = tuple(ROUNDS)
    previous = snapshot
    passed = []
    reviewer_roles: dict[str, str] = {}
    makers = {name.strip().casefold() for name in data["makers"]}
    # Retired audience decisions remain in the ledger as history.
    records = [record for record in data["reviews"]
               if record.get("snapshot") == snapshot and record.get("round") != "audience"]
    script_lines = len(files["script"].read_text(encoding="utf-8-sig").splitlines())
    script_range = data.get("script_range")
    if script_range is None:
        script_range = [1, script_lines]
    require(isinstance(script_range, list) and len(script_range) == 2
            and all(type(line) is int for line in script_range)
            and 1 <= script_range[0] <= script_range[1] <= script_lines,
            "script_range 须为受审剧本的有效起止行号。")
    decision = "pending"
    reason = "缺当前轮的有效审核记录。"
    returned_to = None
    user_listening_pending = False

    for record in records:
        expected = rounds[len(passed)] if len(passed) < len(rounds) else None
        require(decision != "reject", "当前版本已退回。请关联返修后的版本再续审。")
        require(expected is not None and record.get("round") == expected,
                f"审核顺序不符，当前应审 {expected or '无'}。")
        require(record.get("previous") == previous, f"{expected} 未接到当前上一轮的交接。")
        reviewer = record.get("reviewer")
        require(has_text(reviewer), f"{expected} 缺审阅者。")
        reviewer_id = reviewer.strip().casefold()
        reviewer_roles.setdefault(reviewer_id, expected)
        decision = record.get("decision")
        require(decision in ("pending", "reject", "pass"), f"{expected} 的结论无效。")

        if decision != "pass":
            reason = record.get("reason")
            require(has_text(reason), f"{expected} 缺待补或退回原因。")
            if decision == "reject":
                returned_to = record.get("return_to")
                require(has_text(returned_to), f"{expected} 未记录返修岗位。")
                validate_evidence(record.get("evidence"), expected, data["seconds"], script_range, False)
            continue

        require(reviewer_id not in makers, f"{expected} 的制作人自检不能计作独立通过。")
        require(reviewer_roles[reviewer_id] == expected, f"{expected} 需使用未参加前轮的审阅者。")
        require(record.get("method") in tuple(METHODS[expected]),
                f"{expected} 未采用该轮要求的取证方式。")
        evidence = record.get("evidence")
        validate_evidence(evidence, expected, data["seconds"], script_range, True)
        require(set(ROUNDS[expected]) <= evidence.keys(), f"{expected} 缺该轮的必答证据。")
        if "duo_cat" in data:
            check_duo_cat_evidence(data["duo_cat"], expected, evidence)
        require(has_text(record.get("handoff")), f"{expected} 缺交接。")
        if expected == "editor":
            require(record.get("audio_check") == AUDIO_CHECKS[data["audio_scope"]],
                    "音轨或抽样证据不足以确认已定的声音审核。")
            user_listening_pending = data["audio_scope"] == "user"
        previous = digest(record)
        passed.append(expected)
        reason = "缺当前轮的有效审核记录。"
        if expected == through:
            break

    next_round = rounds[len(passed)] if len(passed) < len(rounds) else None
    prefix_passed = through in passed and next_round is not None
    if next_round is None:
        status = "passed"
    elif prefix_passed:
        status = "prefix_passed"
    elif decision == "reject":
        status = "rejected"
    else:
        status = "pending"
    return {
        "scope": data["scope"],
        "phase": data["phase"],
        "snapshot": snapshot,
        "passed": passed,
        "next_round": next_round,
        "previous": previous,
        "status": status,
        "reason": reason if status in {"pending", "rejected"} else None,
        "return_to": returned_to,
        "user_listening_pending": user_listening_pending,
        "historical_reviews": len(data["reviews"]) - len(records),
    }


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("status", "check"))
    cli.add_argument("ledger", type=Path)
    cli.add_argument("--through", choices=tuple(ROUNDS), default="comedy",
                     help="check only, through and including this review round")
    args = cli.parse_args()
    try:
        prefix = args.through if args.command == "check" and args.through != "comedy" else None
        result = inspect(args.ledger, through=prefix)
    except (OSError, ValueError, OverflowError) as error:
        print(json.dumps({"status": "invalid", "reason": str(error)}, ensure_ascii=False))
        return 2
    if args.command == "check":
        ok = args.through in result["passed"]
        result["requested_check"] = {"through": args.through, "passed": ok}
    else:
        ok = True
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
