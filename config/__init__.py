"""Loads Celery app when Django starts so workers share the same instance"""
from .celery import app as celery_app

__all__ = ("celery_app",)
