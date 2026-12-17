
from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import Enrollment, LessonProgress, Certificate, Lesson


@transaction.atomic
def complete_lesson(user, lesson):

    
    enrollment = Enrollment.objects.filter(
        learner=user,
        course=lesson.course
    ).first()

    if not enrollment:
        raise PermissionDenied(
            "You must enroll in this course first."
        )

    # Find all earlier required lessons
    previous_required_lessons = Lesson.objects.filter(
        course=lesson.course,
        sequence__lt=lesson.sequence,
        is_required=True
    )

    # Count how many earlier required lessons are completed
    completed_previous = LessonProgress.objects.filter(
        enrollment=enrollment,
        lesson__in=previous_required_lessons
    ).count()

    if completed_previous != previous_required_lessons.count():
        raise ValidationError(
            "Complete all earlier required lessons first."
        )

    # Mark the current lesson as completed
    progress, created = LessonProgress.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )

    # Check whether all required lessons are completed
    required_lessons_count = Lesson.objects.filter(
        course=lesson.course,
        is_required=True
    ).count()

    completed_required_count = LessonProgress.objects.filter(
        enrollment=enrollment,
        lesson__course=lesson.course,
        lesson__is_required=True
    ).count()

    certificate = None

    if completed_required_count == required_lessons_count:
        certificate, _ = Certificate.objects.get_or_create(
            enrollment=enrollment
        )

    return progress, created, certificate

def calculate_progress(enrollment):

    total_required_lessons = Lesson.objects.filter(
        course=enrollment.course,
        is_required=True
    ).count()

    completed_required_lessons = LessonProgress.objects.filter(
        enrollment=enrollment,
        lesson__course=enrollment.course,
        lesson__is_required=True
    ).count()

    if total_required_lessons == 0:
        percentage = 100
    else:
        percentage = (
            completed_required_lessons / total_required_lessons
        ) * 100

    return {
        "total_required_lessons": total_required_lessons,
        "completed_required_lessons": completed_required_lessons,
        "progress_percentage": round(percentage, 2)
    }

