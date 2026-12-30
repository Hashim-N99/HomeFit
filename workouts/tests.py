from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import (
    Category,
    Exercise,
    WorkoutPlan,
    WorkoutDay,
    WorkoutExercise,
)

from .forms import (
    WorkoutPlanForm,
    WorkoutExerciseForm,
    WorkoutExerciseFormSet,
)

User = get_user_model()


class WorkoutManagementTests(TestCase):

    # =====================================
    # TEST DATA
    # =====================================

    @classmethod
    def setUpTestData(cls):

        # Create two test users
        cls.owner = User.objects.create_user(
            username='owner',
            email='owner@example.com',
            password='TestPassword123!'
        )

        cls.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='TestPassword123!'
        )

        # Create exercise category
        cls.category = Category.objects.create(
            name='Chest'
        )

        # Create exercise
        cls.exercise = Exercise.objects.create(
            name='Push-up',
            category=cls.category,
            description='Bodyweight chest exercise.',
            instructions='Lower your body and push back up.',
            muscle_group='Chest, Triceps, Shoulders',
            difficulty='beginner',
            equipment='none'
        )

        # Create private workout
        cls.private_workout = WorkoutPlan.objects.create(
            name='Private Workout',
            description='Personal workout plan.',
            difficulty='beginner',
            duration_weeks=4,
            created_by=cls.owner,
            is_public=False
        )

        # Create public workout
        cls.public_workout = WorkoutPlan.objects.create(
            name='Public Workout',
            description='Public workout plan.',
            difficulty='beginner',
            duration_weeks=4,
            created_by=cls.owner,
            is_public=True
        )

        # Create seven days for both plans
        for workout in [
            cls.private_workout,
            cls.public_workout
        ]:

            for day_number in range(1, 8):

                WorkoutDay.objects.create(
                    workout_plan=workout,
                    day_number=day_number,
                    title=(
                        'Chest Workout'
                        if day_number == 1
                        else 'Rest Day'
                    ),
                    is_rest_day=(day_number != 1)
                )

        cls.private_day = cls.private_workout.days.get(
            day_number=1
        )

        cls.public_day = cls.public_workout.days.get(
            day_number=1
        )

        # Add exercises to both workout plans
        for day in [cls.private_day, cls.public_day]:

            WorkoutExercise.objects.create(
                workout_day=day,
                exercise=cls.exercise,
                sets=3,
                reps=12,
                duration_seconds=0,
                rest_seconds=30,
                order=1
            )

    # =====================================
    # 1. AUTHENTICATION TESTS
    # =====================================

    def test_login_required(self):

        response = self.client.get(
            reverse('workout_list')
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn('next=', response.url)

    # =====================================
    # 2. WORKOUT ACCESS TESTS
    # =====================================

    def test_owner_can_view_private_workout(self):

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse(
                'workout_detail',
                args=[self.private_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_view_private_workout(self):

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                'workout_detail',
                args=[self.private_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_can_view_public_workout(self):

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                'workout_detail',
                args=[self.public_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(response.context['is_owner'])

    def test_private_workout_hidden_from_library(self):

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse('workout_list')
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotContains(
            response,
            self.private_workout.name
        )

        self.assertContains(
            response,
            self.public_workout.name
        )

    # =====================================
    # 3. WORKOUT CREATION TEST
    # =====================================

    def test_create_workout_generates_seven_days(self):

        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('workout_create'),
            {
                'name': 'New Workout',
                'description': 'Testing workout creation.',
                'difficulty': 'beginner',
                'duration_weeks': 4,
            }
        )

        self.assertEqual(response.status_code, 302)

        workout = WorkoutPlan.objects.get(
            name='New Workout'
        )

        self.assertEqual(workout.created_by, self.owner)

        self.assertEqual(workout.days.count(), 7)

        self.assertEqual(
            workout.days.filter(is_rest_day=True).count(),
            7
        )

        self.assertFalse(workout.is_public)

    # =====================================
    # 4. WORKOUT EDITING TESTS
    # =====================================

    def test_owner_can_edit_workout(self):

        self.client.force_login(self.owner)

        response = self.client.post(
            reverse(
                'workout_edit',
                args=[self.private_workout.pk]
            ),
            {
                'name': 'Updated Workout',
                'description': 'Updated description.',
                'difficulty': 'intermediate',
                'duration_weeks': 6,
            }
        )

        self.assertEqual(response.status_code, 302)

        self.private_workout.refresh_from_db()

        self.assertEqual(
            self.private_workout.name,
            'Updated Workout'
        )

        self.assertEqual(
            self.private_workout.duration_weeks,
            6
        )

    def test_other_user_cannot_edit_workouts(self):

        self.client.force_login(self.other_user)

        for workout in [
            self.private_workout,
            self.public_workout
        ]:

            with self.subTest(workout=workout.name):

                original_name = workout.name

                response = self.client.post(
                    reverse(
                        'workout_edit',
                        args=[workout.pk]
                    ),
                    {
                        'name': 'Unauthorized Update',
                        'description': 'Unauthorized change.',
                        'difficulty': 'advanced',
                        'duration_weeks': 10,
                    }
                )

                self.assertEqual(
                    response.status_code,
                    404
                )

                workout.refresh_from_db()

                self.assertEqual(
                    workout.name,
                    original_name
                )

    # =====================================
    # 5. WORKOUT DELETION TESTS
    # =====================================

    def test_other_user_cannot_delete_workouts(self):

        self.client.force_login(self.other_user)

        for workout in [
            self.private_workout,
            self.public_workout
        ]:

            with self.subTest(workout=workout.name):

                response = self.client.post(
                    reverse(
                        'workout_delete',
                        args=[workout.pk]
                    )
                )

                self.assertEqual(
                    response.status_code,
                    404
                )

                self.assertTrue(
                    WorkoutPlan.objects.filter(
                        pk=workout.pk
                    ).exists()
                )

    def test_owner_can_delete_workout(self):

        self.client.force_login(self.owner)

        workout_id = self.private_workout.pk
        day_id = self.private_day.pk

        response = self.client.post(
            reverse(
                'workout_delete',
                args=[workout_id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            WorkoutPlan.objects.filter(
                pk=workout_id
            ).exists()
        )

        self.assertFalse(
            WorkoutDay.objects.filter(
                pk=day_id
            ).exists()
        )

        self.assertFalse(
            WorkoutExercise.objects.filter(
                workout_day_id=day_id
            ).exists()
        )

        # Original library exercise must remain
        self.assertTrue(
            Exercise.objects.filter(
                pk=self.exercise.pk
            ).exists()
        )

    # =====================================
    # 6. WORKOUT DAY PERMISSION TESTS
    # =====================================

    def test_other_user_cannot_edit_workout_day(self):

        self.client.force_login(self.other_user)

        for day in [self.private_day, self.public_day]:

            with self.subTest(day=day.pk):

                original_title = day.title

                response = self.client.post(
                    reverse(
                        'workout_day_edit',
                        args=[day.pk]
                    ),
                    {
                        'title': 'Unauthorized Day',
                    }
                )

                self.assertEqual(
                    response.status_code,
                    404
                )

                day.refresh_from_db()

                self.assertEqual(
                    day.title,
                    original_title
                )

    def test_cannot_convert_training_day_with_exercises(self):

        self.client.force_login(self.owner)

        response = self.client.post(
            reverse(
                'workout_day_edit',
                args=[self.private_day.pk]
            ),
            {
                'title': 'Rest Day',
                'is_rest_day': 'on',
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            'is_rest_day',
            response.context['form'].errors
        )

        self.private_day.refresh_from_db()

        self.assertFalse(self.private_day.is_rest_day)

    # =====================================
    # 7. EXERCISE PERMISSION TEST
    # =====================================

    def test_other_user_cannot_modify_exercises(self):

        self.client.force_login(self.other_user)

        for day in [self.private_day, self.public_day]:

            with self.subTest(day=day.pk):

                item = day.workout_exercises.get()

                response = self.client.post(
                    reverse(
                        'workout_exercises',
                        args=[day.pk]
                    ),
                    {
                        'exercises-TOTAL_FORMS': '1',
                        'exercises-INITIAL_FORMS': '1',
                        'exercises-MIN_NUM_FORMS': '0',
                        'exercises-MAX_NUM_FORMS': '20',

                        'exercises-0-id': item.pk,
                        'exercises-0-exercise': self.exercise.pk,
                        'exercises-0-sets': 10,
                        'exercises-0-reps': 100,
                        'exercises-0-duration_seconds': 0,
                        'exercises-0-rest_seconds': 30,
                        'exercises-0-order': 1,
                    }
                )

                self.assertEqual(
                    response.status_code,
                    404
                )

                item.refresh_from_db()

                self.assertEqual(item.sets, 3)
                self.assertEqual(item.reps, 12)

    # =====================================
    # 8. WORKOUT COPYING TESTS
    # =====================================

    def test_public_workout_can_be_copied(self):

        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse(
                'workout_copy',
                args=[self.public_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 302)

        copied_workout = WorkoutPlan.objects.get(
            created_by=self.other_user,
            name='Public Workout (Copy)'
        )

        self.assertFalse(copied_workout.is_public)

        self.assertEqual(
            copied_workout.days.count(),
            7
        )

        copied_day = copied_workout.days.get(
            day_number=1
        )

        copied_exercise = copied_day.workout_exercises.get()

        self.assertEqual(copied_exercise.reps, 12)
        self.assertEqual(copied_exercise.sets, 3)

        self.assertEqual(
            copied_exercise.exercise,
            self.exercise
        )

        # Verify the copied workout is independent
        copied_exercise.reps = 20
        copied_exercise.save()

        original_exercise = (
            self.public_day.workout_exercises.get()
        )

        self.assertEqual(original_exercise.reps, 12)

        self.assertNotEqual(
            original_exercise.pk,
            copied_exercise.pk
        )

    def test_private_workout_cannot_be_copied(self):

        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse(
                'workout_copy',
                args=[self.private_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertFalse(
            WorkoutPlan.objects.filter(
                created_by=self.other_user
            ).exists()
        )

    def test_copy_requires_post_request(self):

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                'workout_copy',
                args=[self.public_workout.pk]
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertFalse(
            WorkoutPlan.objects.filter(
                created_by=self.other_user
            ).exists()
        )

    # =====================================
    # 9. WORKOUT FORM VALIDATION
    # =====================================

    def test_invalid_workout_duration(self):

        for duration in [0, -1, 53]:

            with self.subTest(duration=duration):

                form = WorkoutPlanForm(
                    data={
                        'name': 'Test Workout',
                        'description': 'Testing duration.',
                        'difficulty': 'beginner',
                        'duration_weeks': duration,
                    }
                )

                self.assertFalse(form.is_valid())

                self.assertIn(
                    'duration_weeks',
                    form.errors
                )

    # =====================================
    # 10. EXERCISE FORM VALIDATION
    # =====================================

    def exercise_form_data(self, **overrides):

        data = {
            'exercise': self.exercise.pk,
            'sets': 3,
            'reps': 12,
            'duration_seconds': 0,
            'rest_seconds': 30,
            'order': 1,
        }

        data.update(overrides)

        return data

    def test_valid_repetition_based_exercise(self):

        form = WorkoutExerciseForm(
            data=self.exercise_form_data()
        )

        self.assertTrue(
            form.is_valid(),
            form.errors
        )

    def test_valid_duration_based_exercise(self):

        form = WorkoutExerciseForm(
            data=self.exercise_form_data(
                reps=0,
                duration_seconds=30
            )
        )

        self.assertTrue(
            form.is_valid(),
            form.errors
        )

    def test_reps_and_duration_cannot_both_be_zero(self):

        form = WorkoutExerciseForm(
            data=self.exercise_form_data(
                reps=0,
                duration_seconds=0
            )
        )

        self.assertFalse(form.is_valid())

        self.assertTrue(form.non_field_errors())

    def test_reps_and_duration_cannot_both_be_positive(self):

        form = WorkoutExerciseForm(
            data=self.exercise_form_data(
                reps=12,
                duration_seconds=30
            )
        )

        self.assertFalse(form.is_valid())

        self.assertTrue(form.non_field_errors())

    def test_negative_exercise_values(self):

        for field in [
            'reps',
            'duration_seconds',
            'rest_seconds'
        ]:

            with self.subTest(field=field):

                form = WorkoutExerciseForm(
                    data=self.exercise_form_data(
                        **{field: -5}
                    )
                )

                self.assertFalse(form.is_valid())

                self.assertIn(field, form.errors)

    def test_invalid_sets_and_order(self):

        for field in ['sets', 'order']:

            with self.subTest(field=field):

                form = WorkoutExerciseForm(
                    data=self.exercise_form_data(
                        **{field: 0}
                    )
                )

                self.assertFalse(form.is_valid())

                self.assertIn(field, form.errors)

    # =====================================
    # 11. FORMSET VALIDATION
    # =====================================

    def test_duplicate_exercise_orders(self):

        existing = (
            self.private_day.workout_exercises.get()
        )

        formset = WorkoutExerciseFormSet(
            instance=self.private_day,
            prefix='exercises',
            data={
                'exercises-TOTAL_FORMS': '2',
                'exercises-INITIAL_FORMS': '1',
                'exercises-MIN_NUM_FORMS': '0',
                'exercises-MAX_NUM_FORMS': '20',

                # Existing exercise
                'exercises-0-id': existing.pk,
                'exercises-0-exercise': self.exercise.pk,
                'exercises-0-sets': 3,
                'exercises-0-reps': 12,
                'exercises-0-duration_seconds': 0,
                'exercises-0-rest_seconds': 30,
                'exercises-0-order': 1,

                # New exercise with duplicate order
                'exercises-1-exercise': self.exercise.pk,
                'exercises-1-sets': 3,
                'exercises-1-reps': 15,
                'exercises-1-duration_seconds': 0,
                'exercises-1-rest_seconds': 30,
                'exercises-1-order': 1,
            }
        )

        self.assertFalse(formset.is_valid())

        self.assertIn(
            'Each exercise must have a unique order.',
            formset.non_form_errors()
        )

    def test_cannot_add_exercise_to_rest_day(self):

        rest_day = self.private_workout.days.get(
            day_number=2
        )

        formset = WorkoutExerciseFormSet(
            instance=rest_day,
            prefix='exercises',
            data={
                'exercises-TOTAL_FORMS': '1',
                'exercises-INITIAL_FORMS': '0',
                'exercises-MIN_NUM_FORMS': '0',
                'exercises-MAX_NUM_FORMS': '20',

                'exercises-0-exercise': self.exercise.pk,
                'exercises-0-sets': 3,
                'exercises-0-reps': 12,
                'exercises-0-duration_seconds': 0,
                'exercises-0-rest_seconds': 30,
                'exercises-0-order': 1,
            }
        )

        self.assertFalse(formset.is_valid())

        self.assertIn(
            'Exercises cannot be added to a rest day.',
            formset.non_form_errors()
        )