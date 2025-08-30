from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    following = (
        models.ManyToManyField("self", symmetrical=False,
                               related_name="followers")
    )


class Post(models.Model):
    id = models.BigAutoField(primary_key=True)
    posted_by = models.ForeignKey(
        User, related_name="posts", on_delete=models.CASCADE
    )
    posted_at = models.DateTimeField(auto_now_add=True)

    content = models.TextField()
    # the many to many field should be mentioned on only one
    # of the models not both
    liked_by = models.ManyToManyField(User, related_name="likes")


# this is not required
# class Comment():
#     content= models.CharField()
#     post= models.ForeignKey(Post)
#     user= models.ForeignKey(User)
