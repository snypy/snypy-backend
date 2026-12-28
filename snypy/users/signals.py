from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import Group
from django.template.loader import render_to_string
from drf_multitokenauth.models import MultiToken
from django_rest_passwordreset.signals import reset_password_token_created

User = get_user_model()


@receiver(post_save, sender=User)
def add_user_to_default_groups(sender, instance, created, **kwargs):
    if created:
        groups = Group.objects.filter(name__in=settings.REGISTRATION_DEFAULT_GROUPS)
        instance.groups.add(*groups)


@receiver(reset_password_token_created)
def password_reset_token_created(sender, instance, reset_password_token, *args, **kwargs):
    """
    Handles password reset tokens
    When a token is created, an e-mail needs to be sent to the user
    :param sender: View Class that sent the signal
    :param instance: View Instance that sent the signal
    :param reset_password_token: Token Model Object
    :param args:
    :param kwargs:
    :return:
    """
    # send an e-mail to the user
    context = {
        "current_user": reset_password_token.user,
        "username": reset_password_token.user.username,
        "email": reset_password_token.user.email,
        "reset_password_url": settings.RESET_PASSWORD_VERIFICATION_URL.format(token=reset_password_token.key),
    }

    msg = EmailMultiAlternatives(
        # title:
        "Password reset for your SnyPy account",
        # message:
        render_to_string("email/reset_password/body.txt", context),
        # from:
        settings.DEFAULT_FROM_EMAIL,
        # to:
        [reset_password_token.user.email],
    )

    email_html_message = render_to_string("email/reset_password/body.html", context)
    msg.attach_alternative(email_html_message, "text/html")

    msg.send()


@receiver(pre_save, sender=MultiToken)
def truncate_token_fields(sender, instance, **kwargs):
    """
    The client sends these values, and PostgreSQL rejects the login if they are too long
    """
    for name in ("user_agent", "name"):
        setattr(instance, name, getattr(instance, name)[: MultiToken._meta.get_field(name).max_length])
