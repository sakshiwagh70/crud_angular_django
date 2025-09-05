# students/views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from datetime import datetime
from django.db import transaction
from .models import Student, Subject

@method_decorator(csrf_exempt, name='dispatch')
class StudentViewSet(viewsets.ViewSet):

    def list(self, request):
        students = Student.objects.all()
        data = [
            {
                'id': s.id,
                'name': s.name,
                'city': s.city,
                'address': s.address,
                'birthDate': s.birth_date.strftime('%Y-%m-%d'),
                'isActive': s.is_active,
                'subjects': [
                    {
                        'id': sub.id,
                        'name': sub.name,
                        'marks': sub.marks,
                        'outOf': sub.out_of,
                        'percentage': sub.percentage,
                    } for sub in s.subjects.all()
                ]
            } for s in students
        ]
        return Response(data, status=status.HTTP_200_OK)

    def create(self, request):
        data = request.data
        try:
            with transaction.atomic():  # Atomic block

                # 1️⃣ Create Student
                birth_date = datetime.strptime(data.get('birthDate'), "%Y-%m-%d").date()
                student = Student.objects.create(
                    name=data.get('name'),
                    city=data.get('city'),
                    address=data.get('address'),
                    birth_date=birth_date,
                    is_active=data.get('isActive', True),
                )

                # 2️⃣ Handle subjects
                subjects_data = data.get('subjects', [])
                subject_objs = []

                for sub in subjects_data:
                    # Validate subject name
                    if not sub.get('name'):
                        raise ValueError("Subject name is required")

                    # Validate marks and outOf
                    if sub.get('marks') in [None, ""] or sub.get('outOf') in [None, ""]:
                        raise ValueError(f"Marks and OutOf are required for subject '{sub.get('name')}'")

                    try:
                        marks = float(sub.get('marks'))
                        out_of = float(sub.get('outOf'))
                    except ValueError:
                        raise ValueError(f"Marks and OutOf must be numeric for subject '{sub.get('name')}'")

                    if out_of <= 0:
                        raise ValueError(f"OutOf must be greater than 0 for subject '{sub.get('name')}'")

                    percentage = round((marks / out_of) * 100, 2)

                    subject_objs.append(Subject(
                        student=student,
                        name=sub.get('name'),
                        marks=marks,
                        out_of=out_of,
                        percentage=percentage
                    ))

                if subject_objs:
                    Subject.objects.bulk_create(subject_objs)

                # 3️⃣ Return created student with subjects
                subjects = [
                    {
                        'id': sub.id,
                        'name': sub.name,
                        'marks': sub.marks,
                        'outOf': sub.out_of,
                        'percentage': sub.percentage
                    } for sub in student.subjects.all()
                ]

            return Response({
                'id': student.id,
                'name': student.name,
                'city': student.city,
                'address': student.address,
                'birthDate': student.birth_date.strftime('%Y-%m-%d'),
                'isActive': student.is_active,
                'subjects': subjects
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, pk=None):
        student = get_object_or_404(Student, pk=pk)
        subjects = [
            {
                'id': sub.id,
                'name': sub.name,
                'marks': sub.marks,
                'outOf': sub.out_of,
                'percentage': sub.percentage
            } for sub in student.subjects.all()
        ]
        return Response({
            'id': student.id,
            'name': student.name,
            'city': student.city,
            'address': student.address,
            'birthDate': student.birth_date.strftime('%Y-%m-%d'),
            'isActive': student.is_active,
            'subjects': subjects
        }, status=status.HTTP_200_OK)

    def update(self, request, pk=None):
        data = request.data
        try:
            with transaction.atomic():  # Atomic block

                student = get_object_or_404(Student, pk=pk)

                # 1️⃣ Update student fields
                student.name = data.get('name', student.name)
                student.city = data.get('city', student.city)
                student.address = data.get('address', student.address)
                if 'birthDate' in data:
                    student.birth_date = datetime.strptime(data.get('birthDate'), "%Y-%m-%d").date()
                student.is_active = data.get('isActive', student.is_active)
                student.save()

                # 2️⃣ Handle subjects
                subjects_data = data.get('subjects', [])
                new_subjects = []

                # Sync: delete removed subjects
                existing_subject_ids = set(student.subjects.values_list('id', flat=True))
                incoming_subject_ids = set([sub.get('id') for sub in subjects_data if sub.get('id')])
                subjects_to_delete = existing_subject_ids - incoming_subject_ids
                if subjects_to_delete:
                    Subject.objects.filter(id__in=subjects_to_delete, student=student).delete()

                for sub_data in subjects_data:
                    # Validate subject name
                    if not sub_data.get('name'):
                        raise ValueError("Subject name is required")

                    # Validate marks and outOf
                    if sub_data.get('marks') in [None, ""] or sub_data.get('outOf') in [None, ""]:
                        raise ValueError(f"Marks and OutOf are required for subject '{sub_data.get('name')}'")

                    try:
                        marks = float(sub_data.get('marks'))
                        out_of = float(sub_data.get('outOf'))
                    except ValueError:
                        raise ValueError(f"Marks and OutOf must be numeric for subject '{sub_data.get('name')}'")

                    if out_of <= 0:
                        raise ValueError(f"OutOf must be greater than 0 for subject '{sub_data.get('name')}'")

                    percentage = round((marks / out_of) * 100, 2)

                    if sub_data.get('id'):
                        # Update existing subject
                        sub = Subject.objects.get(id=sub_data['id'], student=student)
                        sub.name = sub_data.get('name', sub.name)
                        sub.marks = marks
                        sub.out_of = out_of
                        sub.percentage = percentage
                        sub.save()
                    else:
                        # Collect new subjects for bulk_create
                        new_subjects.append(Subject(
                            student=student,
                            name=sub_data.get('name'),
                            marks=marks,
                            out_of=out_of,
                            percentage=percentage
                        ))

                if new_subjects:
                    Subject.objects.bulk_create(new_subjects)

                # 3️⃣ Return updated student with subjects
                subjects = [
                    {
                        'id': sub.id,
                        'name': sub.name,
                        'marks': sub.marks,
                        'outOf': sub.out_of,
                        'percentage': sub.percentage
                    } for sub in student.subjects.all()
                ]

            return Response({
                'id': student.id,
                'name': student.name,
                'city': student.city,
                'address': student.address,
                'birthDate': student.birth_date.strftime('%Y-%m-%d'),
                'isActive': student.is_active,
                'subjects': subjects
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, pk=None):
        student = get_object_or_404(Student, pk=pk)
        student.delete()
        return Response({'message': 'Student deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
