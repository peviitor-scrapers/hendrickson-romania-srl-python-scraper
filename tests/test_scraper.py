import unittest
from unittest import mock

from scraper import anaf, api, index, website
from scraper.config import company_config, scraper_config


class TestConfig(unittest.TestCase):
    def test_company_identity(self):
        self.assertEqual(company_config["id"], "10405877")
        self.assertEqual(company_config["company"], "HENDRICKSON ROMANIA SRL")
        self.assertEqual(scraper_config["source"], "anofm+website")

    def test_prefixes_cover_both_sources(self):
        prefixes = scraper_config["jobDetailsPrefixes"]
        self.assertTrue(any("mediere.anofm.ro" in item for item in prefixes))
        self.assertTrue(any("hendrickson-intl.com" in item for item in prefixes))


class TestTitleCleaning(unittest.TestCase):
    def test_strips_cor_code(self):
        self.assertEqual(
            anaf.clean_title("215202 - INGINER AUTOMATIST"),
            "INGINER AUTOMATIST")
        self.assertEqual(
            anaf.clean_title("722312 - OPERATOR LA MASINI-UNELTE"),
            "OPERATOR LA MASINI-UNELTE")

    def test_keeps_title_without_code(self):
        self.assertEqual(anaf.clean_title("SAP Business Analyst"), "SAP Business Analyst")
        self.assertEqual(anaf.clean_title("  INGINER  "), "INGINER")


class TestMapping(unittest.TestCase):
    def test_map_to_job(self):
        job = index.map_to_job(
            {"title": "Test Job", "url": "https://example.com/job",
              "location": ["Sibiu"], "date": "2026-11-30"},
            "2026-12-03T12:00:00Z",
        )
        self.assertEqual(job["cif"], "10405877")
        self.assertEqual(job["company"], "HENDRICKSON ROMANIA SRL")
        self.assertEqual(job["location"], ["Sibiu"])
        self.assertEqual(job["status"], "scraped")

    def test_map_to_job_uses_company_location_when_missing(self):
        job = index.map_to_job(
            {"title": "Test", "url": "https://example.com/job", "location": []},
            "2026-12-03T12:00:00Z",
        )
        self.assertEqual(job["location"], ["Sibiu"])


class TestWebsiteParsing(unittest.TestCase):
    ROW = (
        '<tr><td>Sibiu, Romania</td><td>SAP Business Analyst</td>'
        '<td><a href="/en-eu/resources/literature/eu-jobs/ro-sap">Download</a></td></tr>'
    )

    def test_find_jobs_none_when_page_unavailable(self):
        with mock.patch.object(website, "fetch", return_value=None):
            self.assertIsNone(website.find_jobs())

    def test_find_jobs_parses_romanian_row(self):
        page = (
            "<table><tr><th>Location</th><th>Position</th></tr>"
            + self.ROW
            + "<tr><td>Wroclaw, Poland</td><td>Other</td></tr></table>"
        )
        with mock.patch.object(website, "fetch", return_value=page):
            jobs = website.find_jobs()
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["title"], "SAP Business Analyst")
        self.assertEqual(jobs[0]["location"], ["Sibiu"])
        self.assertEqual(
            jobs[0]["url"],
            "https://www.hendrickson-intl.com/en-eu/resources/literature/eu-jobs/ro-sap")


class TestCleanup(unittest.TestCase):
    def test_stale_urls_only_for_our_sources(self):
        existing = [
            {"url": "https://mediere.anofm.ro/app/module/mediere/job/1"},
            {"url": "https://www.hendrickson-intl.com/en-eu/resources/literature/eu-jobs/x"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://mediere.anofm.ro/app/module/mediere/job/2"}
        stale = []
        for prefix in scraper_config["jobDetailsPrefixes"]:
            stale.extend(api.stale_urls(existing, fresh, prefix))
        self.assertEqual(sorted(stale), sorted([existing[0]["url"], existing[1]["url"]]))

    def test_cleanup_prefixes_drop_website_when_unavailable(self):
        self.assertEqual(index.cleanup_prefixes(None), [scraper_config["jobDetailsPrefix"]])
        self.assertEqual(index.cleanup_prefixes([]), scraper_config["jobDetailsPrefixes"])

    def test_merge_deduplicates_by_url(self):
        job = {"title": "A", "url": "https://example.com/1"}
        other = {"title": "B", "url": "https://example.com/2"}
        self.assertEqual(index.merge_jobs([job], [job, other]), [job, other])


if __name__ == "__main__":
    unittest.main()
