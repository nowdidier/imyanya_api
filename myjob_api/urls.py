from django.urls import path, re_path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from myjob_api.admin import custom_admin_site
from myjob_api.editor_upload import editor_image_upload

schema_view = get_schema_view(
    openapi.Info(
        title="MyJob API",
        default_version='v1',
        description="Job referral system API.",
        terms_of_service="",
        contact=openapi.Contact(email="nowdidier@gmail.com"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)
urlpatterns = [
    re_path(r'^swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    re_path(r'^redoc/$', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    re_path(r'^api/ckeditor/upload/$', editor_image_upload, name='ckeditor_upload_api'),
    re_path(r'^ckeditor/upload/$', editor_image_upload, name='ckeditor_upload'),
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('api/', include(
        [
            path('common/', include('common.urls')),            
            path('auth/', include('authentication.urls')),
            path('info/', include('info.urls')),
            path('job/', include('job.urls')),
            path('myjob/', include('myjob.urls')),
            path('chatbot/', include('chatbot.urls')),
            path('opportunities/', include('opportunities.urls')),
        ]
    )),
    path('', custom_admin_site.urls),
]
