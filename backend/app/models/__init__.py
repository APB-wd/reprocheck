"""ORM 模型包：导入即注册到 Base.metadata。"""

from .audit_record import AuditRecord

__all__ = ["AuditRecord"]
