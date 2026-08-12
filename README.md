# Assessment - Django Management Command and Theory Solutions

This repository contains the practical solution for Question 8 (Django management command `audit_stale_rewards`) as well as references to the theoretical and written answers for Questions 1 through 7.

## Theory & Written Answers

The written responses and explanations for the theoretical assessment questions (Questions 1 through 7) are located in the `theory/` directory.

## Question 8 Overview (audit_stale_rewards)

The `audit_stale_rewards` management command audits rewards that were claimed more than 7 days ago and performs the following:
1. Queries all `Reward` records where `status='claimed'` and `claimed_at` is older than 7 days.
2. Prints a summary count of stale rewards, broken down by `reward_type`.
3. Accepts a `--fix` flag to mark stale rewards as `expired` and set the `expires_at` timestamp.
4. Performs a completely safe dry run by default when `--fix` is omitted (no database changes).
5. Logs each expired reward ID at `INFO` level using Python's `logging` module.

## Setup Instructions

1. Activate your Python virtual environment:
   ```bash
   source venv/bin/activate
   ```

2. Install dependencies (Django):
   ```bash
   pip install django
   ```

3. Apply database migrations:
   ```bash
   python manage.py migrate
   ```

## Running Automated Tests

Automated tests are located in `rewards/tests.py` and verify dry-run safety, the `--fix` flag, database updates, and logger execution.

Run the test suite with:
```bash
python manage.py test rewards
```

## Manual Verification

### 1. Seed Test Data

Open the Django interactive shell:
```bash
python manage.py shell
```

Paste the following script to create test records:
```python
from datetime import timedelta
from django.utils import timezone
from rewards.models import Reward

now = timezone.now()

# Stale reward (claimed 10 days ago)
Reward.objects.create(status='claimed', claimed_at=now - timedelta(days=10), reward_type='gift_card')

# Stale reward (claimed 8 days ago)
Reward.objects.create(status='claimed', claimed_at=now - timedelta(days=8), reward_type='discount_code')

# Active reward (claimed 2 days ago)
Reward.objects.create(status='claimed', claimed_at=now - timedelta(days=2), reward_type='gift_card')

# Already expired reward
Reward.objects.create(status='expired', claimed_at=now - timedelta(days=15), reward_type='gift_card')

exit()
```

### 2. Test Dry Run Mode

Execute the command without `--fix`:
```bash
python manage.py audit_stale_rewards
```

Expected Output:
```text
Found 2 stale reward(s).
Breakdown by reward type:
  - gift_card: 1
  - discount_code: 1
Dry run complete. No database changes were made.
```

### 3. Test Fix Mode

Execute the command with `--fix`:
```bash
python manage.py audit_stale_rewards --fix
```

Expected Output:
```text
Found 2 stale reward(s).
Breakdown by reward type:
  - gift_card: 1
  - discount_code: 1
Successfully expired 2 reward(s).
```

### 4. Verify Database State

Open the Django shell:
```bash
python manage.py shell
```

Inspect all reward records:
```python
from rewards.models import Reward

for r in Reward.objects.all():
    print(r.id, r.reward_type, r.status, r.expires_at)

exit()
```

Running `python manage.py audit_stale_rewards` again will confirm 0 stale rewards remaining.
