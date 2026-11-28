"""Finds a plugin's own updater in its code: source files or the text members of a release ZIP. Reads only; nothing
is imported or run.

detect(repo, files) -> None, or {"method": "own" | "decky", "evidence": ["path:line: code", ...]}

- own:   following the calls from a function that updates the plugin reaches code that unpacks or copies files (or
         runs an update script) in a module that knows the plugin's folder: new code goes in around Decky Loader's
         installer and its confirmation.
- decky: its code hands a new release of itself to Decky Loader's installer.

Asking GitHub whether a newer version exists is not enough, and neither is a function that updates something else
(games, add-ons, a tool the plugin manages). Obfuscated or compiled code, code fetched while running and updaters
named unlike any of these can't be seen, so finding nothing proves nothing.
"""
import ast
import re

# A GitHub release being fetched: the API, a release asset, or the "latest" page.
RELEASES = re.compile(r"releases/latest|releases/download/|/repos/[^\s\"'`]{1,80}/releases\b|/releases\?per_page|releases\.atom")
# Names that can only mean "this plugin updates itself".
SURE = r"self_?updat|ota_?updat|updat(?:e|er)_?(?:self|this_?plugin|the_?plugin|plugin$|plugin_files)|plugin_?(?:self_?)?updat(?:e$|e_install|e_apply|er\b)|(?:install|apply|perform|do|run|start|download|execute|schedule)_?(?:latest_?|the_?|this_?)?(?:plugin|self)_?updat"
# Names that mean it when the code also points at the plugin's own repository.
LIKELY = r"(?:install|apply|perform|execute|download_and_install|start_apply|run_apply)_?(?:latest_?|the_?)?(?:update|release)(?:_?internal|_?blocking|_?now)?$|update_?(?:to_?latest|from_?github)|do_?update$"
SURE_NAME = re.compile(rf"(?i)(?:{SURE})")
LIKELY_NAME = re.compile(rf"(?i)^_*(?:{LIKELY})")
# A module that is the plugin's own updater by its file name.
SELF_MODULE = re.compile(r"(?i)(^|/)(?:self_?updat\w*|plugin_?(?:self_?)?updat\w*)\.py$")
# A plainer name, which counts only in code that names its own repository.
PLAIN_MODULE = re.compile(r"(?i)(^|/)(?:updates?|updater|update_?(?:service|manager|helper|logic|checker\w*))\.py$")
# The plugin's own folder.
PLUGIN_DIR = re.compile(r"DECKY_PLUGIN_DIR|decky_plugin_dir|\bPLUGIN_DIR\b|\bplugin_dir\b|\bplugin_root\b|\bplugin_path\b|homebrew/plugins", re.I)
# Calls that put the contents of an archive or a folder in place. os.replace/os.rename alone are how settings get saved.
INSTALL_CALLS = {"extractall", "unpack_archive", "copytree"}
# The same from a shell, or an update script being run.
INSTALL_SHELL = re.compile(r"\bunzip\b|\btar\s+(?:-\w*x|x\w*f|--extract)|\bcp\s+-\w*[rRa]|\brsync\s+-|(?:ota_)?(?:self_?)?update\w*\.sh\b|install\.sh\b|(?:curl|wget)\b[^\n]{0,200}\|\s*(?:sudo\s+)?(?:ba)?sh\b")
DECKY_INSTALL = re.compile(r"utilities/install_plugins?\b")
SKIP_PATH = re.compile(
    r"(^|/)(\.[^/]+|node_modules|tests?|__tests__|docs|scripts|tools|ci|examples?|py_modules/(?:aiohttp|requests|urllib3|certifi|websockets|yaml|vdf|PIL|pip|setuptools))(/|$)"
    r"|\.d\.ts$|\.(test|spec)\.\w+$|(^|/)(test_[^/]*|[^/]*_test|rollup\.config|vite\.config|deploy|build|release|package-plugin|publish)\.(py|js|ts|mjs|sh)$",
    re.I,
)
JS = re.compile(r"\.(js|ts|tsx|jsx|mjs)$", re.I)
EVIDENCE_CHARS = 130
DEPTH = 4


def quote(path: str, text: str, line: int, column: int = 0) -> str:
    content = text.split("\n")[line - 1]
    start = max(0, column - 40)  # a minified bundle is one huge line
    return f"{path}:{line}: {content[start:start + EVIDENCE_CHARS].strip()}"


def first_match(files: dict[str, str], pattern: re.Pattern) -> str | None:
    for path in sorted(files, key=lambda p: (p.count("/"), p)):
        found = pattern.search(files[path])
        if found:
            line = files[path].count("\n", 0, found.start()) + 1
            return quote(path, files[path], line, found.start() - (files[path].rfind("\n", 0, found.start()) + 1))
    return None


def functions(files: dict[str, str]) -> dict[str, list[tuple[str, ast.AST]]]:
    index: dict[str, list[tuple[str, ast.AST]]] = {}
    for path, text in files.items():
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                index.setdefault(node.name, []).append((path, node))
    return index


