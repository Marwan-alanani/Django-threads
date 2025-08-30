from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    path("all_posts/", views.all_posts_page, name="all_posts"),
    path("get_posts/", views.get_posts),
    path("post", views.post),
    path('like/', views.like),
    path('user/<str:username>', views.user_page, name='user_page'),
    path('follow', views.follow),
    path('following', views.following, name='following'),
    path('edit', views.edit),
    path('get_post/<int:post_id>', views.get_post),
    path('post_likes/<int:post_id>', views.get_likes),
    path('get_followers/<str:username>', views.get_followers),
]
