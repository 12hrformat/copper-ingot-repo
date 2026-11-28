# copper-ingot-repo

the package repos

Default repo URL (used by ingot unless `INGOT_REPO` or `/etc/ingot.conf`
overrides it):

    https://12hrformat.github.io/copper-ingot-repo

## Layout

    iso/copper/pkg/index.json              name -> category, one entry per line
    iso/copper/pkg/<category>/<name>       one JSON page per package (no extension)

`index.json` is **generated from the pages**, never hand-edited — see
"Regenerating and checking the index" below.

What ingot fetches, exactly:

1. `<repo-url>/iso/copper/pkg/index.json`
   — maps a package name to its category
2. `<repo-url>/iso/copper/pkg/<category>/<name>`
   — the package's JSON page

`.nojekyll` sits at the repo root so Pages serves every file verbatim,
including the extensionless package pages.

## index.json format

One `name -> category` entry per line. ingot finds an entry with a sed line
matcher, so each entry must **start the line** (after optional whitespace) and
its `: "value"` must be on the **same line**:

```json
{
  "libpcap": "libs",
  "nmap": "hacking",
  "tcpdump": "network",
  "tree": "tools"
}
```

The category is also the directory the page lives in: `"tcpdump": "network"`
means the page is at `iso/copper/pkg/network/tcpdump`.

## Package page format

One key per line, values on the same line as the key. Strings are
double-quoted; `size` is the one unquoted integer (`"size": 533377`).
`depends` is the ONLY array and must be on a single line. Pretty-print — a
minified one-line file will break ingot, whose parser is a sed line-matcher,
not a JSON parser.

```json
{
  "name": "tcpdump",
  "version": "4.99.7-1",
  "category": "network",
  "url": "https://github.com/12hrformat/copper-ingot-repo/releases/download/payloads-v1/tcpdump-4.99.7-1.tar.gz",
  "size": 533377,
  "sha256": "6ae1d621c17e1931747ad6fdb31e67e8f7299437b589ed66ec580cc2d2b0e8a2",
  "depends": ["libpcap"]
}
```

Field rules:

| field | required | shape |
| --- | --- | --- |
| `name` | yes | string, same line as the key |
| `version` | yes | string |
| `category` | yes | string, must match `index.json` and the directory |
| `url` | yes | string — the REAL payload tarball (a Release asset) |
| `sha256` | yes | string — 64-char hex of that exact tarball |
| `size` | no | unquoted integer, the payload's byte count — ingot draws a live download bar only when this is present |
| `depends` | no | single-line array `["a","b"]`, empty `[]`, or omit the line |

If `url` or `sha256` is missing, ingot refuses to install — by design. Key
order does not matter; field **names** must match exactly.

## The payload (`url` + `sha256`)

- `url` points at a `.tar.gz` attached to a **GitHub Release** of this repo
  (Pages never holds binaries) and must be reachable with no auth:
  `https://github.com/12hrformat/copper-ingot-repo/releases/download/<tag>/<asset>`
- `sha256` is the SHA-256 of that exact tarball's bytes:

      sha256sum <file> | awk '{print $1}'

  If you replace the asset, the bytes (and the hash) change — recompute it.

- The tarball's contents are extracted **relative to `/`** on the target
  system, so it must contain real filesystem paths only:

      usr/bin/tcpdump
      usr/lib/libpcap.so.1
      usr/share/man/man1/tcpdump.1

- It MUST NOT contain absolute paths (leading `/`) or any `..` path segment;
  ingot scans `tar -tzf` output and refuses the payload outright if it does.
  Build it that way from the start:

      tar -czf hello-1.0-1.tar.gz -C staging usr

## Packages

