from django.urls import path
from . import views


urlpatterns = [

    path(
        'exercises/',
        views.exercise_list_view,
        name='exercise_list'
    ),

    path(
        'exercises/<int:pk>/',
        views.exercise_detail_view,
        name='exercise_detail'
    ),

]