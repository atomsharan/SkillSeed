from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'classes', views.ClassViewSet, basename='class')

# Nested student profile route manually or via router
# /classes/{class_pk}/students/{student_pk}/
urlpatterns = [
    path('', include(router.urls)),
    path('classes/<uuid:class_pk>/students/<uuid:pk>/', 
         views.StudentProfileViewSet.as_view({'get': 'retrieve'}), 
         name='class-student-detail'),
]
