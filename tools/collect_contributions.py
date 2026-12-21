#!/usr/bin/env python3
"""Takes results that helpers sent in, checks them, and sums them up.

Usage: tools/collect_contributions.py <store> [<file or folder> ...]

Files are what the program for helpers saves, or the text of a filled-in page. Each one is read as data only and never run.
What is fine is kept as <store>/<kind>/<number>.json; the same result counts once, however often it arrives. What is not fine
is named with the reason and stays where it is. At the end comes a summary of the whole store, also without new files.
Keep the store outside of this repository. The exit code is 1 if something was refused.
"""

import argparse
import base64
import collections
import hashlib
import json
import math
import os
import pathlib
import re
import struct
import sys

LARGEST_FILE = 64 << 20
MOST_STEPS = 30 * 60 * 60  # half an hour, 60 steps per second
FARTHEST = 100000.0  # metres, or radians
KIND = {"test", "judgement", "way", "network"}


class Refused(Exception):
    """The reason, for people to read."""


def need(condition, reason):
    if not condition:
        raise Refused(reason)


def is_number(value, low, high):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


def is_text(value, longest, empty=False):
    return isinstance(value, str) and (empty or value != "") and len(value) <= longest and value.isprintable()


def only_keys(value, keys, what):
    need(isinstance(value, dict) and set(value) == set(keys), f"{what} has other fields than expected")


def check_test(content):
    only_keys(content, {"gpu", "driver", "system", "image", "calculates_correctly", "milliseconds"}, "the test")
    for name in ("gpu", "driver", "system", "image"):
        need(is_text(content[name], 200, empty=name == "driver"), f"'{name}' is not a short text")
    need(isinstance(content["calculates_correctly"], bool), "'calculates_correctly' is not true or false")
    times = content["milliseconds"]
    need(isinstance(times, list) and len(times) <= 32, "the list of times is not usable")
    for entry in times:
        only_keys(entry, {"channels", "bits", "median", "slow", "planned"}, "a time")
        need(is_number(entry["channels"], 4, 256) and entry["bits"] in (8, 16) and isinstance(entry["planned"], bool), "a time is not usable")
        need(is_number(entry["median"], 0.001, 10000) and is_number(entry["slow"], entry["median"], 10000), "a time is impossible")


def check_judgement(content):
    only_keys(content, {"clips", "answers"}, "the judgement")
    need(is_text(content["clips"], 100), "the name of the clips is not a short text")
    answers = content["answers"]
    need(isinstance(answers, list) and 0 < len(answers) <= 1000, "there are no answers, or too many")
    for answer in answers:
        only_keys(answer, {"pair", "better", "swapped", "seconds"}, "an answer")
        need(is_text(answer["pair"], 100) and answer["better"] in ("first", "second", "none"), "an answer is not usable")
        need(isinstance(answer["swapped"], bool) and is_number(answer["seconds"], 0, 86400), "an answer is not usable")
    need(len({answer["pair"] for answer in answers}) == len(answers), "a pair was judged twice")


def check_way(content):
    only_keys(content, {"format", "scene", "rate", "steps"}, "the way")
    need(content["format"] == 1 and content["rate"] == 60 and is_text(content["scene"], 64), "the way has an unknown format")
    steps = content["steps"]
    need(isinstance(steps, list) and 0 < len(steps) <= MOST_STEPS, "the way is empty or too long")
    for step in steps:
        usable = isinstance(step, list) and len(step) == 5 and all(is_number(value, -FARTHEST, FARTHEST) for value in step)
        need(usable, "a step of the way is not usable")


def network_values(channels, decisions=3):
    """decisions: 3 for each output pixel with a round Gaussian, 5 with an elliptical one."""
    c = channels
    layers = [(3, 48, c), (3, c, c), (3, c, 2 * c), (3, 2 * c, 2 * c), (3, 2 * c, 4 * c), (3, 4 * c, 4 * c),
              (1, 4 * c, 2 * c), (3, 2 * c, 2 * c), (1, 2 * c, c), (3, c, c), (3, c, 16 * decisions)]  # fmt: skip
    return sum((inputs * kernel * kernel + 1) * outputs for kernel, inputs, outputs in layers)


def check_network(content):
    only_keys(content, {"gpu", "started_from", "steps", "smaller_error", "network"}, "the network")
    need(is_text(content["gpu"], 200, empty=True), "'gpu' is not a short text")
    need(isinstance(content["started_from"], str) and re.fullmatch(r"([0-9a-f]{16})?", content["started_from"]), "'started_from' is not a number")
    need(is_number(content["steps"], 1, 1e9) and is_number(content["smaller_error"], -100, 100), "the result of the training is impossible")
    need(isinstance(content["network"], str), "the network is missing")
    try:
        raw = base64.b64decode(content["network"], validate=True)
    except ValueError:
        raise Refused("the network is damaged") from None
    need(len(raw) > 12 and raw[:4] == b"SPNW", "this is not a network")
    version, channels = struct.unpack("<2I", raw[4:12])
    # Version 1 knows only round networks, version 2 names how many decisions the network makes.
    start, decisions = (12, 3) if version == 1 else (16, struct.unpack("<I", raw[12:16])[0] if len(raw) >= 16 else 0)
    need(version in (1, 2) and channels in (16, 24, 32, 48) and decisions in (3, 5), "the network has an unknown format")
    need(len(raw) == start + 4 * network_values(channels, decisions), "the network has the wrong size")
    need(all(math.isfinite(v) and abs(v) < 1000 for (v,) in struct.iter_unpack("<f", raw[start:])), "the network contains impossible numbers")


