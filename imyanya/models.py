"""
Imyanya Recruitment System - Part of Imyanya Platform

Author: Bui Khanh Huy
Email: khuy220@gmail.com
Copyright (c) 2023 Bui Khanh Huy

License: MIT License
See the LICENSE file in the project root for full license information.
"""

from configs import variable_system as var_sys
from django.db import models
from authentication.models import User
from common.models import File


class ImyanyaBaseModel(models.Model):
    class Meta:
        abstract = True

    create_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)


class Feedback(ImyanyaBaseModel):
    content = models.CharField(max_length=500)
    rating = models.SmallIntegerField(default=5)
    is_active = models.BooleanField(default=False)

    # ForeignKey
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="feedbacks")

    class Meta:
        # CHANGE: Updated db_table prefix
        db_table = "imyanya_main_feedback"

    def __str__(self):
        return f"Feedback from {self.user.email} - {self.rating} stars"


class Banner(ImyanyaBaseModel):
    button_text = models.TextField(max_length=20, null=True, blank=True)
    description = models.TextField(max_length=100, null=True, blank=True)
    button_link = models.URLField(null=True, blank=True)
    is_show_button = models.BooleanField(default=False)
    description_location = models.IntegerField(
        choices=var_sys.DESCRIPTION_LOCATION,
        default=var_sys.DESCRIPTION_LOCATION[2][0]
    )
    platform = models.CharField(
        max_length=3, 
        choices=var_sys.PLATFORM_CHOICES,
        default=var_sys.PLATFORM_CHOICES[0][0]
    )
    type = models.IntegerField(
        choices=var_sys.BANNER_TYPE,
        default=var_sys.BANNER_TYPE[0][0]
    )
    is_active = models.BooleanField(default=False)
    
    # Relationships to common.File model
    image = models.OneToOneField(
        File, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name="banner_image"
    )
    image_mobile = models.OneToOneField(
        File, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name="banner_image_mobile"
    )

    class Meta:
        # CHANGE: Updated db_table prefix
        db_table = "imyanya_main_banner"

    def __str__(self):
        return f"Banner {self.id} - Platform: {self.get_platform_display()}"