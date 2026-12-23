from bgjobs.plugins import BackgroundJobsPluginPoint
from projectroles.plugins import PluginObjectLink, ProjectAppPluginPoint

from .models import (
    BuildBackgroundSvSetJob,
    Case,
    CleanupBackgroundSvSetJob,
    ImportStructuralVariantBgJob,
    StructuralVariantComment,
    StructuralVariantFlags,
)
from .urls import urlpatterns


class ProjectAppPlugin(ProjectAppPluginPoint):
    """Plugin for registering app with Projectroles"""

    name = "svs"
    title = "SVs"
    urls = urlpatterns
    # ...

    icon = "mdi:hospital-building"

    entry_point_url_id = "cases:entrypoint"

    description = "Structural Variants"

    #: Required permission for accessing the app
    app_permission = "xxx.view_data"

    #: Enable or disable general search from project title bar
    search_enable = False

    #: List of search object types for the app
    search_types = []

    #: No settings for this app.
    app_settings = []

    def get_object_link(self, model_str, uuid):
        """
        Return URL for referring to a object used by the app, along with a
        label to be shown to the user for linking.
        :param model_str: Object class (string)
        :param uuid: sodar_uuid of the referred object
        :return: PluginObjectLink or None if not found
        """
        obj = self.get_object(eval(model_str), uuid)

        if isinstance(obj, StructuralVariantComment):
            return PluginObjectLink(url=obj.get_absolute_url(), name=obj.shortened_text())
        elif isinstance(obj, StructuralVariantFlags):
            return PluginObjectLink(url=obj.get_absolute_url(), name=obj.human_readable())
        elif isinstance(obj, Case):
            return PluginObjectLink(url=obj.get_absolute_url(), name=obj.name)

        return None


class BackgroundJobsPlugin(BackgroundJobsPluginPoint):
    """Plugin for registering background jobs with ``bgjobs`` app."""

    #: Slug used in URLs and similar places.
    name = "svs"
    #: Human-readable title.
    title = "SVs Background Jobs"

    #: Return name-to-class mapping for background job class specializations.
    job_specs = {
        ImportStructuralVariantBgJob.spec_name: ImportStructuralVariantBgJob,
        BuildBackgroundSvSetJob.spec_name: BuildBackgroundSvSetJob,
        CleanupBackgroundSvSetJob.spec_name: CleanupBackgroundSvSetJob,
    }

    def get_extra_data_link(self, _extra_data, _name):
        """Return a link for timeline label starting with 'extra-'"""
        return None

    def get_object_link(self, *args, **kwargs):
        return None
