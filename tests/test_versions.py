"""The two required versions (SPEC.md sections 3.7 and 6; S13): one model for all, or seven different ones.

The models are written out here on purpose. Taking them from the code would let a wrong table pass its own test.
"""

import json
import re
import tempfile
from dataclasses import replace
from pathlib import Path

import psycopg

from tests.browser import CODE, WebTest
from tests.database import database_url
from tests.fakes import FakeProvider
from tribunal.examples import add_example
from tribunal.roles import official_sheet
from tribunal.settings import PRICES, VERSIONS

HAIKU = "anthropic/claude-haiku-5.5"
SEVEN = {
    "jon_snow": "mistralai/mistral-5-flash",
    "tyrion_lannister": "deepseek/deepseek-v4.1-flash",
    "daenerys_targaryen": "qwen/qwen3.8-flash",
    "grey_worm": "z-ai/glm-5.3-flash",
    "judge_a": HAIKU,
    "judge_b": "openai/gpt-6-luna",
    "judge_c": "google/gemini-3.5-flash-lite",
}
ONE_RUN, MIXED_RUN = "docs/runs/second-real-run.json", "docs/runs/third-real-run.json"


class Versions(WebTest):
    def run_version(self, version, provider=None):
        """Start one version through the web page. Return its path and the model each role was sent to."""
        self.serve(provider or FakeProvider())
        page = self.visitor.post("/runs", code=CODE, sheet=official_sheet(), version=version)
        self.assertEqual(page.status, 303, page.text)
        self.tribunal.wait()
        return page.headers["Location"], {request.role_id: request.model for request in self.provider.requests}

    def test_version_1_sends_all_seven_roles_to_one_model(self):
        _, models = self.run_version("one")
        self.assertEqual(models, dict.fromkeys(SEVEN, HAIKU))

    def test_version_2_sends_each_role_to_a_different_model(self):
        _, models = self.run_version("seven")
        self.assertEqual(models, SEVEN)
        self.assertEqual(len(set(models.values())), 7)
        self.assertEqual(len({model.split("/")[0] for model in models.values()}), 7)

    def test_nothing_but_the_model_differs(self):
        sent = []
        for version in ("one", "seven"):
            self.run_version(version)
            sent.append({
                # Each call marks its data with a new random number. Only that may differ besides the model.
                r.role_id: (re.sub(r"[0-9a-f]{16}", "#", str(r.messages)), r.max_tokens, r.timeout, r.format)
                for r in self.provider.requests
            })
        self.assertEqual(*sent)

    def test_every_model_has_a_price(self):
        for version in VERSIONS.values():
            self.assertLessEqual(set(version.models.values()), set(PRICES))

    def test_the_form_offers_exactly_the_two_versions(self):
        body = self.visitor.get("/new").body
        self.assertEqual(re.findall(r'name="version" value="(\w+)"', body), ["one", "seven"])

    def test_an_unknown_or_missing_version_is_refused_before_any_call(self):
        for fields in ({"version": "three"}, {}):
            page = self.visitor.post("/runs", code=CODE, sheet=official_sheet(), **fields)
            self.assertEqual(page.status, 400)
            self.assertIn("version", page.text)
        self.assertEqual(self.provider.requests, [])

    def test_a_refused_form_keeps_the_chosen_version(self):
        page = self.visitor.post("/runs", code="wrong", sheet=official_sheet(), version="seven")
        self.assertRegex(page.body, r'value="seven"[^>]* checked')
        self.assertNotRegex(page.body, r'value="one"[^>]* checked')

    def test_the_run_page_names_the_version_and_every_model(self):
        path, _ = self.run_version("seven")
        page = self.decide(path)
        self.assertIn("Version 2", page.text)
        self.assertNotIn("Version 1", page.text)
        for model in SEVEN.values():
            self.assertIn(model, page.text)
        path, _ = self.run_version("one")
        page = self.decide(path)
        self.assertIn("Version 1", page.text)
        self.assertNotIn("openai/", page.text)

    def test_a_judge_is_asked_again_with_the_model_the_run_used(self):
        path, _ = self.run_version("seven", FakeProvider({"judge_b": ["prose", "prose"]}))
        with psycopg.connect(database_url()) as connection:  # as if the table of models had changed since
            connection.execute(
                "UPDATE runs SET models = replace(models::text, 'openai/gpt-6-luna', 'qwen/qwen3.8-flash')::json")
        self.provider.requests.clear()
        self.visitor.post(f"{path}/judges/judge_b/retry", code=CODE)
        self.tribunal.wait()
        self.assertEqual([request.model for request in self.provider.requests], ["qwen/qwen3.8-flash"])

    def test_both_versions_fit_the_cost_limit_of_a_run(self):
        for version in ("one", "seven"):
            path, _ = self.run_version(version, FakeProvider(cost=0.02))
            self.assertEqual(self.store.run(path.removeprefix("/runs/")).status, "Complete")

    def test_a_saved_run_enters_as_the_version_its_calls_show(self):
        self.assertEqual(self.store.run(add_example(self.store, ONE_RUN)).version, "one")
        saved = json.loads(Path(ONE_RUN).read_text(encoding="utf-8"))
        for call in saved["calls"]:
            call["model"] = SEVEN[call["role_id"]]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "seven.json"
            path.write_text(json.dumps(saved), encoding="utf-8")
            self.assertEqual(self.store.run(add_example(self.store, path)).version, "seven")
        home = self.visitor.get("/").text
        self.assertIn("Version 1", home)
        self.assertIn("Version 2", home)

    def test_a_run_that_is_neither_version_cannot_be_an_example(self):
        with self.assertRaisesRegex(SystemExit, "neither version"):
            add_example(self.store, MIXED_RUN)
        self.assertEqual(self.store.examples(), [])


class TooDear(WebTest):
    settings = replace(WebTest.settings, run_cost_limit=0.0001)

    def test_the_cost_limit_holds_for_seven_models_too(self):
        page = self.visitor.post("/runs", code=CODE, sheet=official_sheet(), version="seven")
        self.tribunal.wait()
        self.assertEqual(self.provider.requests, [])
        self.assertIn("cost limit", self.decide(page.headers["Location"]).text)
