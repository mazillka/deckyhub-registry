"""Machine translations of plugin descriptions and release notes (translate.yml).

    python scripts/translate.py <out dir> --apps apps.json... --index releases.json...
        [--old <last translations dir>] [--models <model cache dir>] [--minutes 45]

Translated offline, on the runner, with Mozilla's Firefox Translations models (the ones
Firefox uses to translate pages on your computer) and their Bergamot engine: the text is
sent to no translation service, and no account or key is needed. The models are read from
Firefox's own model list (Remote Settings) and checked against its SHA-256.

Writes <out dir>/<locale>/descriptions.json and notes.json for each DeckyHub language:
{"generatedAt", "model", "texts": {key: translation}}. key is text_key() of the English text
exactly as DeckyHub has it (an app's description in apps.json, a release's body in
releases.json), so a reader looks up the text it is showing, and English that changed simply
has no translation until the next run. Notes are translated as the plain text DeckyHub shows
(plain_notes(), like the plugin's plainNotes()), for each plugin's newest release and newest
stable release. Translations of text still listed are kept from the last run; a run stops
starting new ones after --minutes, and the next run carries on.
"""

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# DeckyHub's locale (src/i18n) -> Firefox Translations' language code. Firefox has one
# Portuguese model, so pt and ptPT get the same text.
LOCALES = {
    "uk": "uk", "ru": "ru", "es": "es", "de": "de", "fr": "fr", "it": "it", "pl": "pl", "tr": "tr",
    "nl": "nl", "cs": "cs", "ja": "ja", "ko": "ko", "zh": "zh-Hans", "zhTW": "zh-Hant", "pt": "pt", "ptPT": "pt",
}
MODELS_URL = "https://firefox.settings.services.mozilla.com/v1/buckets/main/collections/translations-models/records"
ATTACHMENTS_URL = "https://firefox-settings-attachments.cdn.mozilla.net/"
# Release notes are cut to this many characters before translating: DeckyHub shows the start.
NOTES_LIMIT = 4000
# Texts per translate call: the engine is much faster on many lines at once, and the
# deadline is checked between calls.
BATCH = 50
_URL = re.compile(r"https?://\S+")
_CODE = re.compile(r"`[^`]+`")
_PREFIX = re.compile(r"^([ \t]*(?:(?:•|\d+[.)])[ \t]+|>[ \t]*)*)(.*)$")


def text_key(text: str) -> str:
    """The first 16 hex digits of the SHA-256 of the UTF-8 text: what readers look up."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def plain_notes(notes: str) -> str:
    """deckyhub-plugin's plainNotes() (src/notes.ts): notes as DeckyHub shows them."""
    previous = None
    while previous != notes:
        previous = notes
        notes = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]*>", "", notes)
    notes = notes.replace("\r\n", "\n").replace("\r", "\n")
    notes = re.sub(r"^#{1,6}[ \t]*", "", notes, flags=re.MULTILINE)
    notes = re.sub(r"\*\*|__", "", notes)
    notes = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", notes)
    notes = re.sub(r"^[ \t]*[-*][ \t]+", "• ", notes, flags=re.MULTILINE)
    return re.sub(r"\n{3,}", "\n\n", notes).strip()


def translate_texts(texts: list[str], translate) -> list[str]:
    """texts translated line by line, in one translate(list of str) -> list of str call. A
    line's bullet or number stays as it is; a line without letters, inside a ``` block, or
    whose translation lost a link or `code` the line had, stays English."""
    split = [[_PREFIX.match(line).groups() for line in text.split("\n")] for text in texts]
    lines = [[prefix + body for prefix, body in parts] for parts in split]
    todo = []
    for i, parts in enumerate(split):
        fenced = False
        for j, (_, body) in enumerate(parts):
            if body.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and re.search(r"[^\W\d_]", _URL.sub("", body)):
                todo.append((i, j))
    for (i, j), translated in zip(todo, translate([split[i][j][1] for i, j in todo])):
        prefix, body = split[i][j]
        if translated.strip() and all(item in translated for item in _URL.findall(body) + _CODE.findall(body)):
            lines[i][j] = prefix + translated
    return ["\n".join(text) for text in lines]


def sources(apps_files, index_files):
    """{"descriptions": [...], "notes": {key: plain text}}: every listed description, and the
    notes of each plugin's newest release and newest stable release."""
    descriptions, notes = {}, {}
    for path in apps_files:
        for app in json.loads(Path(path).read_text(encoding="utf-8")).get("apps", []):
            if isinstance(app.get("description"), str) and app["description"].strip():
                descriptions[text_key(app["description"])] = app["description"]
    for path in index_files:
        for releases in json.loads(Path(path).read_text(encoding="utf-8")).get("releases", {}).values():
            stable = next((release for release in releases if not release.get("prerelease")), None)
            for release in filter(None, [releases[0] if releases else None, stable]):
                body = release.get("body")
                if isinstance(body, str) and (shown := plain_notes(body)):
                    notes[text_key(body)] = shown[:NOTES_LIMIT]
    return {"descriptions": descriptions, "notes": notes}


