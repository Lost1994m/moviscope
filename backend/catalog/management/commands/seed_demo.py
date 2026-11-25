from datetime import date

from django.core.management.base import BaseCommand

from catalog.models import (
    Content,
    ContentTranslation,
    Genre,
    GenreTranslation,
    Episode,
    Season,
)


class Command(BaseCommand):
    help = "Add clearly labelled local demonstration content."

    def handle(self, *args, **options):
        genre, _ = Genre.objects.get_or_create(slug="demo-adventure")
        for language, name in (
            ("en", "Demo adventure"),
            ("uz", "Namoyish sarguzashti"),
            ("ru", "Демо-приключение"),
        ):
            GenreTranslation.objects.update_or_create(
                genre=genre,
                language=language,
                defaults={"name": name},
            )

        content, _ = Content.objects.update_or_create(
            slug="demo-sample-film",
            defaults={
                "kind": Content.Kind.MOVIE,
                "original_title": "DEMO: Sample Film",
                "alternate_titles": [],
                "release_date": date(2024, 1, 1),
                "country_code": "US",
                "duration_minutes": 104,
                "age_rating": "PG-13",
                "rating": None,
                "poster_url": "",
                "backdrop_url": "",
                "status": Content.Status.PUBLISHED,
                "is_demo": True,
            },
        )
        content.genres.add(genre)
        translations = {
            "en": (
                "DEMO: Sample Film",
                "This fictional record is demonstration content, not a real film listing.",
            ),
            "uz": (
                "DEMO: Namunaviy film",
                "Bu xayoliy yozuv namoyish uchun. Haqiqiy film ma'lumoti emas.",
            ),
            "ru": (
                "ДЕМО: Образец фильма",
                "Эта вымышленная запись создана для демонстрации, а не является реальным фильмом.",
            ),
        }
        for language, (title, synopsis) in translations.items():
            ContentTranslation.objects.update_or_create(
                content=content,
                language=language,
                defaults={"title": title, "synopsis": synopsis},
            )

        series, _ = Content.objects.update_or_create(
            slug="demo-sample-series",
            defaults={
                "kind": Content.Kind.SERIES,
                "original_title": "DEMO: Sample Series",
                "alternate_titles": [],
                "release_date": date(2025, 1, 1),
                "country_code": "US",
                "age_rating": "TV-PG",
                "rating": None,
                "poster_url": "",
                "backdrop_url": "",
                "status": Content.Status.PUBLISHED,
                "is_demo": True,
            },
        )
        series.genres.add(genre)
        series_translations = {
            "en": (
                "DEMO: Sample Series",
                "Fictional demonstration series, not a real programme.",
            ),
            "uz": (
                "DEMO: Namunaviy serial",
                "Bu haqiqiy serial emas, namoyish uchun yaratilgan xayoliy ma'lumot.",
            ),
            "ru": (
                "ДЕМО: Образец сериала",
                "Вымышленная демонстрационная запись, а не реальный сериал.",
            ),
        }
        for language, (title, synopsis) in series_translations.items():
            ContentTranslation.objects.update_or_create(
                content=series,
                language=language,
                defaults={"title": title, "synopsis": synopsis},
            )
        season, _ = Season.objects.get_or_create(
            content=series, number=1, defaults={"title": "DEMO: Season 1"}
        )
        Episode.objects.get_or_create(
            season=season,
            number=1,
            defaults={
                "title": "DEMO: Pilot",
                "release_date": date(2025, 1, 1),
            },
        )
        self.stdout.write(
            self.style.SUCCESS(
                "Added clearly labelled demo records: demo-sample-film, demo-sample-series"
            )
        )
