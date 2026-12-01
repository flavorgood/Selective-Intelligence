import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from product_experience_gate import check


def sample():
    mobile = dict(viewport_width=390, viewport_height=740, document_width=390,
                  document_height=740, actual_host=True, primary_visible=True,
                  required_content_not_clipped=True, expand_collapse_verified=True)
    desktop = dict(mobile, viewport_width=1366, document_width=1366, viewport_height=768, document_height=768)
    return dict(surface="pull-party/guest-first-run", revision="fixture", host="fixture",
                observed_at="fixture", onboarding_required=True, views={"mobile": mobile, "desktop": desktop},
                onboarding=dict(value_ms=2200, signup_visible_ms=4200, signup_completed_ms=33000,
                                facebook_claim_ready_ms=35000, ready_ms=39000, cold_navigation=True,
                                value_before_account=True, actions_before_value=0,
                                first_required_action="claim_free_card"))


class ProductExperienceGateTests(unittest.TestCase):
    def test_eligible_fast_path(self):
        self.assertEqual(check(sample()), [])

    def test_shelf_overflow_and_host_placeholder(self):
        rec = sample()
        rec["views"]["mobile"].update(document_height=18695, actual_host=False)
        self.assertEqual(len(check(rec)), 2)

    def test_hidden_clipped_primary(self):
        rec = sample()
        rec["views"]["mobile"].update(primary_visible=False, required_content_not_clipped=False)
        self.assertEqual(len(check(rec)), 2)

    def test_missing_and_late_milestones_fail(self):
        rec = sample()
        rec["onboarding"].update(signup_visible_ms=30000, ready_ms=60000, actions_before_value=1)
        del rec["onboarding"]["facebook_claim_ready_ms"]
        self.assertEqual(len(check(rec)), 4)

    def test_product_specific_gate_does_not_impose_facebook(self):
        rec = sample()
        rec["surface"] = "other-product/first-run"
        rec["onboarding"].update(signup_target_ms=10000, ready_target_ms=50000)
        del rec["onboarding"]["facebook_claim_ready_ms"]
        self.assertEqual(check(rec), [])

    def test_facebook_before_account_completion_is_not_a_pass(self):
        rec = sample()
        rec["onboarding"]["facebook_claim_ready_ms"] = 12000
        self.assertEqual(len(check(rec)), 1)

    def test_content_routes_do_not_invent_signup_but_first_run_cannot_opt_out(self):
        rec = sample()
        rec["onboarding_required"] = False
        del rec["onboarding"]
        self.assertEqual(len(check(rec)), 2)
        rec["surface"] = "some-product/help"
        self.assertEqual(check(rec), [])
        del rec["onboarding_required"]
        self.assertIn("Route onboarding scope missing or invalid", check(rec))

    def test_falsehood_or_missing_is_not_a_pass(self):
        rec = sample()
        rec["views"]["mobile"]["actual_host"] = "true"
        rec["onboarding"]["signup_visible_ms"] = True
        self.assertEqual(len(check(rec)), 2)


if __name__ == "__main__":
    unittest.main()
