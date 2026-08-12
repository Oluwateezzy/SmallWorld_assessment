import logging
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db.models import Count
from django.utils import timezone
from rewards.models import Reward

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    """Management command to audit and expire stale claimed rewards."""

    help = "Find expired claimed rewards older than 7 days."

    def add_arguments(self, parser):
        """Configure command line arguments."""
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Mark stale rewards as expired and set expires_at timestamp',
        )

    def handle(self, *args, **options):
        """Execute command logic to audit or expire stale rewards."""
        fix = options['fix']
        now = timezone.now()
        cutoff_date = now - timedelta(days=7)

        stale_rewards = Reward.objects.filter(
            status='claimed',
            claimed_at__lt=cutoff_date
        )

        total_found = stale_rewards.count()
        self.stdout.write(f"Found {total_found} stale reward(s).")

        breakdown = stale_rewards.values('reward_type').annotate(count=Count('id'))
        if total_found > 0:
            self.stdout.write("Breakdown by reward type:")
            for entry in breakdown:
                self.stdout.write(f"  - {entry['reward_type']}: {entry['count']}")

        if not fix:
            self.stdout.write("Dry run complete. No database changes were made.")
            return

        stale_list = list(stale_rewards)
        for reward in stale_list:
            logger.info("Expiring reward ID: %s", reward.id)

        updated_count = stale_rewards.update(
            status='expired',
            expires_at=now
        )
        self.stdout.write(self.style.SUCCESS(f"Successfully expired {updated_count} reward(s)."))
