import unittest

from unity_store.catalog import CATALOG_RAW, build_catalog, catalog_categories
from unity_store.models import (
    CATEGORIES,
    SOURCE_ORDER,
    format_votes,
    star_rating,
    stars_markup,
)


class CatalogTests(unittest.TestCase):
    def test_categories_match_screenshot_order(self):
        self.assertEqual(catalog_categories(), CATEGORIES)
        self.assertEqual(len(CATEGORIES), 14)
        self.assertEqual(CATEGORIES[0], "Accessories")
        self.assertEqual(CATEGORIES[-1], "Universal Access")

    def test_raw_catalog_is_valid(self):
        slugs = set()
        categories_with_items = set()
        for item in CATALOG_RAW:
            self.assertNotIn(item["slug"], slugs)
            slugs.add(item["slug"])
            self.assertTrue(item["name"])
            self.assertIn(item["category"], CATEGORIES)
            categories_with_items.add(item["category"])
            self.assertGreaterEqual(item["rating"], 0)
            self.assertLessEqual(item["rating"], 5)
            self.assertGreaterEqual(item["votes"], 0)
            self.assertTrue(item["sources"], "{} has no sources".format(item["slug"]))
            for source, package_id in item["sources"].items():
                self.assertIn(source, SOURCE_ORDER)
                self.assertTrue(isinstance(package_id, str) and package_id)
        # Every sidebar category has something to show on a full system.
        self.assertEqual(categories_with_items, set(CATEGORIES))

    def test_has_new_and_recommended_items(self):
        self.assertGreaterEqual(len([i for i in CATALOG_RAW if i["new"]]), 8)
        self.assertGreaterEqual(
            len([i for i in CATALOG_RAW if i["recommended"]]), 8
        )

    def test_build_catalog_filters_by_available_sources(self):
        self.assertEqual(build_catalog([]), [])
        pacman_only = build_catalog(["pacman"])
        self.assertTrue(pacman_only)
        for pkg in pacman_only:
            self.assertEqual(list(pkg.sources.keys()), ["pacman"])
        slugs = {pkg.slug for pkg in pacman_only}
        self.assertIn("vlc", slugs)
        self.assertNotIn("spotify", slugs)  # only flatpak/snap
        self.assertNotIn("ubuntu-restricted-extras", slugs)  # apt only

        with_flatpak = build_catalog(["pacman", "flatpak"])
        spotify = next(p for p in with_flatpak if p.slug == "spotify")
        self.assertEqual(spotify.sources, {"flatpak": "com.spotify.Client"})
        vlc = next(p for p in with_flatpak if p.slug == "vlc")
        self.assertEqual(list(vlc.sources.keys()), ["pacman", "flatpak"])

    def test_source_priority_puts_native_first(self):
        pkg = next(p for p in build_catalog(["snap", "flatpak", "apt"]) if p.slug == "firefox")
        self.assertEqual(
            list(pkg.sources.keys()), ["apt", "flatpak", "snap"]
        )

    def test_ubuntu_restricted_extras_is_apt_only(self):
        apt = build_catalog(["apt"])
        slugs = {pkg.slug for pkg in apt}
        self.assertIn("ubuntu-restricted-extras", slugs)
        self.assertIn("synaptic", slugs)


class RatingTests(unittest.TestCase):
    def test_star_rating_rounds(self):
        self.assertEqual(star_rating(4.7), 5)
        self.assertEqual(star_rating(4.4), 4)
        self.assertEqual(star_rating(0), 0)
        self.assertEqual(star_rating(-2), 0)
        self.assertEqual(star_rating(9), 5)
        self.assertEqual(star_rating(None), 0)

    def test_stars_markup_has_five_stars(self):
        markup = stars_markup(4.0)
        self.assertIn("★★★★", markup)
        self.assertIn("☆", markup)
        self.assertEqual(markup.count("★") + markup.count("☆"), 5)
        self.assertIn("☆☆☆☆☆", stars_markup(0))

    def test_format_votes(self):
        self.assertEqual(format_votes(453), "(453)")
        self.assertEqual(format_votes(0), "")


if __name__ == "__main__":
    unittest.main()
