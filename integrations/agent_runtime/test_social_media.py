import tempfile
import unittest
from pathlib import Path

from social_media import (
    ClipJob, ContentRights, MonetizationProgram, SocialAccount,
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



    def test_clip_job_fails_closed_without_rights_or_active_account(self):
        job = ClipJob(
            job_id="clip-blocked",
            account_id="ghostcorp-youtube-main",
            asset_id="asset-unreviewed",
            platform="youtube",
            source_asset_ref="media://ghostcorp/source/asset-unreviewed",
            editorial_brief="Create an original analysis clip",
        )
        queued = self.registry.queue_clip_job(job, actor_id="ghostmedia", now=100)
        self.assertEqual(queued["status"], "blocked_account")
        self.registry.set_account_status("ghostcorp-youtube-main", "active", actor_id="owner")
        second = ClipJob(
            job_id="clip-rights-blocked",
            account_id="ghostcorp-youtube-main",
            asset_id="asset-unreviewed",
            platform="youtube",
            source_asset_ref="media://ghostcorp/source/asset-unreviewed",
            editorial_brief="Create an original analysis clip",
        )
        queued = self.registry.queue_clip_job(second, actor_id="ghostmedia", now=100)
        self.assertEqual(queued["status"], "blocked_rights")
        with self.assertRaises(SocialRegistryError):
            self.registry.approve_clip_job(
                "clip-rights-blocked", "owner", "approval://owner/1", "review://editor/1", now=100
            )

    def test_clip_job_requires_original_contribution_and_owner_approval(self):
        self.registry.set_account_status("ghostcorp-youtube-main", "active", actor_id="owner")
        self.registry.record_content_rights(ContentRights(
            asset_id="asset-no-originality",
            source_url="https://example.com/source",
            rights_basis="licensed",
            status="cleared",
            permitted_platforms=("youtube",),
            rights_holder="Licensor",
            evidence_ref="vault://rights/asset-no-originality",
        ), actor_id="owner")
        job = ClipJob(
            job_id="clip-no-originality",
            account_id="ghostcorp-youtube-main",
            asset_id="asset-no-originality",
            platform="youtube",
            source_asset_ref="media://ghostcorp/source/asset-no-originality",
            editorial_brief="Add a new story and critique",
        )
        queued = self.registry.queue_clip_job(job, actor_id="ghostmedia", now=100)
        self.assertEqual(queued["status"], "blocked_originality")
        with self.assertRaises(SocialRegistryError):
            self.registry.approve_clip_job(
                job.job_id, "owner", "approval://owner/2", "review://editor/2", now=100
            )

    def test_clip_job_requires_approval_and_records_provider_confirmed_publication(self):
        self.registry.set_account_status("ghostcorp-youtube-main", "active", actor_id="owner")
        self.registry.record_content_rights(ContentRights(
            asset_id="asset-approved",
            source_url="https://example.com/source",
            rights_basis="creator_permission",
            status="cleared",
            permitted_platforms=("youtube",),
            rights_holder="Original creator",
            evidence_ref="vault://rights/asset-approved",
            original_contribution="Original reporting, commentary, and analysis created by GhostCorp.",
        ), actor_id="owner")
        job = ClipJob(
            job_id="clip-approved",
            account_id="ghostcorp-youtube-main",
            asset_id="asset-approved",
            platform="youtube",
            source_asset_ref="media://ghostcorp/source/asset-approved",
            editorial_brief="Produce a commentary clip with original narration",
        )
        queued = self.registry.queue_clip_job(job, actor_id="ghostmedia", now=100)
        self.assertEqual(queued["status"], "awaiting_owner_approval")
        with self.assertRaises(SocialRegistryError):
            self.registry.approve_clip_job(
                job.job_id, "owner", "approval://owner/api_key=not-a-secret-store", "review://editor/3", now=100
            )
        approved = self.registry.approve_clip_job(
            job.job_id, "owner", "approval://owner/3", "review://editor/3", now=100
        )
        self.assertEqual(approved["status"], "approved")
        exported = self.registry.record_clip_export(
            job.job_id, "media://ghostcorp/exports/clip-approved", "ghostmedia", now=100
        )
        self.assertEqual(exported["status"], "exported")
        published = self.registry.record_clip_publication(
            job.job_id, "yt-post-123", "https://youtube.com/watch?v=example",
            "provider://youtube/yt-post-123", "youtube-adapter", now=100
        )
        self.assertEqual(published["status"], "published")
        self.assertEqual(published["provider_post_id"], "yt-post-123")

    def test_clip_job_rechecks_expiring_rights_before_export(self):
        self.registry.set_account_status("ghostcorp-youtube-main", "active", actor_id="owner")
        self.registry.record_content_rights(ContentRights(
            asset_id="asset-expiring",
            source_url="https://example.com/source",
            rights_basis="licensed",
            status="cleared",
            permitted_platforms=("youtube",),
            rights_holder="Licensor",
            evidence_ref="vault://rights/asset-expiring",
            expires_at=200,
            original_contribution="Original GhostCorp commentary and educational analysis.",
        ), actor_id="owner")
        job = ClipJob(
            job_id="clip-expiring",
            account_id="ghostcorp-youtube-main",
            asset_id="asset-expiring",
            platform="youtube",
            source_asset_ref="media://ghostcorp/source/asset-expiring",
            editorial_brief="Produce an educational analysis clip",
        )
        self.registry.queue_clip_job(job, actor_id="ghostmedia", now=100)
        self.registry.approve_clip_job(
            job.job_id, "owner", "approval://owner/4", "review://editor/4", now=100
        )
        with self.assertRaises(SocialRegistryError):
            self.registry.record_clip_export(
                job.job_id, "media://ghostcorp/exports/clip-expiring", "ghostmedia", now=250
            )

    def test_clip_job_rejects_raw_file_urls_and_mismatched_platforms(self):
        self.registry.set_account_status("ghostcorp-youtube-main", "active", actor_id="owner")
        with self.assertRaises(SocialRegistryError):
            self.registry.queue_clip_job(ClipJob(
                job_id="clip-bad-ref", account_id="ghostcorp-youtube-main",
                asset_id="asset-1", platform="youtube",
                source_asset_ref="https://example.com/video.mp4",
                editorial_brief="Original commentary",
            ), actor_id="ghostmedia")
        with self.assertRaises(SocialRegistryError):
            self.registry.queue_clip_job(ClipJob(
                job_id="clip-wrong-platform", account_id="ghostcorp-youtube-main",
                asset_id="asset-1", platform="instagram",
                source_asset_ref="media://ghostcorp/source/asset-1",
                editorial_brief="Original commentary",
            ), actor_id="ghostmedia")

    def test_registry_changes_are_audited(self):
        self.assertTrue(any(
            event["event_type"] == "social_account_registered"
            for event in self.registry.events()
        ))


if __name__ == "__main__":
    unittest.main()
