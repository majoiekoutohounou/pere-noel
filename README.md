# What time does Santa reach you?

**[Open the page](https://majoiekoutohounou.github.io/pere-noel/)** (in French and English, on a phone or a computer)

![The Earth as a Christmas bauble, wound with one golden thread](partage.jpg)

Santa's round for the night of 24 December 2026, worked out: 147,260 towns and villages, one thread, 28 hours, 2.2 million kilometres. Type your town and get the second he passes. The page also follows him live through the night.

## The part that is not a joke

His list comes from GeoNames, a free world database. I kept every place of 1,000 people or more whose population is on file.

| Country | Places on the list |
|---|---:|
| France | 8,937 |
| Côte d'Ivoire | 3,773 |
| Nigeria | 486 |
| Benin | 77 |
| Togo | 35 |

In Benin, 15 of the 77 communes have no name there, or no population: Adjohoun, Agbangnizoun, Aguégués, Bonou, Bopa, Dangbo, Houéyogbé, Ifangni, Karimama, Kpomassè, Sô-Ava, Toffo, Zagnanado, Za-Kpota and Zogbodomey. Kouandé is there, but next to Ouidah, 440 km from its real position; I left it where the database puts it. Any service that works from this file makes the same mistakes as Santa.

## How it works

1. **The places** (`code/places.py`): GeoNames places of 1,000 people or more, with their time zone.
2. **The path** (`code/route.c`): one time zone after another, from east to west. In each zone, start from the nearest neighbour, then improve with 2-opt and with moves of one to three towns, until nothing gets better. This cut the length from 2.52 to 2.23 million km.
3. **The time** (`code/schedule.py`): the steadiest pace that keeps every place between 9 pm and 5 am, local time (a "taut string" between the earliest and the latest allowed hour).
4. **The page** (`index.html`): plain JavaScript and WebGL 2, no library, with a simpler drawing for browsers that do not have it. The files `towns.json`, `names.json` and `coast.json` are made by `code/build_page.py`.

Also here: `affiche.jpg`, the poster, and `film.mp4`, the whole night in 25 seconds (made by `code/poster.py` and `code/film.py`).

## Limits

- The path is a good one, not the shortest one possible.
- A place can be missing because its population is not on file, or because its name is spelled another way. The search also tries nearby spellings.
- The communes of Benin are shown with their official spelling (GeoNames writes Semi for Sèmè-Kpodji, for example).
- Counts by country show how complete the database is, not how many villages a country has.
- Santa is assumed.

## Sources

Places: [GeoNames](https://www.geonames.org/), CC BY 4.0, through the Python package geonamescache 3.0.2. Coastlines and the outline of Benin: Natural Earth, public domain. List of Benin's communes: [INStaD](https://www.instad.bj/). Position of Kouandé: Wikipedia.

Code: MIT licence. Made by Majoie Koutohounou.
