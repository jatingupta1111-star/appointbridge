from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "AppointBridge Administration"
admin.site.site_title = "AppointBridge Admin"
admin.site.index_title = "Enquiries, Consultations & Operations"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
]
