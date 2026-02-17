from decimal import Decimal

from django.contrib.auth.models import User
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import HobbyItem, NotificationPreference, Profile, Transaction, UserWallet


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        NotificationPreference.objects.create(user=instance)
        # Create wallet for new user
        UserWallet.objects.get_or_create(user=instance)


@receiver(pre_save, sender=HobbyItem)
def store_previous_hobby_item_status(sender, instance, **kwargs):
    """Track previous status so rewards only happen on transitions to done."""
    if not instance.pk:
        instance._previous_status = None
        return

    instance._previous_status = (
        HobbyItem.objects.filter(pk=instance.pk).values_list("status", flat=True).first()
    )


@receiver(post_save, sender=HobbyItem)
def award_tokens_on_hobby_completion(sender, instance, created, **kwargs):
    """Award tokens when user completes hobbies (1 token per 3 hobbies)."""
    # Award only when status transitions into done to avoid duplicate rewards.
    previous_status = getattr(instance, "_previous_status", None)
    transitioned_to_done = instance.status == "done" and (created or previous_status != "done")
    if transitioned_to_done:
        user = instance.hobby.user

        # Count user's completed hobby items
        completed_count = HobbyItem.objects.filter(hobby__user=user, status="done").count()

        # Award 1 token per 3 completed hobbies
        # E.g., 3 hobbies = 1 token, 6 hobbies = 2 tokens, 9 hobbies = 3 tokens
        tokens_earned = completed_count // 3

        # Get or create user wallet
        wallet, _ = UserWallet.objects.get_or_create(user=user)

        # Store the previous token count to calculate new tokens earned
        previous_milestone = (completed_count - 1) // 3

        # If tokens_earned is greater than previous milestone, award new tokens
        if tokens_earned > previous_milestone:
            new_tokens = tokens_earned - previous_milestone

            # Award tokens atomically
            from django.db import transaction

            with transaction.atomic():
                wallet.tokens += new_tokens
                wallet.save(update_fields=["tokens"])

                # Create transaction record
                Transaction.objects.create(
                    user=user,
                    transaction_type="EARN",
                    amount=Decimal("0"),
                    tokens_involved=new_tokens,
                    description=f"Completed {completed_count} hobbies - Earned {new_tokens} token(s)",
                )
