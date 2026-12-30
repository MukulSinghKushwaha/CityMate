from django.contrib import admin
from django.utils.html import format_html
from .models import Profile, Connection, DistrictRequest

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'hometown', 'is_hometown_verified', 'college', 'is_college_verified')
    list_filter = ('is_hometown_verified', 'is_college_verified')
    search_fields = ('user__username', 'hometown', 'college')

    def id_document_link(self, obj):
        if obj.id_document:
            return format_html("<a href='{}' target='_blank'>View Hometown ID</a>", obj.id_document.url)
        return "No Document"
    id_document_link.short_description = "Hometown ID"
    
    def college_id_document_link(self, obj):
        if obj.college_id_document:
            return format_html("<a href='{}' target='_blank'>View College ID</a>", obj.college_id_document.url)
        return "No Document"
    college_id_document_link.short_description = "College ID"

admin.site.register(Profile, ProfileAdmin)
admin.site.register(Connection)
admin.site.register(DistrictRequest)