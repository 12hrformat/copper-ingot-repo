# ML4W desktop payloads

The `hyprland` package depends on the applications used by Copper's
shipped ML4W configuration. Copper retains the ML4W keybindings and
themes, with its documented personalization defaults.
Walker starts Elephant in the current user's session and uses the
system-wide providers under `/usr/lib/elephant/providers`.

The packages target Copper's Ubuntu 24.04 amd64 base. The two runtime
bundles contain additional Noble libraries and data for these
applications. GNOME application wrappers use a private compiled
GSettings schema cache. Evolution's optional RSS module is omitted
because its required library is absent from the Noble packages.

Quickshell and Pinta are not included. The available Quickshell build
requires a newer glibc through Qt Quick, and Noble has no Pinta
candidate. The shipped configuration still contains settings for them.

## Rebuilding

`ml4w-desktop-inputs.json` records the exact Debian package versions
and hashes and the hashes of the upstream binaries. Obtain the listed
Ubuntu Noble amd64 or architecture-independent packages using
`apt-get download NAME=VERSION` on a Noble system. The
`libgtk4-layer-shell0` input is from Kali. Keep the distribution
copyright files in the resulting payloads.

Prepare an input directory with this structure.

```text
debs/                 downloaded .deb files
walker                executable from Walker v2.17.2's Linux amd64 release
elephant/             extracted Elephant v2.22.1 Linux amd64 release assets
licenses/walker       Walker's LICENSE
licenses/elephant     Elephant's LICENSE
```

Run on Linux with Python 3, dpkg-deb, GNU tar and glib-compile-schemas.

```sh
python3 tools/build-ml4w-desktop.py --inputs INPUTS \
  --sysroot COPPER_NOBLE_ROOT --output EMPTY_OUTPUT_DIRECTORY
```

The sysroot provides the base GSettings XML files. The script emits
payload tarballs and a manifest with their actual sizes and hashes.
Archive timestamps can differ between builds. Update the package
pages and ISO lock with the hashes of the payloads being published.

Upstream releases are [Walker](https://github.com/abenz1267/walker/releases/tag/v2.17.2)
and [Elephant](https://github.com/abenz1267/elephant/releases/tag/v2.22.1).