def referenced(node: ast.AST) -> set[str]:
    """The names a function calls, or passes on to be called (to_thread, run_in_executor, create_task)."""
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            for target in (child.func, *child.args):
                if isinstance(target, ast.Name):
                    names.add(target.id)
                elif isinstance(target, ast.Attribute):
                    names.add(target.attr)
    return names


def docstrings(node: ast.AST) -> set[int]:
    found = set()
    for child in ast.walk(node):
        body = getattr(child, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
            found.add(id(body[0].value))
    return found


def imports(text: str, path: str) -> bool:
    """Whether this module's import lines name that module."""
    stem = path.rsplit("/", 1)[-1].removesuffix(".py")
    return re.search(rf"(?m)^\s*(?:from|import)\s[^\n]*\b{re.escape(stem)}\b", text) is not None


def installs(node: ast.AST) -> int | None:
    """The line where this function unpacks or copies files in, or None."""
    ignored = docstrings(node)
    calls = {c.func.attr if isinstance(c.func, ast.Attribute) else getattr(c.func, "id", "") for c in ast.walk(node) if isinstance(c, ast.Call)}
    # An archive written out member by member (a whole module is looked at call by call below).
    if hasattr(node, "lineno") and "ZipFile" in calls and calls & {"extract", "copyfileobj", "write_bytes"}:
        return node.lineno
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            name = child.func.attr if isinstance(child.func, ast.Attribute) else child.func.id if isinstance(child.func, ast.Name) else ""
            if name in INSTALL_CALLS:
                return child.lineno
            if any(isinstance(a, (ast.Name, ast.Attribute)) and getattr(a, "attr", getattr(a, "id", "")) in INSTALL_CALLS for a in child.args):
                return child.lineno
        if isinstance(child, ast.Constant) and isinstance(child.value, str) and id(child) not in ignored and INSTALL_SHELL.search(child.value):
            return child.lineno
    return None


def own_files(files: dict[str, str], own_repo: bool) -> list[str] | None:
    index = functions(files)
    roots = [(name, path, node) for name, places in index.items() for path, node in places if SURE_NAME.search(name) or (own_repo and LIKELY_NAME.search(name))]
    for name, path, node in sorted(roots, key=lambda r: (not SURE_NAME.search(r[0]), r[1].count("/"), r[1], r[2].lineno)):
        queue, seen, modules = [(path, node, [name])], {(path, node.lineno)}, set()
        while queue:
            where, function, chain = queue.pop(0)
            modules.add(where)
            line = installs(function)
            if line and any(PLUGIN_DIR.search(files[m]) for m in modules):
                return [quote(path, files[path], node.lineno), f"calls: {' -> '.join(chain)}", quote(where, files[where], line)]
            if len(chain) > DEPTH:
                continue
            for called in sorted(referenced(function)):
                for next_path, next_node in index.get(called, []):
                    # A common name (run, install) means the one in this module, or the only one there is.
                    if next_path != where and len(index[called]) > 1 and not imports(files[where], next_path):
                        continue
                    if (next_path, next_node.lineno) not in seen:
                        seen.add((next_path, next_node.lineno))
                        queue.append((next_path, next_node, chain + [called]))
    # A module named as the plugin's updater that unpacks files, and is imported by the plugin's code.
    for path in sorted(files, key=lambda p: (p.count("/"), p)):
        if not (SELF_MODULE.search(path) or (own_repo and PLAIN_MODULE.search(path))) or not PLUGIN_DIR.search(files[path]):
            continue
        if not any(other != path and other.endswith(".py") and imports(files[other], path) for other in files):
            continue
        try:
            line = installs(ast.parse(files[path]))
        except (SyntaxError, ValueError, RecursionError):
            continue
        if line:
            return [quote(path, files[path], 1), "calls: the plugin's updater module", quote(path, files[path], line)]
    return None


def detect(repo: str, files: dict[str, str]) -> dict | None:
    code = {path: text for path, text in files.items() if (path.endswith((".py", ".sh")) or JS.search(path)) and not SKIP_PATH.search(path)}
    releases = first_match(code, RELEASES)
    if not releases:
        return None
    # Does the code name its own repository (outside package metadata)?
    own_repo = any(repo.casefold() in text.casefold() for text in code.values())
    found = own_files(code, own_repo)
    if found:
        return {"method": "own", "evidence": [releases, *found]}
    # Through Decky Loader: one file of the interface both calls its installer and names a self-update.
    script = {path: text for path, text in code.items() if JS.search(path)}
    handed = first_match(script, DECKY_INSTALL)
    if handed:
        named = first_match(script, re.compile(rf"(?i)\b\w*(?:{SURE})\w*" + (r"|\b(?:install|apply|perform)_?(?:latest_?)?update\w*" if own_repo else "")))
        if not named and own_repo:
            # The interface file that calls Decky's installer is the plugin's updater by its name.
            for path, text in sorted(script.items()):
                if DECKY_INSTALL.search(text) and re.search(r"(?i)(^|/)update\w*\.(tsx?|jsx?)$", path):
                    named, handed = quote(path, text, 1), first_match({path: text}, DECKY_INSTALL)
                    break
        if named:
            return {"method": "decky", "evidence": [releases, named, handed]}
    return None
