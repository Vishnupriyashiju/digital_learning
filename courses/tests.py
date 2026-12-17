from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient
from courses.models import *
from rest_framework import status


class EnrollmentTestCase(TestCase):

    def setUp(self):
        self.learner_group = Group.objects.create(name='Learner')

        self.learner = User.objects.create_user(
            username='testlearner',
            password='test123'
        )
        self.learner.groups.add(self.learner_group)

        self.instructor = User.objects.create_user(
            username='testinstructor',
            password='test123'
        )

        self.course = Course.objects.create(
            title='Python Testing',
            description='Learn Python',
            instructor=self.instructor,
            status='Published'
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.learner)

    def test_learner_can_enroll(self):
        response = self.client.post(
            f'/api/courses/{self.course.id}/enroll/'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Enrollment.objects.count(), 1)

    def test_duplicate_enrollment(self):
        self.client.post(
            f'/api/courses/{self.course.id}/enroll/'
        )

        response = self.client.post(
            f'/api/courses/{self.course.id}/enroll/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Enrollment.objects.count(), 1)

class LessonCompletionTestCase(TestCase):

    def setUp(self):
        self.learner_group = Group.objects.create(name='Learner')

        self.learner = User.objects.create_user(
            username='lessonlearner',
            password='test123'
        )
        self.learner.groups.add(self.learner_group)

        self.instructor = User.objects.create_user(
            username='lessoninstructor',
            password='test123'
        )

        self.course = Course.objects.create(
            title='Django Course',
            description='Learn Django',
            instructor=self.instructor,
            status='Published'
        )

        self.lesson1 = Lesson.objects.create(
            course=self.course,
            title='Introduction',
            content='Introduction to Django',
            sequence=1,
            is_required=True
        )

        self.lesson2 = Lesson.objects.create(
            course=self.course,
            title='Models',
            content='Django models',
            sequence=2,
            is_required=True
        )

        self.enrollment = Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.learner)

    def test_complete_first_lesson(self):
        response = self.client.post(
            f'/api/lessons/{self.lesson1.id}/complete/'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(LessonProgress.objects.count(), 1)

    def test_cannot_skip_previous_required_lesson(self):
        response = self.client.post(
            f'/api/lessons/{self.lesson2.id}/complete/'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(LessonProgress.objects.count(), 0)

    def test_certificate_created_after_all_required_lessons(self):
        self.client.post(
            f'/api/lessons/{self.lesson1.id}/complete/'
        )

        response = self.client.post(
            f'/api/lessons/{self.lesson2.id}/complete/'
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Certificate.objects.count(), 1)

    def test_repeated_completion_does_not_create_duplicate_certificate(self):
        self.client.post(
            f'/api/lessons/{self.lesson1.id}/complete/'
        )

        self.client.post(
            f'/api/lessons/{self.lesson2.id}/complete/'
        )

        response = self.client.post(
            f'/api/lessons/{self.lesson2.id}/complete/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Certificate.objects.count(), 1)
        self.assertEqual(LessonProgress.objects.count(), 2)
class ProgressTestCase(TestCase):

    def setUp(self):
        self.group = Group.objects.create(name='Learner')

        self.learner = User.objects.create_user(
            username='progresslearner',
            password='test123'
        )
        self.learner.groups.add(self.group)

        self.instructor = User.objects.create_user(
            username='progressinstructor',
            password='test123'
        )

        self.course = Course.objects.create(
            title='Python Progress',
            description='Progress testing',
            instructor=self.instructor,
            status='Published'
        )

        self.lesson1 = Lesson.objects.create(
            course=self.course,
            title='Python Basics',
            content='Basics',
            sequence=1,
            is_required=True
        )

        self.lesson2 = Lesson.objects.create(
            course=self.course,
            title='Python Advanced',
            content='Advanced',
            sequence=2,
            is_required=True
        )

        self.lesson3 = Lesson.objects.create(
            course=self.course,
            title='Extra Practice',
            content='Practice',
            sequence=3,
            is_required=False
        )

        self.enrollment = Enrollment.objects.create(
            learner=self.learner,
            course=self.course
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.learner)

    def test_progress_percentage(self):
        LessonProgress.objects.create(
            enrollment=self.enrollment,
            lesson=self.lesson1
        )

        response = self.client.get(
            f'/api/enrollments/{self.enrollment.id}/progress/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['total_required_lessons'], 2)
        self.assertEqual(response.data['completed_required_lessons'], 1)
        self.assertEqual(response.data['progress_percentage'], 50.0)

    def test_optional_lesson_not_counted_in_progress(self):
        LessonProgress.objects.create(
            enrollment=self.enrollment,
            lesson=self.lesson3
        )

        response = self.client.get(
            f'/api/enrollments/{self.enrollment.id}/progress/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['completed_required_lessons'], 0)
        self.assertEqual(response.data['progress_percentage'], 0.0)
class InstructorPermissionTestCase(TestCase):

    def setUp(self):
        self.instructor_group = Group.objects.create(name='Instructor')
        self.learner_group = Group.objects.create(name='Learner')

        self.instructor1 = User.objects.create_user(
            username='instructor1',
            password='test123'
        )
        self.instructor1.groups.add(self.instructor_group)

        self.instructor2 = User.objects.create_user(
            username='instructor2',
            password='test123'
        )
        self.instructor2.groups.add(self.instructor_group)

        self.learner = User.objects.create_user(
            username='learner1',
            password='test123'
        )
        self.learner.groups.add(self.learner_group)

        self.course = Course.objects.create(
            title='Instructor Course',
            description='Testing ownership',
            instructor=self.instructor1,
            status='Draft'
        )

        self.client = APIClient()

    def test_instructor_can_access_own_course(self):
        self.client.force_authenticate(user=self.instructor1)

        response = self.client.get(
            f'/api/instructor/courses/{self.course.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_instructor_cannot_access_another_instructors_course(self):
        self.client.force_authenticate(user=self.instructor2)

        response = self.client.get(
            f'/api/instructor/courses/{self.course.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_learner_cannot_create_course(self):
        self.client.force_authenticate(user=self.learner)

        response = self.client.post(
            '/api/instructor/courses/',
            {
                'title': 'Unauthorized Course',
                'description': 'Testing permissions'
            }
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_create_course(self):
        response = self.client.post(
            '/api/instructor/courses/',
            {
                'title': 'Unauthorized Course',
                'description': 'Testing permissions'
            }
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

   