from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "display_name", "role", "unit"]
    list_select_related = ["user"]
    list_filter = ["role", "unit"]
    search_fields = ["user__username", "user__first_name"]
    readonly_fields = ["user"]

    @admin.display(description="Имя на сайте")
    def display_name(self, profile):
        return profile.user.get_full_name()

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.site_header = "Платформа идей СибГУТИ"
admin.site.index_title = "Участники и права доступа"
