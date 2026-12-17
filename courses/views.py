from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from django.shortcuts import render
from rest_framework import generics,status
from rest_framework.permissions import  IsAuthenticated
from rest_framework.filters import SearchFilter
from.models import *
from .serializers import *
from rest_framework.views import APIView
from .services import complete_lesson,calculate_progress
from .permissions import *

class CourseListAPIView(generics.ListAPIView):
    serializer_class=CourseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends=[SearchFilter]
    search_fields=['title','description']
    def get_queryset(self):
        return Course.objects.filter(status='Published')
class CourseDetailAPIView(generics.RetrieveAPIView):
    serializer_class=courseDetailSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Course.objects.filter(status='Published')
class CourseEnrollmentAPIView(APIView):
    permission_classes = [IsLearner]

    def post(self, request, pk):

        course = get_object_or_404(
            Course,
            pk=pk,
            status='Published'
        )

        enrollment, created = Enrollment.objects.get_or_create(
            learner=request.user,
            course=course
        )

        serializer = EnrollmentSerializer(enrollment)

        if created:
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

class LessonCompletionAPIView(APIView):

    permission_classes = [IsLearner]

    def post(self, request, lesson_id):

        lesson = get_object_or_404(
            Lesson,
            pk=lesson_id
        )

        progress, created, certificate = complete_lesson(
            request.user,
            lesson
        )

        response_data = {
            "message": "Lesson completed successfully.",
            "progress": LessonProgressSerializer(progress).data,
            "certificate": (
                CertificateSerializer(certificate).data
                if certificate else None
            )
        }

        if created:
            return Response(
                response_data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            response_data,
            status=status.HTTP_200_OK
        )


class EnrollmentProgressAPIView(APIView):

    permission_classes = [IsLearner]

    def get(self, request, pk):

        enrollment = get_object_or_404(
            Enrollment,
            pk=pk,
            learner=request.user
        )

        progress_data = calculate_progress(enrollment)

        return Response(progress_data, status=status.HTTP_200_OK)

class CertificateDetailAPIView(APIView):

    permission_classes = [IsLearner]

    def get(self, request, reference):

        certificate = get_object_or_404(
            Certificate,
            reference=reference,
            enrollment__learner=request.user
        )

        serializer = CertificateSerializer(certificate)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
class InstructorCourseCreateAPIView(generics.CreateAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsInstructorOrAdmin]

    def perform_create(self, serializer):
        serializer.save(
            instructor=self.request.user,
            status='Draft'
        )
class InstructorCourseManageAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsInstructorOrAdmin]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Course.objects.all()

        return Course.objects.filter(instructor=user)
class InstructorLessonCreateAPIView(generics.CreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsInstructorOrAdmin]

    def perform_create(self, serializer):
        course = get_object_or_404(
            Course,
            pk=self.request.data.get('course')
        )

        if not self.request.user.is_superuser:
            if course.instructor != self.request.user:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied(
                    "You cannot add lessons to another instructor's course."
                )

        serializer.save(course=course)
class InstructorLessonManageAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsInstructorOrAdmin]

    def get_queryset(self):
        user = self.request.user

        if user.is_superuser:
            return Lesson.objects.all()

        return Lesson.objects.filter(course__instructor=user)




