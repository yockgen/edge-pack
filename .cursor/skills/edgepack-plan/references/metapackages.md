# Edge Pack metapackage vocabulary

Edge Pack installs Intel **metapackages** — thin umbrella packages whose apt
`Depends:` pull in the real drivers/libraries. The TUI (and this skill) only
ever choose from the vocabulary below; apt dependency resolution does the rest.
Source of truth: `edgepack-installer/data/edgepacks-template.yml` and
`edgepack-metadata/`.

## Base profiles (choose exactly one)

| Profile key | Metapackage | Supported OS | Notes |
|---|---|---|---|
| `base-standard` | `intel-edge-base-standard` | Ubuntu 24.04, 26.04 | Graphics + media + AI compute. Conflicts with realtime on 26.04. |
| `base-realtime` | `intel-edge-base-realtime` | Ubuntu 26.04 only | Depends on `ubuntu-realtime`; bundles TSN. |

## Add-on profiles (zero or more)

| Add-on key | Metapackage | Category | Platform | Notes |
|---|---|---|---|---|
| `ffmpeg` | `intel-edge-media-ffmpeg` | Application/Tools | ptl, wcl | FFmpeg with Intel GPU support. |
| `gstreamer` | `intel-edge-media-gst` | Application/Tools | ptl, wcl | GStreamer with Intel GPU support. |
| `manageability` | `intel-edge-manageability` | Intel Technologies | ptl, wcl | Intel vPro manageability. |
| `ipu` | `intel-edge-ipu` | Intel Technologies | ptl only | Camera IPU. Preseeds a specific GMSL board (`max96724-cexd-intrbl`) + sensor (`d3_isx031`). |
| `tsn` | `intel-edge-tsn` | Intel Technologies | ptl, wcl | Time-Sensitive Networking. Already included in `base-realtime`. |

## Dependency-only (never selected directly)

`intel-edge-graphics-*` (core/display/sriov/udeb) and `intel-edge-media-core`
arrive transitively via `intel-edge-base-standard`'s dependencies. Do not pass
them to the installer directly.

## Platforms and OS keys

- Platforms: `ptl` (Panther Lake), `wcl` (Wildcat Lake). Detected from the CPU model.
- OS variants: `ubuntu_noble` (24.04), `ubuntu_resolute` (26.04). Detected from `/etc/os-release`.

## Known gap: NPU

`intel-edge-npu` exists in `edgepack-metadata/` (and is listed in the top-level
Edge Pack README) but has **no profile in the manifest**, so the current
installer cannot install it and this skill does not offer it. If NPU support is
needed, a `npu` profile must first be added to `edgepacks-template.yml`.
