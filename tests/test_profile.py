import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "iso/profile"
AIROOTFS = PROFILE / "airootfs"


class ArchIsoProfileTests(unittest.TestCase):
    def test_installer_presets_plasma_without_selecting_a_disk(self):
        config = json.loads(
            (AIROOTFS / "etc/archinstall/veltos.json").read_text(encoding="utf-8")
        )

        self.assertEqual(
            config["profile_config"]["profile"]["details"], ["KDE Plasma"]
        )
        self.assertNotIn("disk_config", config)
        self.assertNotIn("harddrives", config)
        self.assertNotIn("custom_commands", config)

    def test_iso_package_list_has_archiso_bootstrap_requirements(self):
        packages = [
            line.strip()
            for line in (
                (PROFILE / "packages.x86_64")
                .read_text(encoding="utf-8")
                .splitlines()
            )
            if line.strip() and not line.lstrip().startswith("#")
        ]

        self.assertEqual(len(packages), len(set(packages)))
        self.assertTrue({"mkinitcpio", "mkinitcpio-archiso"} <= set(packages))
        self.assertIn("syslinux", packages)

    def test_bios_and_uefi_boot_configs_are_present(self):
        syslinux = (PROFILE / "syslinux/syslinux.cfg").read_text(
            encoding="utf-8"
        )
        self.assertIn("systemd.firstboot=0", syslinux)
        self.assertTrue(
            (
                PROFILE / "efiboot/loader/entries/01-veltos.conf"
            ).is_file()
        )
        uefi = (
            PROFILE / "efiboot/loader/entries/01-veltos.conf"
        ).read_text(encoding="utf-8")
        self.assertIn("systemd.firstboot=0", uefi)

    def test_initramfs_includes_archiso_live_root_hooks(self):
        config = (
            AIROOTFS / "etc/mkinitcpio.conf.d/archiso.conf"
        ).read_text(encoding="utf-8")

        self.assertIn("archiso archiso_loop_mnt", config)
        self.assertIn("block filesystems", config)

    def test_live_graphical_session_waits_for_user_and_network(self):
        manager = AIROOTFS / "etc/systemd/system"
        sddm = (AIROOTFS / "etc/sddm.conf.d/10-veltos.conf").read_text(
            encoding="utf-8"
        )
        dropin = (
            manager / "sddm.service.d/10-veltos-live-user.conf"
        ).read_text(encoding="utf-8")

        self.assertIn("User=veltlive", sddm)
        self.assertIn("Session=plasma.desktop", sddm)
        self.assertIn("Requires=veltos-live-user.service", dropin)
        self.assertEqual(
            (manager / "graphical.target.wants/display-manager.service").readlink(),
            Path("../display-manager.service"),
        )
        self.assertTrue(
            (manager / "multi-user.target.wants/NetworkManager.service").is_symlink()
        )

    def test_live_appearance_uses_provided_wallpaper(self):
        wallpaper = (
            AIROOTFS
            / "usr/share/wallpapers/VeltOS/contents/images/velt-wallpaper.jpg"
        )
        appearance = (
            AIROOTFS / "usr/local/lib/veltos/apply-live-appearance"
        ).read_text(encoding="utf-8")

        self.assertTrue(wallpaper.is_file())
        self.assertIn(
            "/usr/share/wallpapers/VeltOS/contents/images/velt-wallpaper.jpg",
            appearance,
        )


if __name__ == "__main__":
    unittest.main()
