from datetime import timedelta
from io import StringIO
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rewards.models import Reward

class AuditStaleRewardsTest(TestCase):
    """Test suite for the audit_stale_rewards management command."""

    def setUp(self):
        """Set up test rewards: stale, non-stale, and already expired."""
        now = timezone.now()

        # Stale rewards (claimed > 7 days ago)
        self.r1 = Reward.objects.create(
            status='claimed',
            claimed_at=now - timedelta(days=10),
            reward_type='gift_card'
        )
        self.r2 = Reward.objects.create(
            status='claimed',
            claimed_at=now - timedelta(days=8),
            reward_type='discount_code'
        )
        # Non-stale reward (claimed <= 7 days ago)
        self.r3 = Reward.objects.create(
            status='claimed',
            claimed_at=now - timedelta(days=2),
            reward_type='gift_card'
        )
        # Already expired reward
        self.r4 = Reward.objects.create(
            status='expired',
            claimed_at=now - timedelta(days=15),
            reward_type='gift_card'
        )

    def test_dry_run_does_not_modify_db(self):
        """Verify dry run outputs summary without modifying database rows."""
        out = StringIO()
        call_command('audit_stale_rewards', stdout=out)

        output = out.getvalue()
        self.assertIn("Found 2 stale reward(s)", output)
        self.assertIn("gift_card: 1", output)
        self.assertIn("discount_code: 1", output)
        self.assertIn("Dry run complete", output)

        self.r1.refresh_from_db()
        self.r2.refresh_from_db()
        self.assertEqual(self.r1.status, 'claimed')
        self.assertIsNone(self.r1.expires_at)
        self.assertEqual(self.r2.status, 'claimed')
        self.assertIsNone(self.r2.expires_at)

    def test_fix_flag_expires_rewards_and_logs(self):
        """Verify --fix flag updates stale reward status, expires_at, and logs IDs."""
        out = StringIO()
        with self.assertLogs('rewards.management.commands.audit_stale_rewards', level='INFO') as cm:
            call_command('audit_stale_rewards', '--fix', stdout=out)

        output = out.getvalue()
        self.assertIn("Successfully expired 2 reward(s)", output)

        self.r1.refresh_from_db()
        self.r2.refresh_from_db()
        self.r3.refresh_from_db()

        self.assertEqual(self.r1.status, 'expired')
        self.assertIsNotNone(self.r1.expires_at)

        self.assertEqual(self.r2.status, 'expired')
        self.assertIsNotNone(self.r2.expires_at)

        self.assertEqual(self.r3.status, 'claimed')
        self.assertIsNone(self.r3.expires_at)

        self.assertTrue(any(str(self.r1.id) in log for log in cm.output))
        self.assertTrue(any(str(self.r2.id) in log for log in cm.output))
