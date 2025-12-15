from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Student, UploadedImage
from .forms import ImageUploadForm
import re


def index(request):
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_image = form.save()

            from .ocr_service import GradeRecognizer

            recognizer = GradeRecognizer()
            try:
                students_data = recognizer.recognize_from_image(uploaded_image.image.path)

                if students_data:
                    for student_info in students_data:
                        student, created = Student.objects.get_or_create(
                            name=student_info['name']
                        )

                        existing_grades = student.grades
                        existing_grades.extend(student_info['grades'])
                        student.grades = existing_grades
                        student.save()

                    uploaded_image.processed = True
                    uploaded_image.save()

                    messages.success(request, f"✅ Успішно розпізнано {len(students_data)} студентів!")
                else:
                    messages.warning(request,
                                     "⚠️ Не вдалося розпізнати дані з зображення. Спробуйте ручне введення або інше зображення.")

                return redirect('results')

            except Exception as e:
                messages.error(request, f"❌ Помилка при обробці: {str(e)}")
                return redirect('index')
    else:
        form = ImageUploadForm()

    return render(request, 'grades/index.html', {'form': form})


def manual_entry(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        grades_str = request.POST.get('grades', '').strip()

        if name and grades_str:
            try:
                grades_list = re.split(r'[,\s]+', grades_str)
                grades = [int(g) for g in grades_list if g.isdigit()]

                if grades:
                    student, created = Student.objects.get_or_create(name=name)

                    existing_grades = student.grades
                    existing_grades.extend(grades)
                    student.grades = existing_grades
                    student.save()

                    action = "створено" if created else "оновлено"
                    messages.success(
                        request,
                        f"Студента {name} {action}! Середній бал: {student.average_grade}"
                    )
                    return redirect('results')
                else:
                    messages.error(request, "Не знайдено жодної оцінки")
            except Exception as e:
                messages.error(request, f"Помилка: {str(e)}")
        else:
            messages.error(request, "Заповніть всі поля")

    return render(request, 'grades/manual_entry.html')


def results(request):
    students = Student.objects.all()
    return render(request, 'grades/results.html', {'students': students})


def clear_data(request):
    if request.method == 'POST':
        Student.objects.all().delete()
        UploadedImage.objects.all().delete()
        messages.success(request, "Всі дані успішно видалено!")
    return redirect('index')