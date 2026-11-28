from django.core.mail import send_mail

from apps.notifications.models import Notification


def notify_user(*, user, title, body, channel=Notification.Channel.IN_APP, metadata=None):
    notif = Notification.objects.create(
        user=user,
        title=title,
        body=body,
        channel=channel,
        metadata=metadata or {},
    )
    if channel == Notification.Channel.EMAIL and user.email:
        send_mail(title, body, None, [user.email], fail_silently=True)
    # SMS stub: integrate provider later
    return notif