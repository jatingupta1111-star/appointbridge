from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services_page, name="services"),
    path("industries/", views.industries_page, name="industries"),
    path("how-it-works/", views.how_it_works_page, name="how_it_works"),
    path("about/", views.about_page, name="about"),
    path("pricing/", views.pricing_page, name="pricing"),
    path("contact/", views.contact_page, name="contact"),
    path("privacy-policy/", views.privacy_page, name="privacy"),
    path("terms-of-service/", views.terms_page, name="terms"),
    path("api/voice-receptionist/", views.voice_receptionist_reply, name="voice_receptionist_reply"),
    path("api/voice-receptionist/log/", views.voice_receptionist_log, name="voice_receptionist_log"),
]