| package | category | version | depends |
| --- | --- | --- | --- |
| niri-configs | desktop | fdab48c | — |
| fonts-noto-extra | fonts | 20201225-2 | — |
| nerd-fonts-symbols | fonts | 3.5.1 | — |
| john | hacking | 1.9.0-2build1 | — |
| nmap | hacking | 7.95-1 | libpcap |
| libfuse2t64 | libs | 2.9.9-8.1build1 | — |
| liblzma5 | libs | 5.6.1+really5.4.5-1ubuntu0.3 | — |
| libncurses6 | libs | 6.4+20240113-1ubuntu2.2 | — |
| libpcap | libs | 1.11.0-1 | — |
| libpcre2-8-0 | libs | 10.42-4ubuntu2.1 | — |
| libpng16-16t64 | libs | 1.6.43-5ubuntu0.7 | — |
| libreadline8t64 | libs | 8.2-4build1 | ncurses-base |
| libsqlite3-0 | libs | 3.45.1-1ubuntu2.8 | — |
| libssl3t64 | libs | 3.0.13-0ubuntu3.16 | — |
| libxml2 | libs | 2.9.14+dfsg-1.3ubuntu3.10 | — |
| libzstd1 | libs | 1.5.5+dfsg2-2build1.1 | — |
| ncurses-base | libs | 6.4+20240113-1ubuntu2.2 | — |
| zlib1g | libs | 1:1.3.dfsg-3.1ubuntu2.2 | — |
| bind9-dnsutils | network | 1:9.18.39-0ubuntu0.24.04.8 | — |
| discord | network | 1.0.161-copper3 | — |
| iperf3 | network | 3.16-1build2 | — |
| iproute2 | network | 6.1.0-1ubuntu6.4 | — |
| mtr-tiny | network | 0.95-1.1ubuntu0.1 | — |
| netcat-openbsd | network | 1.226-1ubuntu2 | — |
| nftables | network | 1.0.9-1ubuntu0.1 | — |
| openssh-client | network | 1:9.6p1-3ubuntu13.20 | — |
| socat | network | 1.8.0.0-4ubuntu0.1 | — |
| sshpass | network | 1.09-1 | — |
| tcpdump | network | 4.99.7-1 | libpcap |
| traceroute | network | 1:2.1.5-1 | — |
| whois | network | 5.5.22 | — |
| wireguard-tools | network | 1.0.20210914-1ubuntu4 | bash, iproute2, procps |
| 7zip | tools | 23.01+dfsg-11 | — |
| atril | tools | 1.26.2-3build2 | — |
| bash | tools | 5.2.21-2ubuntu4 | ncurses-base |
| bat | tools | 0.24.0-1build1 | — |
| cava | tools | 0.7.4-1build2 | — |
| bc | tools | 1.07.1-3ubuntu4 | — |
| binutils | tools | 2.42-4ubuntu2.10 | — |
| btop | tools | 1.3.0-1 | — |
| cmatrix | tools | 2.0-6 | — |
| code | tools | 1.145.2-1793945276 | — |
| cowsay | tools | 3.03+dfsg2-8 | — |
| curl | tools | 8.5.0-2ubuntu10.15 | — |
| dos2unix | tools | 7.5.1-1 | — |
| duf | tools | 0.8.1-1ubuntu0.24.04.3 | — |
| eza | tools | 0.18.2-1 | — |
| fastfetch | tools | 2.69.0 | — |
| fd-find | tools | 9.0.0-1 | — |
| feh | tools | 3.10.1-1ubuntu0.1 | — |
| figlet | tools | 2.2.5-3 | — |
| file | tools | 1:5.45-3build1 | — |
| firefox | tools | 157.0.1-1 | — |
| fortune-mod | tools | 1:1.99.1-7.3build1 | — |
| fzf | tools | 0.44.1-1ubuntu0.3 | — |
| galculator | tools | 2.1.4-1.2build2 | — |
| gddrescue | tools | 1.27-1 | — |
| gh | tools | 2.45.0-1ubuntu0.3 | — |
| git | tools | 1:2.43.0-1ubuntu7.3 | — |
| git-delta | tools | 0.16.5-5 | — |
| glib-compile-schemas | tools | 2.90.0-1 | — |
| gsettings | tools | 2.90.0-2 | — |
| grub | tools | 2.12-1ubuntu7-copper1 | — |
| htop | tools | 3.3.0-4build1 | ncurses-base |
| hyperfine | tools | 1.18.0-2build1 | — |
| jq | tools | 1.7.1-3ubuntu0.24.04.2 | — |
| less | tools | 590-2ubuntu2.1 | ncurses-base |
| lm-sensors | tools | 1:3.6.0-9build1 | — |
| lolcat | tools | 100.0.1-3 | — |
| lsof | tools | 4.95.0-1build3 | — |
| make | tools | 4.3-4.1build2 | — |
| mawk | tools | 1.3.4.20240123-1build1 | — |
| mc | tools | 3:4.8.30-1ubuntu0.1 | — |
| meson | tools | 1.3.2-1ubuntu1 | python3 |
| micro | tools | 2.0.13-1 | — |
| mousepad | tools | 0.6.1-1build2 | — |
| mpv | tools | 0.37.0-1ubuntu4 | — |
| nano | tools | 7.2-2ubuntu0.2 | ncurses-base |
| ncdu | tools | 1.19-0.1 | ncurses-base |
| neovim | tools | 0.9.5-6ubuntu2 | ncurses-base |
| nodejs | tools | 20.19.5 | — |
| parted | tools | 3.6-4build1 | ncurses-base |
| pciutils | tools | 1:3.10.0-2build1 | — |
| pkg-config | tools | 1.8.1-2build1 | — |
| procps | tools | 2:4.0.4-4ubuntu3.3 | ncurses-base |
| psmisc | tools | 23.7-1build1 | — |
| pv | tools | 1.8.5-2build1 | — |
| python3 | tools | 3.12.3-0ubuntu2.1 | ncurses-base |
| ripgrep | tools | 14.1.0-1 | — |
| ristretto | tools | 0.13.1-1build2 | — |
| rsync | tools | 3.2.7-1ubuntu1.5 | — |
| screen | tools | 4.9.1-1ubuntu1 | — |
| shellcheck | tools | 0.9.0-1 | — |
| sl | tools | 5.02-1 | — |
| smartmontools | tools | 7.4-2build1 | — |
| sqlite3 | tools | 3.45.1-1ubuntu2.8 | — |
| strace | tools | 6.8-0ubuntu2 | — |
| sysstat | tools | 12.6.1-2 | — |
| thunar-archive-plugin | tools | 0.5.2-1build2 | xarchiver |
| tmux | tools | 3.4-1ubuntu0.1 | ncurses-base |
| toilet | tools | 0.3-1.4build1 | — |
| tree | tools | 2.3.2-1 | — |
| tumbler | tools | 4.18.1-1.1build4 | — |
| unzip | tools | 6.0-28ubuntu4.1 | — |
| usbutils | tools | 1:017-3build1 | — |
| vim | tools | 2:9.1.0016-1ubuntu7.20 | ncurses-base |
| vim-tiny | tools | 2:9.1.0016-1ubuntu7.20 | ncurses-base |
| wget | tools | 1.21.4-1ubuntu4.5 | — |
| wine | tools | 9.0~repack-4build3-copper1 | — |
| xarchiver | tools | 1:0.5.4.22-1build2 | — |
| xfce4-notifyd | tools | 0.9.4-1 | — |
| xfce4-screenshooter | tools | 1.10.5-1build1 | — |
| xfce4-taskmanager | tools | 1.5.7-1build1 | — |
| zip | tools | 3.0-13ubuntu0.2 | — |
| zoxide | tools | 0.9.3-1 | — |
| zsh | tools | 5.9-6ubuntu2 | ncurses-base |

`meson` is the noble 1.3.2 deb bundled with `ninja-build` and
`libstdc++6`, because meson's default backend is ninja and ninja links
libstdc++ at runtime. Its page depends on `python3` rather than duplicating
the interpreter and stdlib that are already packaged here.

All payloads are x86_64 Linux (glibc). They come from two build styles:

