from django.db import migrations


def copy_social_links(apps, schema_editor):
    Profile = apps.get_model("main", "Profile")

    for profile in Profile.objects.all().iterator():
        if profile.social_network and profile.social_link:
            profile.social_links = {
                profile.social_network: profile.social_link
            }
            profile.save(update_fields=["social_links"])


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0007_profile_social_links"),
    ]

    operations = [
        migrations.RunPython(
            copy_social_links,
            migrations.RunPython.noop
        ),
    ]