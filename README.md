# Scaryrawr Formulae

## How do I install these formulae?

`brew install scaryrawr/formulae/<formula>`

Or `brew tap scaryrawr/formulae` and then `brew install <formula>`.

Or, in a [`brew bundle`](https://github.com/Homebrew/homebrew-bundle) `Brewfile`:

```ruby
tap "scaryrawr/formulae"
brew "<formula>"
```

## Documentation

`brew help`, `man brew` or check [Homebrew's documentation](https://docs.brew.sh).

## Maintenance

The tap checks daily for stable releases of `devpod`, `navigit`, `sl`, and
`zpiral`, as well as new OpenMono casks. Run **Update Formula Versions** from
the tap's Actions tab to check immediately. The workflow uses the tap's built-in
`GITHUB_TOKEN` and opens a PR when a pin changes.

`devpod` installs the CLI and desktop app on macOS (Intel and Apple Silicon)
and Linux x86_64. Linux ARM64 installs only the CLI because upstream does not
publish a desktop build for that platform. Launch the desktop app with
`devpod-desktop` from a graphical session; the Linux launcher uses the AppImage's
temporary extract-and-run mode, so FUSE is not required. Run `brew info devpod`
for the commands to link the macOS app into Applications or add the Linux desktop
menu entry.
The daily updater keeps the CLI and all desktop assets on the same release.

The `magus` formula and its automatic updater have been removed because the
upstream repository and release downloads no longer exist.

The `font-openmono`, `font-openmono-nerd`, and `font-openmono-kinky` casks
install the OpenMono font families from `anomalyco/openmono` releases with the
cask `font` stanza: `brew install --cask scaryrawr/formulae/font-openmono`.
Each cask moves its family's whole `ttf` directory into its own
`~/Library/Fonts` subfolder (`~/Library/Fonts/OpenMono` and so on); macOS
scans the font folders recursively, so the styles are picked up and new
upstream styles need no cask changes. The daily update workflow refreshes them
too: `scripts/update-openmono.py` bumps each version and checksum.

`zpiral` uses Zig 0.15, matching its source release. Its install test checks the
executable without starting the hardware-dependent multitouch daemon.

PR CI uses Homebrew's formula-change detection and tests stable formulae with
`brew test-bot`. Head-only `omlx` is built and tested separately on Apple Silicon
macOS runners with `--with-audio`, including when a PR also changes stable
formulae. The formula uses Python 3.11 because Misaki, required for audio, does
not support Python 3.13.

The fork's core dependencies own the `mlx-audio` source pin, including the version
required by `mlx-vlm`. `--with-audio` adds the optional audio dependencies and
bundled spaCy model without reinstalling `mlx-audio` from a separate formula pin.
Both installation and `brew test` run `pip check` to detect dependency conflicts.

Before installing or rebuilding `omlx`, make its Blood compiler dependency
available from the official tap. If you already installed Blood from this tap,
run these commands before `brew update` so Homebrew can migrate the installation:

```sh
brew tap anomalyco/tap
brew trust --formula anomalyco/tap/blood
```

Homebrew installs `anomalyco/tap/blood` to build the oMLX CPU extension.
For standalone use, run `brew install anomalyco/tap/blood`.

To serve GGUF models with [Actual](https://github.com/actual-computer/actual-cpp),
install `brew install --HEAD --with-actual-server scaryrawr/formulae/omlx`.
If you already run a GGUF-capable oMLX build, install just the helper with
`brew install scaryrawr/formulae/actual-server`. The helper is optional and
leaves upstream's `llama-server` executable in place. Choose **Actual** in
the model's **Advanced** settings. The formula pins the revision used by
the oMLX macOS app and builds it locally with Metal for Apple Silicon.

To reinstall head-only `omlx`, use `brew reinstall scaryrawr/formulae/omlx`
without `--HEAD`; Homebrew preserves the installed build options. If virtualenv
creation fails before pip runs, verify the Homebrew Python executable works and
repair an incomplete Python installation with `brew reinstall python@3.11`.

`omlx --with-custom-kernel` builds the five consolidated native kernel packages
(`attention`, `lowbit`, `oqh`, `quant_matmul`, and `sparse_index`) using MLX's
`MetalExtension` builder, which generates its own CMake files. It requires Xcode
and a usable Metal compiler; the formula preserves support for an already mounted
Metal toolchain when Xcode's `xcrun` cannot invoke it. Compiler routing is local to
the build and does not change the system toolchain. Missing kernel sources or
packaged Metal libraries are errors, not a reason to silently disable acceleration.

The installer uses pip, not uv. Set `HOMEBREW_PIP_INDEX_URL` to select a package
index for the formula and its isolated builds; `UV_DEFAULT_INDEX` alone does not
configure pip. The selected feed must contain the exact MLX and native ABI
dependencies pinned by the fork.
Alternatively, this formula accepts a scoped
`HOMEBREW_PIP_FIND_LINKS=/absolute/path/to/wheelhouse` to supply verified,
compatible wheels at those exact versions, including to pip's isolated builds,
without changing the index for other dependencies. Homebrew removes ordinary
`PIP_FIND_LINKS` from its entry-point environment; the formula explicitly forwards
the Homebrew-prefixed setting to pip. This setting takes precedence over any
inherited `PIP_FIND_LINKS`.

Run the install-stage and toolchain regression fixtures with
`python3 -m unittest discover -s tests`. The fixtures do not install a formula or
restart services; on macOS with Metal available they also compile and link a tiny
test library in a temporary directory.
