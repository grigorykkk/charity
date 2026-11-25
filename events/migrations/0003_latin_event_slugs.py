from django.db import migrations, models

from events.slugs import latin_slug


def convert_slugs(apps, schema_editor):
    events = apps.get_model('events', 'Event').objects.using(schema_editor.connection.alias)
    used_slugs = set(events.values_list('slug', flat=True))
    for event in events.order_by('pk'):
        if event.slug.isascii():
            continue
        base = latin_slug(event.slug) or 'event'
        candidate = base[:220].rstrip('-')
        counter = 1
        while candidate in used_slugs:
            suffix = f'-{event.pk}-{counter}'
            candidate = base[:220 - len(suffix)].rstrip('-') + suffix
            counter += 1
        event.legacy_slug = event.slug
        event.slug = candidate
        event.save(update_fields=['slug', 'legacy_slug'])
        used_slugs.add(candidate)


def restore_slugs(apps, schema_editor):
    events = apps.get_model('events', 'Event').objects.using(schema_editor.connection.alias)
    events.filter(legacy_slug__isnull=False).update(slug=models.F('legacy_slug'))


class Migration(migrations.Migration):
    dependencies = [('events', '0002_alter_event_title')]

    operations = [
        migrations.AddField(
            model_name='event',
            name='legacy_slug',
            field=models.CharField(editable=False, max_length=220, null=True, unique=True),
        ),
        migrations.RunPython(convert_slugs, restore_slugs),
        migrations.AlterField(
            model_name='event',
            name='slug',
            field=models.SlugField(blank=True, max_length=220, unique=True),
        ),
    ]
