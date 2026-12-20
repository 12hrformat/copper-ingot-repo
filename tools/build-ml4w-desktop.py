#!/usr/bin/env python3
"""Build the ML4W desktop payloads from the pinned inputs in ml4w-desktop-inputs.json."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args):
    subprocess.run(args, check=True)


def field(path, name):
    return subprocess.check_output(["dpkg-deb", "-f", str(path), name], text=True).strip()


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    if src.is_symlink():
        dst.symlink_to(os.readlink(src))
    else:
        shutil.copy2(src, dst)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True,
                        help="Directory containing debs/, walker, elephant/ and licenses/")
    parser.add_argument("--sysroot", type=Path, required=True,
                        help="Copper Noble build root supplying the base GSettings schemas")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("ml4w-desktop-inputs.json").read_text())
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("--output must be empty")
    debs = {}
    for path in (args.inputs / "debs").glob("*.deb"):
        name = field(path, "Package")
        if name in debs:
            parser.error(f"duplicate input package {name}")
        debs[name] = path
    for item in manifest["debs"]:
        path = debs.get(item["name"])
        if not path or field(path, "Version") != item["version"] or digest(path) != item["sha256"]:
            parser.error(f"missing or mismatched deb {item['name']} {item['version']}")
    for name, sha in manifest["upstream"].items():
        if digest(args.inputs / name) != sha:
            parser.error(f"mismatched upstream file {name}")

    results = []
    with tempfile.TemporaryDirectory(prefix="copper-ml4w-") as tmp:
        stage = Path(tmp)
        runtime, extra = stage / "runtime", stage / "extra"
        runtime.mkdir()
        extra.mkdir()

        def payload(name, root, version, depends):
            filename = f"{name}-{version.replace(':', '_')}.tar.gz"
            dest = args.output / filename
            run("tar", "--hard-dereference", "-czf", str(dest), "-C", str(root), "usr")
            results.append(dict(name=name, version=version, file=filename,
                                size=dest.stat().st_size, sha256=digest(dest), depends=depends))

        apps = {"foot", "gnome-calculator", "gnome-text-editor", "nautilus",
                "blueman", "bluez", "evolution"}
        for item in manifest["debs"]:
            name, group = item["name"], item["group"]
            root = stage / name
            root.mkdir()
            run("dpkg-deb", "-x", str(debs[name]), str(root))
            if group == "standalone":
                deps = ["ml4w-desktop-runtime"]
                payload(name, root, item["version"], deps)
                continue
            if name in apps:
                wrapped = ([name] if name in {"gnome-calculator", "gnome-text-editor", "nautilus", "evolution"}
                           else ["blueman-manager", "blueman-applet"] if name == "blueman" else [])
                for command in wrapped:
                    exe = root / "usr/bin" / command
                    real = root / "usr/libexec/copper-ml4w" / command
                    real.parent.mkdir(parents=True, exist_ok=True)
                    exe.rename(real)
                    libpath = ('export LD_LIBRARY_PATH="/usr/lib/evolution${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"\n'
                               if name == "evolution" else "")
                    exe.write_text("#!/bin/sh\n"
                                   "export GSETTINGS_SCHEMA_DIR=${GSETTINGS_SCHEMA_DIR:-/usr/share/copper/ml4w-schemas}\n"
                                   + libpath + f'exec /usr/libexec/copper-ml4w/{command} "$@"\n')
                    exe.chmod(0o755)
                deps = ["ml4w-desktop-runtime"]
                if name in {"blueman", "bluez", "evolution"}:
                    deps.append("ml4w-extra-runtime")
                if name == "blueman":
                    deps.append("bluez")
                payload(name, root, item["version"], deps)
                continue
            for src in (root / "usr").rglob("*"):
                if src.is_dir() and not src.is_symlink():
                    continue
                rel = src.relative_to(root)
                s = rel.as_posix()
                if s == "usr/lib/evolution/modules/module-rss.so":
                    continue
                keep = (s.startswith(("usr/lib/x86_64-linux-gnu/", "usr/libexec/", "usr/share/", "usr/bin/tracker"))
                        or s in {"usr/bin/qalc", "usr/bin/fdfind", "usr/lib/cargo/bin/fd"})
                if group == "extra":
                    keep = keep or s.startswith(("usr/lib/python3/", "usr/lib/evolution/",
                                                 "usr/lib/bluez/", "usr/bin/evolution"))
                if keep:
                    copy(src, (extra if group == "extra" else runtime) / rel)

        fd = runtime / "usr/bin/fd"
        fd.parent.mkdir(parents=True, exist_ok=True)
        fd.symlink_to("fdfind")
        schemas = stage / "schemas"
        schemas.mkdir()
        dirs = [args.sysroot / "usr/share/glib-2.0/schemas",
                runtime / "usr/share/glib-2.0/schemas", extra / "usr/share/glib-2.0/schemas"]
        dirs += [stage / n / "usr/share/glib-2.0/schemas" for n in sorted(apps)]
        for directory in dirs:
            if directory.exists():
                for src in directory.iterdir():
                    if src.name.endswith((".xml", ".override")):
                        shutil.copy2(src, schemas / src.name)
        run("glib-compile-schemas", "--strict", str(schemas))
        copy(schemas / "gschemas.compiled", runtime / "usr/share/copper/ml4w-schemas/gschemas.compiled")
        payload("ml4w-desktop-runtime", runtime, "noble-1", [])
        payload("ml4w-extra-runtime", extra, "noble-1", [])

        root = stage / "elephant-package"
        copy((args.inputs / "elephant/elephant-linux-amd64").resolve(), root / "usr/bin/elephant")
        (root / "usr/bin/elephant").chmod(0o755)
        copy((args.inputs / "licenses/elephant").resolve(), root / "usr/share/doc/elephant/LICENSE")
        for plugin in ("calc", "clipboard", "desktopapplications", "files", "runner"):
            copy((args.inputs / f"elephant/{plugin}-linux-amd64.so").resolve(),
                 root / f"usr/lib/elephant/providers/{plugin}.so")
        payload("elephant", root, "2.22.1", ["ml4w-desktop-runtime"])

        root = stage / "walker-package"
        copy((args.inputs / "walker").resolve(), root / "usr/libexec/copper/walker")
        copy((args.inputs / "licenses/walker").resolve(), root / "usr/share/doc/walker/LICENSE")
        wrapper = root / "usr/bin/walker"
        wrapper.parent.mkdir(parents=True)
        wrapper.write_text("#!/bin/sh\n"
                           'if ! pgrep -u "$(id -u)" -x elephant >/dev/null 2>&1; then\n'
                           "    /usr/bin/elephant >/dev/null 2>&1 &\nfi\n"
                           'exec /usr/libexec/copper/walker "$@"\n')
        wrapper.chmod(0o755)
        payload("walker", root, "2.17.2", ["elephant", "libgtk4-layer-shell0", "ml4w-desktop-runtime"])
    (args.output / "manifest.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