def _version(record):
    """"2.1" -> (2, 1, 1, 0); an alpha, "2.1a3" -> (2, 1, 0, 3), sorts below it."""
    found = re.fullmatch(r"(\d+)\.(\d+)(?:a(\d+))?", record.get("version", ""))
    return (int(found[1]), int(found[2]), 0 if found[3] else 1, int(found[3] or 0)) if found else (-1,)


def _for_desktop_release(record):
    """Firefox gives this file to its desktop release users: no filter, or only one that
    leaves Android out (Nightly-only and Android-only files are skipped)."""
    rule = (record.get("filter_expression") or "").strip()
    return not rule or rule.startswith("env.appinfo.OS != 'Android'")


def model_files(records, language):
    """{fileType: record} of the newest English-to-language model Firefox gives its
    desktop release users, or None."""
    usable = [r for r in records if r.get("fromLang") == "en" and r.get("toLang") == language and _for_desktop_release(r)]
    if not usable:
        return None
    newest = max(map(_version, usable))
    files = {r["fileType"]: r for r in usable if _version(r) == newest}
    return files if "model" in files and ("vocab" in files or {"srcvocab", "trgvocab"} <= files.keys()) else None


def _download(record, folder: Path) -> Path:
    path = folder / record["name"]
    expected = record["attachment"]["hash"]
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        with urllib.request.urlopen(ATTACHMENTS_URL + record["attachment"]["location"], timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"{record['name']}: SHA-256 doesn't match Firefox's model list")
        path.write_bytes(data)
    return path


def bergamot_translator(records, language, folder: Path):
    """translate(list of str) -> list of str with the model for language, and its label."""
    import bergamot  # only the workflow installs it (Linux, Python 3.10)

    files = model_files(records, language)
    if not files:
        return None, None
    folder = folder / language
    folder.mkdir(parents=True, exist_ok=True)
    paths = {kind: _download(record, folder) for kind, record in files.items()}
    vocabs = [paths.get("srcvocab", paths.get("vocab")), paths.get("trgvocab", paths.get("vocab"))]
    config = {
        "models": [str(paths["model"])], "vocabs": [str(v) for v in vocabs],
        "beam-size": 1, "normalize": 1.0, "word-penalty": 0, "max-length-break": 128, "mini-batch-words": 1024,
        "workspace": 128, "max-length-factor": 2.0, "skip-cost": True, "cpu-threads": 0, "quiet": True,
        "quiet-translation": True, "gemm-precision": "int8shiftAlphaAll" if "alphas" in paths["model"].name else "int8shiftAll",
    }
    if "lex" in paths:
        config["shortlist"] = [str(paths["lex"]), False]
    (folder / "config.yml").write_text(json.dumps(config), encoding="utf-8")  # JSON is YAML
    service = bergamot.Service(bergamot.ServiceConfig(numWorkers=4, logLevel="warn"))
    model = service.modelFromConfigPath(str(folder / "config.yml"))
    options = bergamot.ResponseOptions(alignment=False, qualityScores=False, HTML=False)

    def translate(texts):
        return [response.target.text for response in service.translate(model, bergamot.VectorString(texts), options)] if texts else []

    return translate, f"Firefox Translations en-{language} {files['model']['version']}"


def run(texts, old, translate, deadline):
    """{key: translation}: old ones for texts still listed, then new ones until deadline."""
    done = {key: old[key] for key in texts if isinstance(old.get(key), str)}
    todo = [key for key in texts if key not in done]
    for start in range(0, len(todo), BATCH):
        if time.monotonic() > deadline:
            break
        keys = todo[start : start + BATCH]
        done.update(zip(keys, translate_texts([texts[key] for key in keys], translate)))
    return done


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("out")
    parser.add_argument("--apps", nargs="+", default=[])
    parser.add_argument("--index", nargs="+", default=[])
    parser.add_argument("--old")
    parser.add_argument("--models", default="models")
    parser.add_argument("--minutes", type=float, default=45)
    args = parser.parse_args(argv)
    deadline = time.monotonic() + args.minutes * 60
    found = sources([p for p in args.apps if Path(p).exists()], [p for p in args.index if Path(p).exists()])
    with urllib.request.urlopen(MODELS_URL, timeout=60) as response:
        records = json.load(response)["data"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: UP017 - runs on Python 3.10, bergamot's newest wheel
    # Descriptions for every language first: short, and on every card.
    for kind in ("descriptions", "notes"):
        for locale, language in LOCALES.items():
            old_path = Path(args.old or "", locale, f"{kind}.json")
            old = json.loads(old_path.read_text(encoding="utf-8")).get("texts", {}) if args.old and old_path.exists() else {}
            translate, label = None, None
            try:
                if time.monotonic() < deadline:
                    translate, label = bergamot_translator(records, language, Path(args.models))
            except Exception as error:  # noqa: BLE001 - one language's model mustn't stop the rest
                print(f"warning: {locale}: {error}", file=sys.stderr)
                translate, label = None, None
            texts = run(found[kind], old, translate, deadline) if translate else {k: v for k, v in old.items() if k in found[kind]}
            out = Path(args.out, locale)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{kind}.json").write_text(
                json.dumps({"generatedAt": now, "model": label, "texts": texts}, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )
            print(f"{locale} {kind}: {len(texts)}/{len(found[kind])}")


if __name__ == "__main__":
    main()
