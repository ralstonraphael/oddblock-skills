"""Build a self-contained local Home preview. Python 3.9+, standard library."""
import argparse
import base64
import json
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse, urlencode

MAX_BYTES = 12 * 1024 * 1024
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "home.html"


def image(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Use a smaller image (12 MiB preview limit).")
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        kind = "png"
    elif raw.startswith(b"\xff\xd8\xff"):
        kind = "jpeg"
    else:
        raise ValueError("Expected a PNG or JPEG image.")
    return "data:image/" + kind + ";base64," + base64.b64encode(raw).decode("ascii")


def download(url):
    part = urlparse(url)
    if part.scheme != "https" or not (part.hostname == "thumbnails.roblox.com" or
                                      (part.hostname or "").endswith(".rbxcdn.com")):
        raise ValueError("Unexpected Roblox image host")
    with urllib.request.urlopen(url, timeout=15) as result:
        return result.read(MAX_BYTES + 1)


def public_media(uid, size):
    if not str(uid).isdecimal():
        raise ValueError("Use a numeric universe ID")
    square = size == "150x150"
    params = dict(universeIds=uid, size=size, format="Jpeg", isCircular="false")
    if not square:
        params.update(countPerUniverse=4, defaults="false")
    path = "icons" if square else "multiget/thumbnails"
    url = "https://thumbnails.roblox.com/v1/games/" + path + "?" + urlencode(params)
    rows = json.loads(download(url))["data"]
    if not square:
        rows = [item for row in rows for item in (row.get("thumbnails") or [])]
    return [image(download(row["imageUrl"])) for row in rows
            if row.get("state") == "Completed" and row.get("imageUrl")]


def build(manifest, fetch, alias=None):
    root = manifest.resolve().parent
    spec = json.loads(manifest.read_text(encoding="utf-8"))

    def load(path):
        file = (root / path).resolve()
        if not file.is_relative_to(root) or file.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            raise ValueError(f"Use a PNG or JPEG below the manifest directory: {path}")
        with file.open("rb") as stream:
            return image(stream.read(MAX_BYTES + 1))

    def pair(obj):
        return [load(obj["file"]), load(obj["control"]) if obj.get("control") else None]

    covers = spec["covers"]
    names = [c["name"] for c in covers]
    if not names or not all(isinstance(n, str) and n.strip() for n in names + [spec["game"]]):
        raise ValueError("Give the game and each cover a name. Include at least one cover.")
    if alias is not None:
        if not alias.strip():
            raise ValueError("Choose a nonempty review alias.")
        names = [f"Design {i+1}" for i in range(len(covers))]
    icons = pair(spec["icon"]) if spec.get("icon") else None
    peers = []
    for item in spec.get("peers", []):
        name = item["name"]
        wides = [load(p) for p in item.get("covers", [])]
        icon = load(item["icon"]) if item.get("icon") else None
        if fetch and item.get("universe"):
            for size in (["384x216"] if not wides else []) + (["150x150"] if icons and not icon else []):
                try:
                    results = public_media(item["universe"], size)
                    if size == "384x216":
                        wides = results
                    elif results:
                        icon = results[0]
                except (ValueError, OSError, KeyError) as error:
                    print(f"Skipped {size} for {name} ({error})", file=sys.stderr)
        place = str(item.get("place", ""))
        if not wides and not icon:
            print(f"No local images for {name}. Supply files or use --fetch with universe IDs.", file=sys.stderr)
            continue
        peers.append(dict(n=name, id=place if place.isdecimal() else "", images=wides,
                          icon=icon, group=item.get("group", "Reference games")))
    if alias:
        groups = {}
        for peer in peers:
            peer["id"] = ""
            peer["group"] = groups.setdefault(peer["group"], f"Group {len(groups)+1}")
        if any(spec["game"].casefold() in peer["n"].casefold() for peer in peers):
            raise ValueError("Remove the project title from the list of comparison games.")
    art = dict(title=alias or spec["game"], names=names, mine=[pair(c) for c in covers], ownIcons=icons, peers=peers)
    payload = json.dumps(art, separators=(",", ":")).replace("<", "\\u003c")
    print(f"{len(names)} designs, {len(peers)} peers, {sum(len(p['images']) for p in peers)} peer covers")
    return TEMPLATE.read_text(encoding="utf-8").replace("__ART__", payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Get missing public references by Roblox universe ID")
    parser.add_argument("--alias", help="Use a prelaunch display name and neutral design labels. Images remain embedded.")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".html":
            parser.error("Output needs an .html extension")
        result = build(args.manifest, args.fetch, args.alias)
        with args.output.open("x", encoding="utf-8") as file:
            file.write(result)
    except (KeyError, ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
