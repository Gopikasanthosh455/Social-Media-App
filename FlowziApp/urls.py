from django.urls import path
from FlowziApp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('home_page/', views.home_page, name="home_page"),
    path('login_page/', views.login_page, name="login_page"),
    path('sign_up/', views.sign_up, name="sign_up"),
    path('newpost/', views.NewPost, name='newpost'),
    path('edit/<uuid:post_id>/', views.edit_post, name='edit_post'),
    path('delete/<uuid:post_id>/', views.delete_post, name='delete_post'),
    path('<uuid:post_id>/like/',views.like,name="like"),
    path('<uuid:post_id>/post-detail/',views.PostDetail,name="post-detail"),
    path('<uuid:post_id>/favourite/',views.favourite,name="post-favourite"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
