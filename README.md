# VeltOS Revival

VeltOS Revival is a fresh, Arch-based continuation of VeltOS. It aims to keep
the original project's approachable, Material-inspired desktop identity while
replacing components that no longer build against supported Linux software.

## Current direction

- Build live media from the current `archiso` releng profile format.
- Use KDE Plasma as the maintained desktop foundation, applying VeltOS colors
  and original artwork in the live session.
- Use Archinstall as the initial installation engine, exposed through a
  desktop launcher with KDE Plasma preselected. Disk layout and credentials
  remain interactive; the profile does not select or erase a drive.
- Keep the live image on official Arch repositories; do not rely on the
  unavailable VeltOS package server or unsigned third-party repositories.

The live session autologs into a temporary `veltlive` account. Its password is
empty only in the non-persistent live image, and passwordless `sudo` is limited
to launching Archinstall.

The original Graphene/Cmk/Clutter implementation is not copied into this
repository. Its APIs are tightly coupled to an obsolete graphics stack, and
the archived repositories do not all provide clear project-wide reuse terms.
Legacy source and visual assets will only be imported after their licenses and
provenance are verified.

## Build the live image

Build on a current Arch Linux system with `archiso` installed:

```sh
sudo mkarchiso -v -w /var/tmp/veltos-work -o out iso/profile
```

Pushing ISO profile changes to `main` also runs the **Build VeltOS ISO**
workflow, which builds the ISO and smoke-tests boot to the graphical target in
QEMU in BIOS and UEFI modes. Download its `veltos-iso` artifact from the
completed GitHub Actions run to test the image.

Run the profile checks with:

```sh
python -m unittest discover -s tests
```

The first profile is a development baseline, not a release image. It has not
yet been built or boot-tested on hardware. It currently targets x86_64.
The installed system receives KDE Plasma; packaging and applying VeltOS
branding to installed systems is a follow-up step.

## Repository layout

- `iso/profile/` — live ISO profile and VeltOS runtime configuration.
- `branding/` — original VeltOS Revival palette and wallpaper source.
