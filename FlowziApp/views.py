from lib2to3.fixes.fix_input import context

from django.shortcuts import render,redirect, get_object_or_404
from django.urls import reverse

from FlowziApp.models import Tag,Stream,Follow,Post,Likes
from django.contrib.auth.decorators import login_required
from FlowziApp.forms import NewPostform
from django.http import HttpResponseRedirect
from django.contrib import messages  # Import for error messages
from userauths.models import Profile
from comment.models import Comment
from comment.forms import CommentForm

def home_page(request):
    post_items = Post.objects.select_related('user', 'user__profile').prefetch_related('comment_set').order_by('-id')

    for post in post_items:
        post.latest_comment = post.comment_set.order_by('-date').first()
    return render(request, 'home.html', {'post_items': post_items})


def NewPost(request):
    user = request.user
    tags_obj = []

    if request.method == "POST":
        form = NewPostform(request.POST, request.FILES)
        if form.is_valid():
            picture = form.cleaned_data.get('picture')
            caption = form.cleaned_data.get('caption')
            tag_form = form.cleaned_data.get('tags')
            tag_list = list(tag_form.split(','))

            for tag in tag_list:
                t, created = Tag.objects.get_or_create(title=tag)
                tags_obj.append(t)
            p, created = Post.objects.get_or_create(picture=picture, caption=caption, user=user)
            p.tags.set(tags_obj)
            p.save()
            return redirect('home_page')
    else:
        form = NewPostform()
    context = {
        'form': form
    }
    return render(request, 'newpost.html', context)


def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == "POST":
        form = NewPostform(request.POST, request.FILES, instance=post)

        if form.is_valid():
            post = form.save(commit=False)
            post.save()  # Save the post first

            tag_names = request.POST.get("tags", "").split(",")
            tag_objects = [Tag.objects.get_or_create(title=tag.strip())[0] for tag in tag_names if tag.strip()]

            post.tags.set(tag_objects)

            return redirect("home_page")
        else:
            print(f"DEBUG: Form errors -> {form.errors}")

    else:
        form = NewPostform(
            instance=post,
            initial={"tags": ", ".join(post.tags.values_list("title", flat=True))}
        )
    return render(request, "edit_post.html", {"form": form, "post": post})




def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    post.delete()
    return redirect('home_page')

def like(request, post_id):
    user = request.user
    post = Post.objects.get(id=post_id)
    current_likes = post.likes
    liked = Likes.objects.filter(user=user, post=post).count()

    if not liked:
        Likes.objects.create(user=user, post=post)
        current_likes = current_likes + 1
    else:
        Likes.objects.filter(user=user, post=post).delete()
        current_likes = current_likes - 1

    post.likes = current_likes
    post.save()
    # return HttpResponseRedirect(reverse('post-details', args=[post_id]))
    return HttpResponseRedirect(reverse('post-detail', args=[post.id]))


def PostDetail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    comments = Comment.objects.filter(post=post, parent=None).order_by("-date")  # Get only top-level comments

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            parent_id = request.POST.get("parent_id")  # Get parent comment ID for replies
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            if parent_id:  #  If replying to a comment
                comment.parent = Comment.objects.get(id=parent_id)
            comment.save()
            return HttpResponseRedirect(reverse('post-detail', args=[post.id]))

    else:
        form = CommentForm()

    return render(request, 'post-details.html', {'post': post, 'comments': comments, 'form': form})
def favourite(request,post_id):
    user=request.user
    post=Post.objects.get(id=post_id)
    profile=Profile.objects.get(user=user)
    if profile.favourite.filter(id=post_id).exists():
        profile.favourite.remove(post)
    else:
        profile.favourite.add(post)
    return HttpResponseRedirect(reverse('post-detail',args=[post.id]))