import tempfile
import unittest
from pathlib import Path

from social_media import (
    ContentRights, MonetizationProgram, SocialAccount,
    SocialMediaRegistry, SocialRegistryError,
)


class SocialMediaRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.temp.name) / "social.sqlite3")
        self.registry = SocialMediaRegistry(self.db)
        self.registry.create_account(SocialAccount(
            account_id="ghostcorp-youtube-main",
            platform="youtube",
            handle="@GhostCorp",
            owner_entity="GhostCorp",
            operator_agent_id="ghostmedia",
            status="prepared",
            credentials_ref="vault://ghostcorp/social/youtube/main",
        ), actor_id="jarvis")

    def tearDown(self):
        self.registry.close()
        self.temp.cleanup()

    def test_account_inventory_keeps_owner_and_ai_operator_separate(self):
        account = self.registry.account("ghostcorp-youtube-main")
        self.assertEqual(account["owner_entity"], "GhostCorp")
        self.assertEqual(account["operator_agent_id"], "ghostmedia")
        self.assertEqual(account["status"], "prepared")
        self.assertEqual(len(self.registry.accounts()), 1)

    def test_duplicate_platform_handle_is_rejected(self):
        with self.assertRaises(Exception):
            self.registry.create_account(SocialAccount(
                account_id="duplicate",
                platform="youtube",
                handle="@GhostCorp",
                owner_entity="GhostCorp",
                operator_agent_id="ghostmedia",
            ), actor_id="jarvis")

    def test_raw_credentials_are_never_accepted(self):
        with self.assertRaises(SocialRegistryError):
            self.registry.create_account(SocialAccount(
                account_id="bad-account",
                platform="tiktok",
                handle="@GhostCorp",
                owner_entity="GhostCorp",
                operator_agent_id="ghostmedia",
                credentials_ref="my-secret-token=abc123",
            ), actor_id="jarvis")

    def test_unknown_monetization_status_is_not_assumed_eligible(self):
        program = self.registry.record_program(MonetizationProgram(
            program_id="youtube-ypp",
            account_id="ghostcorp-youtube-main",
            name="YouTube Partner Program",
            revenue_type="ads_and_premium",
        ), actor_id="ghostmedia")
        self.assertEqual(program["status"], "unknown")

    def test_verified_monetization_status_requires_a_source_and_timestamp(self):
        with self.assertRaises(SocialRegistryError):
            self.registry.record_program(MonetizationProgram(
                program_id="youtube-ypp",
                account_id="ghostcorp-youtube-main",
                name="YouTube Partner Program",
                revenue_type="ads_and_premium",
                status="eligible",
            ), actor_id="ghostmedia")

    def test_program_can_be_updated_with_sourced_status(self):
        program = self.registry.record_program(MonetizationProgram(
            program_id="youtube-ypp",
            account_id="ghostcorp-youtube-main",
            name="YouTube Partner Program",
            revenue_type="ads_and_premium",
            status="eligible",
            source_url="https://support.google.com/youtube/answer/72851",
            checked_at=1_800_000_000,
        ), actor_id="ghostmedia")
        self.assertEqual(program["status"], "eligible")
        self.assertTrue(program["source_url"].startswith("https://"))

    def test_content_cannot_publish_without_cleared_rights(self):
        self.registry.record_content_rights(ContentRights(
            asset_id="clip-1",
            source_url="https://example.com/video",
            rights_basis="creator_permission",
            status="pending",
            permitted_platforms=("youtube",),
            rights_holder="Original creator",
        ), actor_id="ghostmedia")
        self.assertFalse(self.registry.can_publish("clip-1", "youtube"))

    def test_cleared_rights_are_platform_scoped_and_expire(self):
        self.registry.record_content_rights(ContentRights(
            asset_id="clip-2",
            source_url="https://example.com/video",
            rights_basis="licensed",
            status="cleared",
            permitted_platforms=("youtube", "instagram"),
            rights_holder="Licensor",
            evidence_ref="vault://rights/clip-2/license",
            expires_at=2_000_000_000,
            original_contribution="Original analysis and narration",
        ), actor_id="ghostmedia")
        self.assertTrue(self.registry.can_publish("clip-2", "youtube", now=1_900_000_000))
        self.assertTrue(self.registry.can_publish("clip-2", "instagram", now=1_900_000_000))
        self.assertFalse(self.registry.can_publish("clip-2", "tiktok", now=1_900_000_000))
        self.assertFalse(self.registry.can_publish("clip-2", "youtube", now=2_100_000_000))

    def test_registry_changes_are_audited(self):
        self.assertTrue(any(
            event["event_type"] == "social_account_registered"
            for event in self.registry.events()
        ))


if __name__ == "__main__":
    unittest.main()
