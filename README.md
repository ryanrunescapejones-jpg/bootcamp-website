# Bootcamp clan website

The site for Bootcamp, an Old School RuneScape PvM clan: https://bootcamp.10boot.com

| Page | For | File |
| --- | --- | --- |
| `/` Join | Newcomers | `src/pages/join.html` |
| `/clan-hub/` Clan Hub | What's going on in the clan | `src/pages/clan-hub.html` |
| `/my-bootcamp/` My Bootcamp | One player's own progress | `src/pages/my-bootcamp.html` and `src/my-bootcamp.js` |
| Any address that doesn't exist | Lost visitors | `src/pages/404.html` |

## Making a change

1. Edit the wording or layout in `src/pages/`. The menu and footer are in `src/layout.html` and the look is in `src/style.css`. Don't edit the clan figures, which are fetched (see below).
2. Commit to `main`. GitHub builds and publishes the site by itself.

To preview on your own computer, run `pip install pillow`, then `python3 src/build.py` and `python3 -m http.server -d site`, and open http://localhost:8000.

Everything used to be on the front page. `src/site.js` sends old links such as `/#events` to the Clan Hub.

## Site switcher

The arrow beside the logo opens a menu of all three sites. It's `src/switcher.py`, and the file is identical in 10boot-website, bootcamp-website and guides-website, so change all three together. The menus only list their own site's pages. `GUIDES_OPEN` greys out Guides on the other two sites when it's `False`.

## Construction tape

The UNDER CONSTRUCTION tape above the header is `src/construction.py`, the same in all three except for `UNDER_CONSTRUCTION`, which turns it on or off for that site. It's only up on the guides site.

## Visit counts and privacy

`src/counter.py` holds the GoatCounter snippet and the tiny Privacy link in the footer. It's identical in 10boot-website, bootcamp-website and guides-website, so change all three together. The privacy page for all three sites is https://10boot.com/privacy/, written in `src/build.py` of 10boot-website. Update it when a site starts collecting, storing or loading something new.

## Clan figures

Stats, competitions, the race standings, records, raids, achievements, gains and rank counts come from Wise Old Man once a day, on the first run after 05:00 UTC. The figures are saved in `data/wom.json` and the site is then published again.

If Wise Old Man can't be reached or sends something odd, the site keeps the last good figures. To refresh by hand, open the Actions tab, pick "Build and publish the site" and press "Run workflow".

- `src/fetch.py` gets the figures
- `src/discord_events.py` gets the Discord events
- `src/event_text.py` picks the host, world, location and requirements out of an event's description
- `src/wom.py` holds boss names, icons and wording

The Discord member count is Discord's own approximate figure, read from the public invite link. If that link stops working the last count stays.

## Clan goal

The target is `GOAL` in `src/build.py`. `src/fetch.py` counts CoX, ToB and ToA, hard modes included, from the 1st of the month, so a new month starts from zero by itself. Every member's completion counts, so three members in one raid add three.

## My Bootcamp

The visitor's browser asks Wise Old Man for the name they enter. Nothing about them is kept on the site; the name is remembered on their own device. One look-up takes 5 requests, and Wise Old Man allows each visitor 20 a minute. Someone who isn't in the clan only gets What to fight next.

"Read the Guide" shows when the guide is in the guides site's sitemap, so new guides appear by themselves.

What to fight next uses the boss finder's data and rules. `src/finder/` is a copy of `bosses.js`, `pick.js` and the boss pictures in `src/finder/` of the guides-website repository, so copy them again when they change there.

## Discord events

"Upcoming events" shows the Discord server's own scheduled events. A bot reads them about twice an hour, and the site is published again when something changed. The bot only needs to be in the server, with the role that lets members see the event channels. Its token is the repository secret `BOT`. Never put the token in a file. If it leaks, press Reset Token in the Discord Developer Portal and update the secret.

The cards show a host, world, location or requirements only when the description says so, on lines such as `Hosted by ...`, `World:`, `Location:` and `Requirements:`. The rest goes under "Details". The What's On strip under the banner on Join and Clan Hub is made from the same events and competitions.

## Credits

- Clan figures: [Wise Old Man](https://wiseoldman.net/groups/14142)
- Item and rank icons: Jagex, from the OSRS Wiki through [osrs-icons](https://github.com/Dava96/osrs-icons), CC BY-NC-SA 3.0
- Fonts: built from [RuneStar fonts](https://github.com/RuneStar/fonts), CC0
- Colours: [SkelsPanels OSRS Style Guide](https://skelspanels.com/osrs/styleguide/)

This is a fan-made site. Jagex does not run or endorse it.
