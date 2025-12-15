from django.contrib import admin
from .models import Student, UploadedImage


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['name', 'average_grade', 'grades_count', 'created_at']
    search_fields = ['name']
    list_filter = ['created_at']
    readonly_fields = ['average_grade', 'created_at']

    def grades_count(self, obj):
        return len(obj.grades)

    grades_count.short_description = 'Кількість оцінок'


@admin.register(UploadedImage)
class UploadedImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'image', 'uploaded_at', 'processed']
    list_filter = ['processed', 'uploaded_at']
    readonly_fields = ['uploaded_at']