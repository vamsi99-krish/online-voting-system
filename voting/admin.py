from django.contrib import admin
from django.utils.html import format_html
from .models import Candidate, Vote


class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'vote_count')

    @admin.display(description='Votes')
    def vote_count(self, obj):
        return obj.votes.count()


class VoteAdmin(admin.ModelAdmin):
    list_display = ('voter', 'candidate', 'video_preview')
    readonly_fields = ('video_preview',)

    @admin.display(description='Verification Video')
    def video_preview(self, obj):
        if obj.video:
            return format_html(
                '<video width="320" height="240" controls>'
                '<source src="{}" type="video/webm">'
                'Your browser does not support the video tag.'
                '</video>',
                obj.video.url
            )
        return "No video recorded"


admin.site.register(Candidate, CandidateAdmin)
admin.site.register(Vote, VoteAdmin)
