import json
from urllib import request
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import Http404, HttpResponse, HttpResponseBadRequest, HttpResponseNotFound, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from .models import *
from django.core.paginator import Paginator

from .models import User


def index(request):
    return render(request,
                  "network/index.html")


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request,
                          "network/login.html", {
                              "message": "Invalid username and/or password."
                          })
    else:
        return render(request,
                      "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request,
                          "network/register.html", {
                              "message": "Passwords must match."
                          })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request,
                          "network/register.html", {
                              "message": "Username already taken."
                          })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request,
                      "network/register.html")


def all_posts_page(request):
    return render(request,
                  "network/all_posts.html")


def is_int(s: str):
    if s[0] == '-' or s[0] == "+":
        return s[1:].isdigit()
    return s.isdigit()


def get_posts(request):
    """this endpoint should return the new pages as json objects"""
    if request.method != "GET":
        return JsonResponse({
            "success": False,
            "error": "Invalid call to url"
        })

    posts = None
    paginator = None

    page_number = request.GET.get('page')
    username = request.GET.get('user')
    following = request.GET.get('following')

    if page_number is None:
        return JsonResponse({
            "success": False,
            "error": "Page number must be given"
        })

    if username is not None and following is not None:
        return JsonResponse({
            "success": False,
            "error": "Must specify either some user's posts or user's following but not both"
        })

    if is_int(page_number):
        page_number = int(page_number)
    else:
        return JsonResponse({
            "success": False,
            "error": "Invalid page number"
        })

    if username is None:
        posts = Post.objects.all()

    else:
        user = User.objects.get(username=username)
        if user is None:
            return JsonResponse({
                'success': False,
                'error': "Invalid username"
            })
        posts = Post.objects.filter(posted_by=user.id)

    if following is not None:
        if not request.user.is_authenticated:
            return JsonResponse({
                "success": False,
                "error": "Must sign in to show following posts"
            })
        following_list = request.user.following.all()
        posts = posts.filter(posted_by__in=following_list)

    posts = posts.order_by("-posted_at")
    paginator = Paginator(posts, 10)

    if page_number < 1 or page_number > paginator.num_pages:
        return JsonResponse({
            "success": False,
            "error": "Invalid page number"
        })

    post_page = paginator.get_page(page_number)
    posts_list = [
        {
            "id": post.id,
            "content": post.content,
            "editable": request.user.username == post.posted_by.username,
            "username": post.posted_by.username,
            "time": post.posted_at.strftime("%B %d,%Y, %I:%m %p"),
            "likes": len(post.liked_by.all()),
            "liked": post.liked_by.filter(username=request.user.username).first() is not None
        }
        for post in post_page]

    return JsonResponse({
        "user_authenticated": request.user.is_authenticated,
        "success": True,
        "posts": posts_list,
        "next_page": post_page.has_next(),
        "previous_page": post_page.has_previous()
    })


def post(request):
    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "error": "Invalid call to endpoint"
        })
    if not request.user.is_authenticated:
        return JsonResponse({
            "success": False,
            "error": "User not signed in"
        })
    data = json.loads(request.body)
    # if empty content or no content
    if data.get("content") is None or not data['content']:
        return JsonResponse({
            "success": False,
            "error": "Missing post content"
        })

    post_content = data["content"]
    Post.objects.create(
        posted_by=request.user,
        content=post_content
    )

    return JsonResponse({
        "success": True})


def like(request):
    if request.method != 'PUT' or not request.user.is_authenticated:
        return JsonResponse({
            "success": False,
            "error": "Invalid call to endpoint"
        })

    data = json.loads(request.body)
    if data.get('post_id') is None:
        return JsonResponse({
            "success": False,
            "error": "No post_id sent"
        })

    post_id = data.get('post_id')

    post = Post.objects.get(id=post_id)
    if post is None:
        return JsonResponse({
            "success": False,
            "error": "No post with the given Id"
        })

    liked = False
    if post.liked_by.filter(username=request.user.username):
        post.liked_by.remove(request.user.id)
    else:
        post.liked_by.add(request.user.id)
        liked = True

    post.save()

    return JsonResponse({
        "success": True,
        "liked": liked
    })


