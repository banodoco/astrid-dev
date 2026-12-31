"""What a GitHub Actions workflow file says about when it runs on a pull request: its `on:` triggers and their `branches`,
`branches-ignore`, `paths` and `paths-ignore` filters, and whether a given pull request would start it.

`scripts/landing_verdict.py` uses it to decide whether a path-filtered workflow that did not run was legitimately skipped
(every changed file is outside its filter) or should have run (a changed file matches), instead of assuming absence is
fine. It reads only the small subset of YAML those filters use and raises ValueError for anything else, so the caller can
fail closed rather than guess.

Filter patterns follow GitHub's glob rules: `*` matches any run of characters except `/`, `**` matches anything including
`/` (and `**/` also matches no directory at all), `?` and `+` make the preceding character optional or repeated, `[...]`
is a character class, and a leading `!` negates (a later pattern overrides an earlier one).
"""
import re

FILTER_KEYS = ("paths", "paths-ignore", "branches", "branches-ignore")


def _strip_comment(line):
    quote = None
    for i, c in enumerate(line):
        if quote:
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
        elif c == "#" and (i == 0 or line[i - 1].isspace()):
            return line[:i].rstrip()
    return line.rstrip()


def _scalar(text):
    text = text.strip()
    if not text:
        raise ValueError("empty value")
    if text[0] in "\"'":
        if len(text) < 2 or text[-1] != text[0]:
            raise ValueError(f"unterminated quote in {text!r}")
        return text[1:-1]
    if text[0] in "&*!|>{" or "${{" in text:
        raise ValueError(f"unsupported value {text!r}")
    return text


def _flow_list(text):
    """['a', "b"] -> ['a', 'b']; commas inside quotes are kept."""
    text = text.strip()
    if not (text.startswith("[") and text.endswith("]")):
        raise ValueError(f"not a flow list: {text!r}")
    items, cur, quote = [], "", None
    for c in text[1:-1]:
        if quote:
            cur += c
            if c == quote:
                quote = None
        elif c in "\"'":
            quote = c
            cur += c
        elif c == ",":
            items.append(cur)
            cur = ""
        else:
            cur += c
    if quote:
        raise ValueError(f"unterminated quote in {text!r}")
    items.append(cur)
    return [_scalar(i) for i in items if i.strip()]


def _indent(line):
    return len(line) - len(line.lstrip(" "))


def _significant(lines):
    out = []
    for raw in lines:
        if "\t" in raw[: _indent(raw) + 1]:
            raise ValueError("tab indentation")
        line = _strip_comment(raw)
        if line.strip():
            out.append(line)
    return out


def _on_block(text):
    lines = text.splitlines()
    for i, raw in enumerate(lines):
        m = re.match(r"^(?:on|\"on\"|'on'):\s*(.*)$", _strip_comment(raw))
        if not m:
            continue
        inline = m.group(1).strip()
        if inline:
            return inline, []
        block = []
        for nxt in lines[i + 1:]:
            if nxt.strip() and not nxt.startswith((" ", "#")) and not nxt.lstrip().startswith("#"):
                break
            block.append(nxt)
        return "", _significant(block)
    raise ValueError("no top-level `on:` key")


def parse_triggers(text):
    """{event: {filter key: [patterns]}} for the workflow's `on:` triggers; an event with no filters maps to {}."""
    inline, block = _on_block(text)
    if inline:
        if inline.startswith("["):
            return {e: {} for e in _flow_list(inline)}
        return {_scalar(inline): {}}
    if not block:
        raise ValueError("empty `on:` block")
    event_indent = _indent(block[0])
    events, current = {}, None
    for line in block:
        ind = _indent(line)
        body = line.strip()
        if ind == event_indent and not body.startswith("- "):
            m = re.match(r"^([\w-]+):\s*(.*)$", body)
            if not m:
                raise ValueError(f"unreadable trigger line {body!r}")
            current = m.group(1)
            events[current] = {}
            if m.group(2).strip() and m.group(2).strip() not in ("{}", "null", "~"):
                raise ValueError(f"unsupported inline trigger {body!r}")
        elif current is None:
            raise ValueError(f"line {body!r} before any trigger")
    for event in events:
        events[event] = _filters(block, event, event_indent)
    return events


def _filters(block, event, event_indent):
    inside, sub = False, []
    for line in block:
        ind, body = _indent(line), line.strip()
        if ind == event_indent and not body.startswith("- "):
            inside = body.startswith(f"{event}:")
            continue
        if inside:
            sub.append((ind, body))
    out, key = {}, None
    key_col = min((i for i, b in sub if not b.startswith("- ")), default=None)
    for ind, body in sub:
        if ind == key_col and not body.startswith("- "):
            m = re.match(r"^([\w-]+):\s*(.*)$", body)
            if not m:
                raise ValueError(f"unreadable filter line {body!r}")
            key, rest = m.group(1), m.group(2).strip()
            if key in FILTER_KEYS:
                if rest and not rest.startswith("["):
                    raise ValueError(f"unsupported {key} value {rest!r}")
                out[key] = _flow_list(rest) if rest else []
        elif body.startswith("- ") and ind >= (key_col or 0):
            if key in FILTER_KEYS:
                out[key].append(_scalar(body[2:]))
        elif key in FILTER_KEYS:
            raise ValueError(f"unexpected nesting under {key}: {body!r}")
    for k, v in out.items():
        if not v:
            raise ValueError(f"{k} is empty")
    return out


def _glob(pattern):
    out, i = [], 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
            continue
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        if c == "*":
            out.append("[^/]*")
        elif c in "?+":
            out.append(c)
        elif c == "[":
            j = pattern.find("]", i + 1)
            if j < 0:
                raise ValueError(f"unterminated [ in {pattern!r}")
            out.append(pattern[i:j + 1])
            i = j + 1
            continue
        else:
            out.append(re.escape(c))
        i += 1
    try:
        return re.compile("".join(out))
    except re.error as e:
        raise ValueError(f"bad pattern {pattern!r}: {e}")


def selects(patterns, name):
    """True when `name` is selected by the ordered pattern list: the last pattern that matches decides, `!` removes."""
    chosen = False
    for p in patterns:
        negate = p.startswith("!")
        if _glob(p[1:] if negate else p).fullmatch(name):
            chosen = not negate
    return chosen


def would_run(filters, changed, base_ref=None):
    """Whether a pull request into `base_ref` that changes `changed` starts a workflow with these trigger filters.

    `base_ref=None` skips the branch filter (a push trigger filters on the pushed branch, which is not known here), which
    can only make the answer `True`, never hide a workflow that should have run."""
    if base_ref is not None:
        if "branches" in filters and not selects(filters["branches"], base_ref):
            return False
        if "branches-ignore" in filters and selects(filters["branches-ignore"], base_ref):
            return False
    if "paths" in filters:
        return any(selects(filters["paths"], f) for f in changed)
    if "paths-ignore" in filters:
        return any(not selects(filters["paths-ignore"], f) for f in changed)
    return True


def matching_files(filters, changed):
    """The changed files that make a `paths` / `paths-ignore` filter start the workflow (for the message)."""
    if "paths" in filters:
        return [f for f in changed if selects(filters["paths"], f)]
    if "paths-ignore" in filters:
        return [f for f in changed if not selects(filters["paths-ignore"], f)]
    return list(changed)
