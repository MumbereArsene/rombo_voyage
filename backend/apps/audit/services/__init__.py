from apps.audit.models import AuditLog


def log_action(*, user=None, action, object_type="", object_id="", agency=None, metadata=None, ip_address=None):
    return AuditLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        agency=agency,
        action=action,
        object_type=object_type,
        object_id=str(object_id) if object_id else "",
        metadata=metadata or {},
        ip_address=ip_address,
    )