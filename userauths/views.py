from lib2to3.fixes.fix_input import context
from venv import create

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.core.paginator import Paginator
from django.db import transaction
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
from django.contrib import messages
from django.contrib.auth import authenticate, login

from FlowziApp.models import Post,Follow,Stream
from userauths.models import Profile
from userauths.forms import EditProfileForm, UserRegisterForm
from django.urls import resolve
# from comment.models import Comment



def UserProfile(request, username):
    user = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=user)

    url_name = resolve(request.path).url_name  # Check if viewing profile or saved posts

    # Fetch user's own posts
    posts = Post.objects.filter(user=user).order_by('-posted')

    # Fetch saved posts (favourites)
    favourite = profile.favourite.all()
    is_saved_tab = (url_name == 'favourite')

    follow_status=Follow.objects.filter(following=user,follower=request.user).exists()

    post_count=Post.objects.filter(user=user).count()
    following_count=Follow.objects.filter(follower=user).count()
    followers_count=Follow.objects.filter(following=user).count()


    paginator = Paginator(favourite if is_saved_tab else posts, 8)
    page_number = request.GET.get('page')
    posts_paginator = paginator.get_page(page_number)

    context = {
        'profile': profile,
        'posts': posts,  # User's own posts
        'favourite': favourite,  # User's saved posts
        'posts_paginator': posts_paginator,  # Paginated posts
        'is_saved_tab': is_saved_tab,  # Identify active tab
        'post_count':post_count,
        'following_count':following_count,
        'followers_count':followers_count,
        'follow_status':follow_status,

    }

    return render(request, 'profile.html', context)

def follow(request,username,option):
    user=request.user
    following=get_object_or_404(User,username=username)
    try:
        f,created=Follow.objects.get_or_create(follower=user,following=following)
        if int(option)==0:
            f.delete()
            Stream.objects.filter(following=following,user=user).all().delete()
        else:
            posts=Post.objects.filter(user=following)[:10]
            with transaction.atomic():
                for post in posts:
                    stream=Stream(post=post,user=user,date=post.posted,following=following)
                    stream.save()
        return HttpResponseRedirect(reverse('profile',args=[username]))
    except user.DoesNotExist:
        return HttpResponseRedirect(reverse('profile',args=[username]))

def editProfile(request):
    profile = get_object_or_404(Profile, user=request.user)  # Ensure profile exists

    if request.method == "POST":
        form = EditProfileForm(request.POST, request.FILES, instance=profile)  # Bind existing profile
        if form.is_valid():
            form.save()  # Automatically updates all fields
            return redirect('profile', username=profile.user.username)  # Redirect to updated profile
    else:
        form = EditProfileForm(instance=profile)  # Pre-fill form with existing values

    return render(request, 'edit_profile.html', {'form': form})


def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            new_user = form.save(commit=False)
            # Profile.get_or_create(user=request.user)
            username = form.cleaned_data.get('username')


            messages.success(request, f'Hurray your account was created!!')

            # Automatically Log In The User
            new_user = authenticate(username=form.cleaned_data['username'],
                                    password=form.cleaned_data['password1'], )
            login(request, new_user)
            # return redirect('editprofile')
            return redirect('Home')



    elif request.user.is_authenticated:
        return redirect('Home')
    else:
        form = UserRegisterForm()
    context = {
        'form': form,
    }
    return render(request, 'sign-up.html', context)