- **Upstream source** (the original set): `libpcap`/`tcpdump` from tcpdump.org
  releases, `nmap` from nmap.org 7.95, `tree` from
  [Old-Man-Programmer/tree](https://github.com/Old-Man-Programmer/tree),
  stripped, and staged with `tar -czf out.tar.gz -C <staging> usr`.
- **Ubuntu 24.04 (noble) debs** (the larger set added later — `firefox`,
  the desktop apps, the CLI tools and the `libs/*` packages): unpacked from
  noble `.deb`s and bundled with each package's **full dependency closure**, so
  a single payload already carries everything it needs. `fastfetch` is packaged
  from the vendor `.deb`, since it is in no apt repo.
- **Discord** is the exception. Its vendor launcher gets `--no-sandbox` on its
  two `exec` lines, because the Chromium sandbox helper it insists on is
  unpacked into the user's own `$XDG_CONFIG_HOME` and can never be root-owned
  and setuid. It no longer hardcodes an ozone backend: a Wayland session gets
  `--ozone-platform=wayland` with GPU acceleration left alone, while XFCE keeps
  `--ozone-platform=x11 --disable-gpu` for the old Xwayland crash. The payload
  carries only that launcher, the updater bootstrapper and the desktop files:
  the real app downloads itself on first run, and the bootstrapper's few library
  needs are already in the base image. The old full closure overwrote
  `/etc/fonts` and `/etc/gtk-3.0` on install, so it is gone. The asset is
  `discord-1.0.161-copper4.tar.gz`; the reasoning is bug 43 in the copperlinux
  repository's `BUGS.md`.

Because the deb-based payloads bundle their closure, `depends` is mostly empty
for them — the libraries are already inside the tarball. There are three
exceptions:

- `tcpdump` and `nmap` keep the older split style: both binaries have
  `libpcap.so.1` as a dynamic `NEEDED` entry, and their pages carry
  `"depends": ["libpcap"]`, so `ingot install tcpdump` (or `nmap`) installs
  `libpcap` first.
- The ncurses programs (`nano`, `less`, `vim-tiny`, `htop`, `ncdu`, `tmux`,
  `zsh`) and the `libreadline8t64` library depend on `ncurses-base`. ncurses
  reads the terminfo database at runtime, and terminfo ships in `ncurses-base` —
  an `Essential: yes` package that a closure walk against an empty dpkg status
  never pulls in. Without it any full-screen program dies with
  `Error opening terminal: linux.` on the VGA console.
- `thunar-archive-plugin` keeps the split on purpose even though its payload has
  the closure: the plugin is only the menu entries. It runs whatever archive
  manager it finds, and `xarchiver` was already packaged here, so its page
  carries `"depends": ["xarchiver"]` and `ingot install thunar-archive-plugin`
  brings the manager that does the work.

`niri-configs` is the one **non-deb, non-binary** payload: it is Copper's own
niri session configuration tree (the dotfiles from
`12hrformat/copper-niriconfig`), staged at `usr/share/copper/niri-skel/`. It
ships no ELF, so it has no dependency closure and declares none. It exists so a
niri login can refresh the config the ISO baked in: `startniri` seeds that tree
into the user's home and repairs a partial one, and `ingot install niri-configs`
puts the same reviewed tree back at `usr/share/copper/niri-skel/`. It is data
for the session, not the compositor — see "Deliberately not packaged" for why
the compositor itself is not a package.

`neofetch` was dropped in favour of `fastfetch`: it is a bash script and the
image has no `bash`, so it installed but could not run at all. `fastfetch` is a
compiled binary and runs as-is.

The second deb batch adds fifteen more packages: `bc`, `dos2unix`, `figlet`,
`hyperfine`, `mawk`, `pv`, `shellcheck`, `sl` and `zoxide` under `tools`;
`mtr-tiny`, `netcat-openbsd`, `socat`, `traceroute` and `whois` under
`network`; and `john` under `hacking`. Building them surfaced a defect that
every deb-based payload can hit:

**A payload must carry the command name, not just the binary.** `dpkg-deb -x`
unpacks a `.deb` but never runs its `postinst`, and several packages create
their command name in exactly that script with `update-alternatives`:

| package | the deb ships | the user types | so the payload adds |
| --- | --- | --- | --- |
| netcat-openbsd | `bin/nc.openbsd` | `nc` | `bin/nc`, `bin/netcat` |
| figlet | `usr/bin/figlet-figlet` | `figlet` | `usr/bin/figlet` |
| traceroute | `usr/bin/traceroute.db` | `traceroute` | `usr/bin/traceroute`, `usr/bin/traceroute6` |
| vim | `usr/bin/vim.basic` | `vi`, `vim`, `view`, `rvim`, `rview`, `ex`, `editor`, `vimdiff` | the eight matching `usr/bin` links |
| vim-tiny | `usr/bin/vim.tiny` | `vi`, `vim` | `usr/bin/vi`, `usr/bin/vim` |

`sl` (`usr/games/sl`) and `john` (`usr/sbin/john`) also gain a `usr/bin`
symlink so they land on the default `PATH`. Debian's deliberate renames get an
alias too, because the package is named after the tool the user types:
`usr/bin/bat` → `batcat` and `usr/bin/fd` → `fdfind`.

That last defect had already shipped here: `bat`, `fd-find` and `vim-tiny`
installed a binary that none of the names in the table above could invoke. All
three were relinked and re-uploaded, so their `sha256` values changed —
`ingot update` picks the new bytes up on its own, because `update` compares the
page's `sha256` against the installed manifest.

These payloads are verified locally (sha256 matches the page, tar has no
absolute or `..` paths, and the command in the table starts from the extracted
tree using the payload's own loader) but have **not** been boot-tested on a
running Copper image. `niri-configs` is verified the same way: the published
`fdab48c` asset hashes to the `sha256` in its page, the tar carries only
`usr/...` paths, and its scripts keep their `+x` bit.

### The third batch: the tools a desktop is expected to have

Four packages, `make`, `xfce4-screenshooter`, `xfce4-notifyd` and `tumbler`,
all under `tools`. Three of them exist because of one decision in the `gui`
stage: it installs the bare `xfce4` metapackage with `--no-install-recommends`,
and on noble that meta has no `Recommends` at all — the goodies the Xubuntu
desktop pulls in live in `xubuntu-desktop`, which this image deliberately does
not install. So `xfce4-notifyd` (notifications), `tumbler` (Thunar's thumbnails)
and `xfce4-screenshooter` are absent from a Copper desktop by construction, not
by accident. Each is a normal deb payload with its full closure; `tumbler` has
no `Depends` on anything outside its own closure and talks to D-Bus, which
`startxfce` already starts, so it needs nothing else to activate.

`make` is the odd one out and is not about XFCE: it is the build tool the
`installing apps` path keeps hitting. `curl` and `git` were already packaged
here, so the three together are `ingot install curl make git`.

What this batch is **not**: the niri session needs no packages for its
ecosystem. `niri`, `waybar`, `swaybg`, `sway-notification-center`, `fuzzel`,
`kitty`, `seatd` and `policykit-1-gnome` are all **baked into the ISO** by the
`niri` build stage (`12hrformat/copper`, `iso/build.sh`, `build_niri`), because
a live image with no network has to come up complete. There is nothing to add
there, and packaging the compositor's own libraries would only duplicate — at a
possibly different soname — what the image already ships.

### The fourth batch: lspci, lsusb, ip, dig and the two libraries that unblock apps

Six packages, chosen from what a person actually types when they sit down at a
Linux machine that is not theirs yet:

| package | category | what you type |
| --- | --- | --- |
| pciutils | tools | `lspci`, `setpci` |
| usbutils | tools | `lsusb`, `usb-devices`, `usbreset` |
| pkg-config | tools | `pkg-config` |
| iproute2 | network | `ip`, `ss`, `tc`, `bridge`, `devlink` |
| bind9-dnsutils | network | `dig`, `host`, `nslookup`, `nsupdate`, `delv` |
| libfuse2t64 | libs | — (no command; it is what AppImages need) |

The image's base is busybox, so `ip` and `dig` did not exist at all, and there
was no way to look at the PCI or USB bus. `pkg-config` joins `make` on the
"installing apps from source" path.

`libfuse2t64` is the quiet one and the most useful: an AppImage looks for
`libfuse.so.2` at runtime, noble shipped FUSE 3 as `libfuse3-3`, and the FUSE 2
runtime only exists under the `t64` time_t-transition name. Without it every
AppImage refuses to start with `fuse: failed to open /dev/fuse`. There is no
command to test, so its page is verified by unpacking and checking that the
ELF's `DT_NEEDED` closure is satisfied from inside the payload.

`7zip` and `btop` were also rebuilt in this pass. Their pages carry a new
`sha256` and `size` because the payload bytes changed with it; the versions are
identical. (`curl`, `make` and `git` complete the trio the third batch started.)

### The fifth batch: the desktop apps, a terminal stack, and the toys

Sixteen packages, from two directions. The first is the gap between "the desktop
starts" and "the desktop is finished": it had a file manager but no archive
manager, no calculator, no PDF viewer and no video player, and a person who
types `ssh` is not doing anything exotic.

| package | category | what you type |
| --- | --- | --- |
| thunar-archive-plugin | tools | — (Thunar's *Extract here* / *Create archive*) |
| galculator | tools | `galculator` |
| atril | tools | `atril` — PDF and PostScript |
| mpv | tools | `mpv` |
| feh | tools | `feh` — images, and `feh --bg-scale` for a wallpaper |
| mc | tools | `mc`, `mcedit` |
| screen | tools | `screen` |
| sqlite3 | tools | `sqlite3` |
| openssh-client | network | `ssh`, `scp`, `sftp`, `ssh-keygen`, `ssh-agent` |
| sshpass | network | `sshpass` |
| iperf3 | network | `iperf3` |

The other five are toys, and they are here because they are the packages people
install *on purpose* — a machine that cannot answer `fortune | cowsay | lolcat`
is complete and also less fun:

| package | category | what you type |
| --- | --- | --- |
| cowsay | tools | `cowsay`, `cowthink` |
| lolcat | tools | `lolcat` |
| fortune-mod | tools | `fortune` |
| cmatrix | tools | `cmatrix` |
| toilet | tools | `toilet` |

`atril` (243 MB) and `mpv` (183 MB) are by far the largest payloads in the repo,
and that is the closure rule working rather than a mistake: atril drags in the
GTK document and printing stack, mpv its codecs and fontconfig, and both arrive
able to run with nothing else installed. `feh` is the same story at 79 MB, and
is the reason a bare image can set a wallpaper.

Two of these have a history here rather than a wish list behind them:

- `openssh-client` closes a hole that mattered: a Copper machine had no `ssh` at
  all, so the one machine whose job is to be reached over a network could not be
  reached with it, and neither could a file be `scp`-ed off it. `sshpass` and
  `iperf3` come with it as the two things that turn a network problem from an
  argument into a measurement.
- `screen` was already on the machine as a *dependency* — `tumbler`'s and
  `xfce4-notifyd`'s closures pull it in, which is how it was noticed — but
  `ingot install screen` had nothing to install. It does now.

### The sixth batch: the fonts, which are printed rather than typed

The ISO already carries a working font stack (JetBrains Mono, Hack, Fira Code,
DejaVu, Liberation, Noto core and mono, Noto Color Emoji, Symbola, Powerline,
Font Awesome), and the VGA console has a 512-glyph PSF, so the `─` in
fastfetch's config stops printing as `?`. What that stack cannot draw is the
long tail:

| package | category | what it is | installed | payload |
| --- | --- | --- | --- | --- |
| fonts-noto-extra | fonts | 1,540 Noto face files (67 families) for the scripts the core set leaves out | 329 MB | 163 MB |
| nerd-fonts-symbols | fonts | Symbols Nerd Font and Symbols Nerd Font Mono, plus upstream's fontconfig alias | 5 MB | 3 MB |

`fonts-noto-extra` is the noble `20201225-2` deb, unpacked with `dpkg-deb -x`,
its `/usr/share/doc` kept and its `reportbug` presubj dropped: no dpkg runs on
the target, so a bug script for a package dpkg has never heard of is only
noise. It has no `Depends`, and it adds faces `fonts-noto-core` does not ship,
which is why the payload is additive rather than a replacement.

`nerd-fonts-symbols` is the SymbolsOnly zip from nerd-fonts `v3.5.1`, copied
unmodified. Symbols-only is on purpose: patching every terminal face into a
nerd build means a download per family and a font-choice decision, while one
symbols font works as a per-glyph fallback for whatever monospace face is
already selected. Its cmap carries the codepoints the icon-mode UIs ask for —
Powerline `U+E0B0`/`U+E0B2`, Devicons `U+E5FA`, Font Awesome `U+F121`, Material
`U+F0001` — and deliberately not box drawing, which stays with the text faces.
The payload also installs upstream's
`etc/fonts/conf.d/10-nerd-font-symbols.conf`, whose aliases put the symbols font
late in the fallback list for the monospace family. It does not hijack the
primary face: with it loaded, `fc-match monospace` still resolves to the normal
monospace font, and the symbols font only shows up further down
`fc-match -s monospace`.

Neither package has a command to run, so they are verified differently from the
rest: both tarballs carry only relative `usr/...`/`etc/...` paths, their
`sha256` was computed from the bytes actually uploaded, `fc-scan` reads every
face back out of the extracted tree, and a scratch-root install puts the fonts
under `<root>/usr/share/fonts/truetype/`. There is no `postinst` to refresh the
fontconfig cache, and none is needed — fontconfig re-reads a directory when its
mtime changes, so a font installed into a live system is picked up by the next
process. `fc-cache -f` is the manual version if anything looks stale.

The VGA console font is deliberately **not** a package. The kernel console draws
before `ingot` can run, so `Uni2-VGA16.psf` is baked into the ISO's rootfs
overlay and loaded by `copper-init`; a package would arrive too late for the one
place those glyphs matter most.

`fonts-noto-cjk` is not packaged yet: it is a different order of payload (CJK
faces, several hundred MB installed) and nothing in a default session asks for
it. When it is wanted, it is the same `dpkg-deb -x` + `tar -czf` flow.

### The seventh batch: Python, and the libraries it carries

One package, `python3`: 43 noble debs unpacked into a single payload, 30.9 MB
compressed and 77 MB installed. `ingot install python3` leaves `python3.12`
(3.12.3-1ubuntu0.17), its stdlib and shared libraries, `pip` 24.0,
`setuptools` 68.1.2, `wheel` 0.42.0 and `python3.12-venv`'s `ensurepip`
wheels behind — enough to run a script, `pip install`, or `python3 -m venv`
without a second download.

| package | category | what you type | the closure carries |
| --- | --- | --- | --- |
| python3 | tools | `python3`, `python`, `pip`, `pip3` | python3.12, libpython3.12t64/stdlib/minimal, libexpat1, libffi8, libbz2-1.0, libdb5.3t64, libcrypt1, libncursesw6, libtinfo6, media-types, netbase, tzdata |

The debs are the **full dependency closure**, the same rule the first deb
batch set: apt resolves against an empty dpkg status, so everything the
interpreter links against is in the tarball rather than assumed on the target.
That includes noble's libc6 and loader, exactly as `nano`'s payload has carried
them since the first batch. `depends` is `["ncurses-base"]` and nothing else:
terminfo is read at runtime by readline and curses, and it is Essential in
Debian, so a closure walk never pulls it in — the same exception `nano`,
`less`, `htop`, `ncdu`, `tmux` and `zsh` already make.

The payload adds `usr/bin/python -> python3`. Debian deliberately leaves bare
`python` unowned, but it is the name a person types first, and this is a
distro-level alias, not a Debian compatibility promise. It is a relative
symlink in the tarball because nothing runs `postinst` here.

One page rather than a page per deb, on purpose: `python3` is the thing a
person installs, and the closure rule means it arrives self-contained. A
separate `libpython3.12-stdlib` page would offer a library nobody installs on
its own while `python3` still had to carry it.

Not in this batch: `python3.12-dev`/`libpython3.12-dev` (the noble dev packages
pull `libc6-dev` and `linux-libc-dev`; those headers belong to the toolchain,
not a payload), `python3-tk` (Tk plus the X libraries), `python3-gdbm` (only
`dbm.gnu`; `dbm.ndbm` and `dbm.dumb` work from the stdlib), and
`idle-python3.12`. Any of them can be a follow-up payload; none is needed to
run the interpreter, pip or a venv.

Verified by chrooting into the extracted tree (`/lib64` pointed at `usr/lib64`
for the test, then removed): `python3 -V` reports 3.12.3, `ssl`, `ctypes`,
`sqlite3`, `readline`, `bz2`, `lzma`, `zlib`, `curses`, `hashlib`, `decimal`,
`uuid`, `venv`, `ensurepip` and `pip` all import, `pip --version` reports 24.0,
and `python3 -m venv /tmp/v` followed by `/tmp/v/bin/python -m pip --version`
reports the venv's own pip. Every `NEEDED` entry of every
`lib-dynload/*.so` resolves inside the payload, the tarball carries no absolute
or `..` paths, and the `sha256` is of the bytes actually uploaded. Like the
other deb batches, it has not been boot-tested on a running image.

### The eighth batch: the basics

Sixteen packages. The earlier batches filled in a desktop, a network toolkit and
a hacking shelf; this one is the layer underneath all of them — the commands a
person reaches for before they know what they are looking for.

| package | category | what you type |
| --- | --- | --- |
| bash | tools | `bash` |
| procps | tools | `ps`, `top`, `free`, `pgrep`, `pkill`, `watch`, `uptime`, `vmstat`, `sysctl` |
| psmisc | tools | `pstree`, `killall`, `fuser` |
| neovim | tools | `nvim` |
| micro | tools | `micro` |
| eza | tools | `eza`, `exa` |
| git-delta | tools | `delta` |
| gh | tools | `gh` |
| binutils | tools | `readelf`, `objdump`, `nm`, `strings`, `ar` |
| sysstat | tools | `sar`, `iostat`, `mpstat`, `pidstat`, `tapestat` |
| smartmontools | tools | `smartctl` |
| lm-sensors | tools | `sensors` |
| parted | tools | `parted` |
| gddrescue | tools | `ddrescue` |
| nftables | network | `nft` |
| wireguard-tools | network | `wg`, `wg-quick` |

`bash` is the one that changes what can run at all. `neofetch` was dropped from
this repo because the image had no bash, and the fix then was to pick a
compiled binary instead; the gap itself stayed. The payload also has to create
`/bin/bash`: the image's `/bin` is busybox's real directory, not Ubuntu's
`usr`-merged symlink, so a file at `usr/bin/bash` alone does not satisfy a
`#!/bin/bash` shebang. The payload writes that relative symlink itself, the same
way the `update-alternatives` renames above are handled.

`procps` and `psmisc` replace the busybox applets where the applet stops being
enough (`ps aux`, a live `top`, `pgrep -f`, `pstree`). `procps` also supplies
`sysctl` from `/usr/sbin`, so its payload aliases it into `/usr/bin`. The same
aliasing puts `smartctl`, `nft`, `parted` and `sar` (shipped as `sar.sysstat`)
on the default `PATH`; nothing runs `postinst`, so the payload is the only place
those names can come from.

`neovim` and `micro` are the two editors a person is likely to type before
`vim`; `eza` and `git-delta` are the modern `ls` and the diff pager that make
`git log` readable; `gh` is the CLI for the site the whole project lives on.
`binutils` adds `readelf`, `objdump`, `nm`, `strings` and `ar`, which the image
never had: `file` could say what a binary is, but nothing could show what is
inside it.

`sysstat`, `smartmontools` and `lm-sensors` answer three different versions of
"what is this machine doing": `iostat`/`sar` for load over time, `smartctl` for
the disk's own health, `sensors` for temperature and fans. `parted` and
`gddrescue` are the disk pair — partition it, then rescue what is on it before
anything else touches it.

`nftables` and `wireguard-tools` are the two network basics that were missing.
`wg` is a compiled binary; `wg-quick` is a bash script that calls `ip` and
`sysctl`, so its page declares all three (`bash`, `iproute2`, `procps`). A
config that sets `DNS=` also needs `resolvconf`, which is not packaged — the
interface comes up, the DNS line does not.

Three notes on what the payloads carry:

- `bash`, `neovim`, `parted` and `procps` depend on `ncurses-base` for the same
  reason as the ncurses programs above: readline and `top` read terminfo at
  runtime, and terminfo is `Essential: yes`, so the closure walk never pulls it.
- `micro`'s upstream package declares no `Depends` at all even though the binary
  is dynamically linked; the payload carries `libc6` itself rather than trusting
  the target to have a glibc.
- `lm-sensors` carries Perl, because `sensors-detect` is a Perl program. `sensors`
  itself is C and does not need it; the package is the unit, so the interpreter
  comes along.

Every command was run from the extracted tree through the payload's own loader
(scripts through bash), every `NEEDED` entry resolves inside the tarball, the
tarballs carry no absolute or `..` paths, and each `sha256` is of the bytes that
were uploaded. Like the other deb batches, it has not been boot-tested on a
running image.

### The ninth batch: cava and VS Code

Two packages, both desktop finishing moves:

| package | category | what you type |
| --- | --- | --- |
| cava | tools | `cava` — the terminal audio visualizer |
| code | tools | `code`, `code-tunnel` — VS Code |

`cava` is the noble `0.7.4-1build2` deb tree — the binary, the example config
and the `cava.psf` console font — rebuilt as `0.7.4-1copper1` with upstream's
two-line PulseAudio fix: the shipped `0.7.4` freed the main loop before it had
stopped and segfaulted on open. The rebuild bundles iniparser, so the binary's
`NEEDED` entries are ALSA, pulse-simple, pulse, fftw3, ncursesw, tinfo and libc,
all already on the image; terminfo lives under `/usr/share/terminfo` too. The
payload is still the deb tree alone with an empty `depends`.

`code` is Microsoft's `1.145.2` deb (the one from their apt repo, not the
tarball). The deb unpacks everything under `usr/share/code` and creates
`usr/bin/code` in its `postinst`, so the payload adds that symlink itself —
`usr/bin/code -> ../share/code/bin/code`, relative, the same rule the
`update-alternatives` renames follow. Its `NEEDED` closure resolves against the
image's GTK3/X11 stack with exactly one exception:
`microsoft-authentication`'s `libmsalruntime.so` wants `libwebkit2gtk-4.1.so.0`,
which the image does not ship. That one file is dropped from the payload rather
than dragging the webkit2gtk closure in behind it — a hundred-plus megabytes for
an authentication path — and without it VS Code's Microsoft login falls back to
the browser/device-code flow, which needs no extra library.

At 377 MB compressed (~1.1 GB installed) `code` is now the largest payload in
the repo, past `atril`'s 243 MB. It is still one payload: the closure rule means
`ingot install code` arrives able to run.

Verified the same way as the other deb batches: every `NEEDED` entry resolves
(inside the payload or against the image's shipped sonames, after the one
documented drop), the tarballs carry no absolute or `..` paths, and each
`sha256` is of the bytes actually uploaded. Not boot-tested on a running
image.

### The tenth batch: wine

One package, and the largest by install size: `wine` 9.0 (`9.0~repack-4build3`,
noble universe). It is both halves, not just the 64-bit one:

| what | where |
| --- | --- |
| `wine`, `winecfg`, `wineboot`, `wineconsole`, `winedbg`, `winefile`, `winepath`, `regedit`, `regsvr32`, `msiexec`, `wineserver` | `usr/bin` |
| 64-bit runtime, Windows DLLs and the `x86_64-unix` modules | `usr/lib/x86_64-linux-gnu/wine` |
| 32-bit runtime, Windows DLLs and the `i386-unix` modules | `usr/lib/i386-linux-gnu/wine` |
| Wine's own fonts (Liberation substitutes, the fixed/vga faces) | `usr/share/wine/fonts` |
| binfmt registration for `.exe` | `usr/lib/binfmt.d/wine.conf` |

The closure is 243 noble debs across **both architectures**, resolved with the
same empty-dpkg-status rule as every other batch: `wine`, `wine64`, `wine32`,
`wine-binfmt`, `fonts-wine`, `libwine` (amd64 *and* i386) and everything they
link against. 32-bit matters here in a way it does not for the rest of the repo:
a large share of Windows software is still i386, and a wine that cannot start a
32-bit `.exe` is the half of wine people notice. That is why the payload carries
an i386 glibc, an i386 loader and the i386 side of `libwine` — and why it is
492 MB compressed, ~1.4 GB installed.

Three hand-fixes on top of the deb trees, all of them the same rule this repo
has hit before:

- **The command names.** Debian creates `/usr/bin/wine`, `winecfg`, `wineboot`
  and the rest with `update-alternatives` in `postinst`, which never runs under
  `dpkg-deb -x`. The debs ship only the `*-stable` names. The payload adds the
  plain names as relative symlinks (`usr/bin/wine -> wine-stable`), because the
  names a person types are the package.
- **The 32-bit loader.** Every i386 ELF hard-codes `/lib/ld-linux.so.2`. Noble's
  `libc6:i386` installs the loader at `usr/lib/i386-linux-gnu/ld-linux.so.2` and
  relies on the merged-usr `/lib` symlink; the image's `/lib` is a real
  directory (busybox and the musl loader live there). The payload therefore
  ships `lib/ld-linux.so.2 -> ../usr/lib/i386-linux-gnu/ld-linux.so.2`.
- **What is not shipped.** `/etc` and `/var` are dropped: PAM, fontconfig,
  `ld.so.conf` and apt belong to the running image, and the closure only has
  noble defaults for them. So are the base-system programs the empty-status
  resolve drags in (`passwd`, `chage`, `gpasswd`, `debconf` and friends) — their
  libraries stay, because the closure genuinely links them, but nothing in a
  wine install should overwrite the image's own `passwd`. Docs, man pages,
  locales and desktop icons are stripped too.

Footprint is the honest caveat: ~1.4 GB installed. The live image's writable
overlay is a tmpfs capped at half of RAM, so this needs roughly 2 GB free — an
8 GB machine, or a persisted install. On a 4 GB live session `ingot install
wine` can fill the overlay. The 32-bit half is what makes it that size; a
64-bit-only payload could be about half, and is the fallback if the footprint
turns out to matter more than running 32-bit installers.

`wine-binfmt`'s `usr/lib/binfmt.d/wine.conf` is in the payload, but
`systemd-binfmt.service` reads that directory at boot, so running `./setup.exe`
by name starts working on the next boot; `wine setup.exe` works immediately.
Wine's mono and gecko are **not** bundled (they are separate downloads upstream,
not noble packages), so a .NET application will ask to fetch mono on first run.

Verified from the extracted tree through the payload's own loaders — the 64-bit
loader for `wine64 --version` and the 32-bit loader for `wine --version`, both of
which print `wine-9.0 (Ubuntu 9.0~repack-4build3)`, every `NEEDED` entry of both
stubs resolving inside the payload. The tarball carries no absolute or `..`
paths and its `sha256` is of the bytes actually uploaded. Not boot-tested on a
running Copper image.

### The eleventh batch: grub

One package, and the first one here that installs a bootloader rather than a
program you launch from a shell: `grub` 2.12 (`2.12-1ubuntu7-copper1`). It is for
a system Copper has been installed onto; the live ISO keeps its own boot path
and does not gain a second bootloader from this payload.

| what | where |
| --- | --- |
| `grub-install`, `grub-mkconfig`, `update-grub`, `update-grub2`, `grub-probe` | `usr/sbin` |
| `grub-editenv`, `grub-mkimage`, `grub-mkpasswd-pbkdf2`, `grub-mkrelpath`, `grub-file`, `grub-fstest`, `grub-mount`, and the rest | `usr/bin` |
| BIOS modules, including `i386-pc/boot_hybrid.img` | `usr/lib/grub/i386-pc` |
| UEFI modules, kernel and monolithic `grubx64.efi` | `usr/lib/grub/x86_64-efi` |
| Canonical-signed `grubx64.efi.signed`, `gcdx64.efi.signed`, `grubnetx64.efi.signed` | `usr/lib/grub/x86_64-efi-signed` |
| Shim (`shimx64.efi.signed.latest`, MokManager) | `usr/lib/shim` |
| `grub-mkconfig_lib`, unicode map, default config source | `usr/share/grub` |
| Config snippets and `GRUB_DEFAULT`/`GRUB_TIMEOUT` defaults | `etc/grub.d`, `etc/default/grub` |

Both firmware paths are in the same 20.8 MB payload: `grub-install` can write
an `i386-pc` MBR core image or register an EFI boot entry, and `update-grub`
can then generate `grub.cfg` with the staged scripts. The signed EFI binaries
and shim are shipped alongside the unsigned ones, so Secure Boot does not need
a second download. Because ingot never runs maintainer scripts, the payload
places `/etc/default/grub` and `/etc/grub.d` directly — Ubuntu installs those
through `ucf`, which would otherwise leave an installed GRUB with nothing to
run.

The closure is the grub stack's own libraries (lzma, devmapper, efivar,
efiboot, freetype, fuse3, selinux, udev, pcre2, cap, brotli, bz2, png and zlib)
plus `gettext`. It deliberately does **not** duplicate glibc or the dynamic
loader: those come from the running image, so a libc update does not have to
wait for a GRUB payload to catch up. `depends` is empty for the same reason.

Verified from the extracted tree with the payload's own loader: every ELF
reports the expected `2.12-1ubuntu7` / `gettext 0.21` version, `grub-mkimage`
built a BIOS core image from the payload's `i386-pc` modules and a PE32+ EFI
application from its `x86_64-efi` modules, `grub-editenv` created and read back
an env block, and every executable config script passed `sh -n`. The tarball
has no absolute paths, no `..` segments and no absolute symlink targets; every
entry is `root:root` with no world-writable modes, and its `sha256` is of the
bytes actually uploaded. It has not been boot-tested on a running Copper image.

## Deliberately not packaged

`niri` is a Wayland compositor, not an application: it needs a running
Wayland session plus a seat manager (`seatd`/`logind`) to take the seat, while
Copper's live image boots under busybox init. Nothing installable would make it
start, so it is a v1.2 project, not a package. Shipping it would only add a
payload that cannot run. (The compositor is instead baked into the ISO by the
`niri` build stage, behind the first-boot wizard's Desktop question. The
*config* for that session **is** packaged — `niri-configs` above — because it
is plain files with no runtime to satisfy.)

## Regenerating and checking the index

`index.json` is derived data. The **page files are the source of truth**, and
the index is rebuilt from them so it cannot name a package that does not exist:

    python3 tools/index.py           # validate the pages, then write index.json
    python3 tools/index.py --check   # validate, and fail if index.json is stale

It refuses to write a page that is not JSON, whose `name`/`category` disagree
with the file and directory it lives in, that is missing `version`, `url`,
`size`, `sha256` or `depends`, or whose `depends` names something with no page.
The output is strict JSON *and* one entry per line, because `ingot` reads it as
text (a POSIX sh script with no JSON parser — `category_for()` seds the line).

The re-read at the end is not ceremony. The first version of this generator
wrote every entry and then stopped, one byte short of the closing brace: valid
enough for `ingot`'s line reader, invalid JSON for `jq`, a browser, or anything
else. `index.json` shipped that way once.

The generator now also rejects a package page whose fields do not start their
own lines. A minified page is valid JSON and invisible to `ingot`, whose `jget`
is a sed line matcher: `gsettings` shipped that way, so every field `ingot`
looked for came back empty and the package could not install. Its page is now
written one field per line with the same url, size and sha256, and
`tools/index.py --check` fails on the next one.

The other half is the release itself:

    python3 tools/audit.py           # every page vs the asset it points at

It resolves each page's URL, lists that release's assets, and checks the name,
size and `sha256` against what GitHub reports, then reports assets no page
names — a payload published and never offered, or removed from the pages and
left behind. It uses `GITHUB_TOKEN`/`GH_TOKEN` if set and works unauthenticated
if not.

## Adding a package

1. **Stage and build the tarball.** Contents extract relative to `/`; use
   `usr/...` paths only — no absolute paths, no `..`:

       mkdir -p staging/usr/bin
       cp hello staging/usr/bin/
       tar -czf hello-1.0-1.tar.gz -C staging usr
       tar -tzf hello-1.0-1.tar.gz     # inspect: usr/... only

   If the command name comes from the deb's `postinst` — an
   `update-alternatives` name, or a Debian rename — add it yourself as a
   relative symlink in the staging tree. Nothing runs `postinst` here, so the
   payload is the only thing that can create it:

       tar -tzf hello-1.0-1.tar.gz | grep bin/   # is the name in there?
       ln -s hello staging/usr/bin/hello         # only if it is missing

2. **Upload it to a Release** (Pages is not for binaries):

       gh release create payloads-v1 hello-1.0-1.tar.gz
       # or, if the release already exists:
       gh release upload payloads-v1 hello-1.0-1.tar.gz

   Two things bite here. A `+` in the asset name **must** be sent as `%2B`
   (GitHub turns a literal `+` into `.`, so `7zip-23.01+dfsg-11.tar.gz`
   becomes `7zip-23.01.dfsg-11.tar.gz` and the page's URL 404s), and `gh`
   eventually times out with `HTTP 408: Upload body timed out due to
   inactivity` on the ~70 MB payloads, where `curl --retry 10
   --retry-all-errors --data-binary @file` succeeds (the 163 MB
   `fonts-noto-extra` payload is the current worst case, and it went up that
   way). Delete any same-named asset first; `curl` has no `--clobber`.

3. **Compute the sha256 of the exact asset bytes** (the file you just
   uploaded — hash it locally, don't rebuild after hashing):

       sha256sum hello-1.0-1.tar.gz | awk '{print $1}'

4. **Write the page** at `iso/copper/pkg/<category>/<name>` (one file per
   package, no extension), pretty-printed, one key per line:

       {
         "name": "hello",
         "version": "1.0-1",
         "category": "tools",
         "url": "https://github.com/12hrformat/copper-ingot-repo/releases/download/payloads-v1/hello-1.0-1.tar.gz",
         "size": <payload bytes>,
         "sha256": "<64-char hex of the payload tarball>",
         "depends": []
       }

5. **Regenerate `index.json`** — the generator reads the pages, so this is one
   command, not an edit:

       python3 tools/index.py

   No page, no entry. Hand-editing the index is how it drifted out of step with
   the pages before.

6. **Commit and push.** GitHub Pages republishes from `main` (root) within a
   minute or so.

## Verifying

Point ingot at the site and install into a scratch root — it never touches
your real filesystem this way (`ingot` is
`iso/rootfs-overlay/usr/bin/ingot` in `12hrformat/copper`):

    INGOT_REPO="https://12hrformat.github.io/copper-ingot-repo" \
    INGOT_ROOT="$PWD/scratch" \
    sh ingot install tcpdump

Success prints:

    ingot: installed libpcap
    ingot: installed tcpdump

and the files appear under `scratch/` (`scratch/usr/bin/tcpdump`,
`scratch/usr/lib/libpcap.so.1`, ...). ingot also records an installed
manifest under `<root>/var/lib/ingot/`, verifies the payload sha256 before
unpacking, and deletes the package JSON from `/tmp` when it is done.