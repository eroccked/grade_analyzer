from django.db import models
import json

class Student(models.Model):
    name = models.CharField(max_length=255, verbose_name="ПІБ")
    grades_json = models.TextField(default="", verbose_name="Оцінки")
    average_grade = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Середній бал"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Студент"
        verbose_name_plural = "Студенти"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} (Середній бал: {self.average_grade or 'Не розраховано'})"

    @property
    def grades(self):
        try:
            return json.loads(self.grades_json)
        except:
            return []

    @grades.setter
    def grades(self, value):
        self.grades_json = json.dumps(value)

    def calculate_average(self):
        grades = self.grades
        if grades:
            avg = sum(grades) / len(grades)
            self.average_grade = round(avg, 2)
        else:
            self.average_grade = None
        return self.average_grade

    def save(self, *args, **kwargs):
        self.calculate_average()
        super().save(*args, **kwargs)


class UploadedImage(models.Model):
    image = models.ImageField(upload_to='uploads/', verbose_name="Зображення")

    uploaded_at = models.DateTimeField(auto_now_add=True)

    processed = models.BooleanField(default=False, verbose_name="Оброблено")

    class Meta:
        verbose_name = "Завантажене зображення"
        verbose_name_plural = "Завантажені зображення"
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"Зображення {self.id} ({self.uploaded_at.strftime('%d.%m.%Y %H:%M')})"