def user_page(request, username):
    if request.method != 'GET':
        return HttpResponseBadRequest('Invalid call to url')
    if not User.objects.get(username=username):
        return HttpResponseNotFound('No user with the given username')

    user = User.objects.get(username = username)
    return render(request, 'network/user_page.html', {
        "follow": request.user.username != username,
        "username": username,
        "followers_count": len(user.followers.all()),
        "following_count": len(user.following.all()),
        "following": request.user.following.filter(username=username).first() is not None
    })


def follow(request):
    if request.method != 'POST':
        return JsonResponse({
            "success": False,
            "error": "Invalid call to endpoint"
        })

    if not request.user.is_authenticated:
        return JsonResponse({
            "success": False,
            "error": "User not authenticated"
        })

    data = json.loads(request.body)

    if not data.get('username'):
        return JsonResponse({
            "success": False,
            "error": "No username given"
        })

    username = data['username']
    if request.user.username == username:
        return JsonResponse({
            "success": False,
            "error": "User cannot follow himself/herself"
        })

    user = User.objects.filter(username=username).first()
    following = False
    if not request.user.following.filter(pk=user.pk):
        request.user.following.add(user)
        following = True
    else:
        request.user.following.remove(user)

    user.save()

    return JsonResponse({
        "success": True,
        "following": following
    })


def following(request):
    if request.method != 'GET':
        return HttpResponseBadRequest("Invalid call to url")
    if not request.user.is_authenticated:
        return HttpResponseBadRequest("User not signed in")
    return render(request, 'network/following_page.html')


def edit(request):
    if request.method != "PUT":
        return JsonResponse({
            "success": False,
            "error": "Invalid call to endpoint"
        })

    if not request.user.is_authenticated:
        return JsonResponse({
            "success": False,
            "error": "User not authenticated"
        })

    data = json.loads(request.body)
    if not data.get('post_id') or not data.get("post_content"):
        return JsonResponse({
            "success": False,
            "error": "Missing post id or post content"
        })

    post = Post.objects.get(id=data['post_id'])

    if post.posted_by != request.user:
        return JsonResponse({
            "success": False,
            "error": "User not authorized"
        })
    post.content = data['post_content']

    post.save()

    return JsonResponse({
        "success": True
    })


def get_post(request, post_id):
    if request.method != 'GET':
        return JsonResponse({
            "success": False,
            'error': 'Invalid call to endpoint'
        })

    post = Post.objects.get(id=post_id)
    if post is None:
        return JsonResponse({
            "success": False,
            'error': 'No post with the given id'
        })

    return JsonResponse(
        {
            "success": True,
            "post": {
                "id": post.id,
                "content": post.content,
                "editable": request.user.username == post.posted_by.username,
                "username": post.posted_by.username,
                "time": post.posted_at.strftime("%B %d,%Y, %I:%m %p"),
                "likes": len(post.liked_by.all()),
                "liked": post.liked_by.filter(username=request.user.username).first() is not None
            }
        }
    )


def get_likes(request, post_id):
    if request.method != 'GET':
        return JsonResponse({
            "success": False,
            'error': 'Invalid call to endpoint'
        })

    post = Post.objects.get(id=post_id)
    if post is None:
        return JsonResponse({
            "success": False,
            'error': 'No post with the given id'
        })

    return JsonResponse(
        {
            "success": True,
            "likes": len(post.liked_by.all())
        }
    )


def get_followers(request , username):
    if request.method != 'GET':
        return JsonResponse({
            "success":False,
            "error":"Invalid call to endpoint"
        })
    user = User.objects.get(username = username)
    if user is None:
        return JsonResponse({
            "success":False,
            "error":"No user with the given username"
        })

    return JsonResponse({
        "success":True,
        "followers":len(user.followers.all())
    })