CHECKS = {"test": check_test, "judgement": check_judgement, "way": check_way, "network": check_network}


def read(text):
    """The contribution in a file or a filled-in page. Raises Refused."""
    page = re.search(r"```json\s*\n(.*?)\n\s*```", text, re.DOTALL)
    text = (page.group(1) if page else text).strip()

    def constant(name):
        raise Refused(f"it contains {name}, which is not a number")

    try:
        whole = json.loads(text, parse_constant=constant)
    except (ValueError, RecursionError):
        raise Refused("this is not a result of the program for helpers") from None
    need(isinstance(whole, dict) and whole.get("format") == 1, "this is not a result of the program for helpers")
    only_keys(whole, {"format", "kind", "number", "version", "licence", "content"}, "the file")
    need(isinstance(whole["kind"], str) and whole["kind"] in KIND, "it is of an unknown kind")
    need(whole["licence"] == "CC0-1.0", "it is not free to use (CC0)")
    need(is_text(whole["version"], 50), "the version is not a short text")
    # The program calculates the number from exactly these characters. They come first in its files.
    start = '{"content":'
    need(text.startswith(start), "it was changed after it was saved")
    end = json.JSONDecoder().raw_decode(text, len(start))[1]
    number = hashlib.sha256((whole["kind"] + text[len(start) : end]).encode()).hexdigest()[:16]
    need(whole["number"] == number, "it was changed or damaged after it was saved")
    CHECKS[whole["kind"]](whole["content"])
    return whole, text


def take(store, path):
    """Returns whether the contribution is new."""
    need(path.stat().st_size <= LARGEST_FILE, "it is too large")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise Refused("this is not a text file") from None
    whole, text = read(text)
    target = store / whole["kind"] / f"{whole['number']}.json"
    if target.exists():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(".part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, target)
    return True


def kept(store, kind):
    for path in sorted((store / kind).glob("*.json")):
        yield path.stem, json.loads(path.read_text(encoding="utf-8"))["content"]


def chance(wins, losses):
    """How often a fair coin would be at least this uneven."""
    n, most = wins + losses, max(wins, losses)
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(most, n + 1)) / 2**n) if n else 1.0


def summarize(store):
    print("\nSpeed of the planned network (ms)")
    for _, test in kept(store, "test"):
        planned = {entry["bits"]: entry["median"] for entry in test["milliseconds"] if entry["planned"]}
        times = ", ".join(f"{bits} bits {planned[bits]:.2f}" for bits in sorted(planned)) or "not measured"
        wrong = "" if test["calculates_correctly"] else "  CALCULATES WRONGLY"
        print(f"  {test['gpu']} | {test['driver']} | {test['system']}: {times}{wrong}")

    print("\nJudgements: how often each version was better")
    votes = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
    people = collections.Counter()
    for _, judgement in kept(store, "judgement"):
        people[judgement["clips"]] += 1
        for answer in judgement["answers"]:
            votes[judgement["clips"]][answer["pair"]][answer["better"]] += 1
    for clips, pairs in sorted(votes.items()):
        print(f"  {clips}, {people[clips]} results")
        for pair, count in [*sorted(pairs.items()), ("all", sum(pairs.values(), collections.Counter()))]:
            print(f"    {pair:20} first {count['first']:4}  second {count['second']:4}  no difference {count['none']:4}")
        # Answers of one person hang together, so this is only a first hint while few take part.
        print(f"    chance that this is luck, if all answers were independent: {chance(count['first'], count['second']):.3f}")

    print("\nWays")
    seconds = collections.Counter()
    for _, way in kept(store, "way"):
        seconds[way["scene"]] += len(way["steps"]) / way["rate"]
    for scene, time in sorted(seconds.items()):
        print(f"  {scene}: {time / 60:.1f} minutes")

    print("\nNetworks, to be measured by us before they count")
    for number, network in kept(store, "network"):
        print(f"  {number} from {network['started_from'] or 'nothing'}, {network['steps']:.0f} steps, says {network['smaller_error']:+.2%} smaller error")


def main():
    parser = argparse.ArgumentParser(description="Takes results of helpers, checks them, and sums them up.")
    parser.add_argument("store", type=pathlib.Path)
    parser.add_argument("sources", type=pathlib.Path, nargs="*")
    arguments = parser.parse_args()
    files = []
    for source in arguments.sources:
        files += sorted(path for path in source.rglob("*") if path.is_file() and not path.is_symlink()) if source.is_dir() else [source]
    counted = collections.Counter()
    for path in files:
        try:
            new = take(arguments.store, path)
            counted["new" if new else "known"] += 1
        except (Refused, OSError) as problem:
            counted["refused"] += 1
            print(f"refused: {path}: {problem}", file=sys.stderr)
    if files:
        print(f"{counted['new']} new, {counted['known']} already known, {counted['refused']} refused")
    summarize(arguments.store)
    sys.exit(counted["refused"] > 0)


if __name__ == "__main__":
    main()
