from rest_framework import serializers
from .models import Course,Lesson,Enrollment,LessonProgress,Certificate
class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model=Course
        fields=[
            'id',
            'title',
            'description',
            'instructor',
            'status',
            'created_at'
        ]
        read_only_fields=['id','instructor','created_at']
class LessonSerializer(serializers.ModelSerializer):

    class Meta:
        model = Lesson
        fields = [
            'id',
            'course',
            'title',
            'content',
            'sequence',
            'is_required'
        ]

    def validate_course(self, value):
        user = self.context['request'].user

        if not user.is_superuser and value.instructor != user:
            raise serializers.ValidationError(
                "You cannot manage lessons in another instructor's course."
            )

        return value
class EnrollmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Enrollment
        fields = [
            'id',
            'learner',
            'course',
            'enrolled_at'
        ]
        read_only_fields = ['id', 'learner', 'enrolled_at']
class LessonProgressSerializer(serializers.ModelSerializer):

    class Meta:
        model = LessonProgress
        fields = [
            'id',
            'enrollment',
            'lesson',
            'completed_at'
        ]
        read_only_fields = ['id', 'enrollment', 'completed_at']
class CertificateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Certificate
        fields = [
            'reference',
            'issued_at'
        ]
        read_only_fields = ['reference', 'issued_at']
class courseDetailSerializer(serializers.ModelSerializer):
    lessons=LessonSerializer(many=True,read_only=True)
    class Meta:
        model=Course
        fields=[
            'id',
            'title',
            'description',
            'instructor',
            'status',
            'created_at',
            'lessons'
        ] 
