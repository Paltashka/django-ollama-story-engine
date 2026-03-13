"""Story and Chapter models for interactive branching fiction"""
from django.contrib.auth.models import User
from django.db import models


class Story(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stories")
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Story"
        verbose_name_plural = "Stories"

    def __str__(self):
        return self.title


class Chapter(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DONE = "done", "Done"
        FAILED = "failed", "Failed"

    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="chapters")
    chapter_number = models.PositiveIntegerField()
    content = models.TextField(blank=True)
    choices = models.JSONField(default=list, blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    class Meta:
        ordering = ["story", "chapter_number"]
        unique_together = ["story", "chapter_number"]
        verbose_name = "Chapter"
        verbose_name_plural = "Chapters"

    def __str__(self):
        return f"{self.story.title} — Chapter {self.chapter_number}"
