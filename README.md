# Bootcamp clan website

The homepage for Bootcamp, an Old School RuneScape PvM clan.

## Making a change

1. Edit the wording or layout in `src/template.html`. Don't edit the clan figures, which are fetched (see below).
2. Commit to `main`. GitHub builds and publishes the site by itself.

To preview on your own computer, run `pip install pillow`, then `python3 src/build.py`, and open `site/index.html`.

## Clan figures

Stats, competitions, achievements, gains and rank counts come from Wise Old Man once a day, on the first run after 05:00 UTC. The figures are saved in `data/wom.json` and the site is then published again.

If Wise Old Man can't be reached or sends something odd, the site keeps the last good figures. To refresh by hand, open the Actions tab, pick "Build and publish the site" and press "Run workflow".

- `src/fetch.py` gets the figures
- `src/discord_events.py` gets the Discord events
- `src/event_text.py` picks the host, world, location and requirements out of an event's description
- `src/wom.py` holds boss names, icons and wording

The Discord member count is Discord's own approximate figure, read from the public invite link. If that link stops working the last count stays.

## Discord events

"Upcoming events" shows the Discord server's own scheduled events. A bot reads them about twice an hour, and the site is published again when something changed. The bot only needs to be in the server, with the role that lets members see the event channels. Its token is the repository secret `BOT`. Never put the token in a file. If it leaks, press Reset Token in the Discord Developer Portal and update the secret.

The cards show a host, world, location or requirements only when the description says so, on lines such as `Hosted by ...`, `World:`, `Location:` and `Requirements:`. The rest goes under "Details". The What's On strip under the banner is made from the same events and competitions.

## Credits

- Clan figures: [Wise Old Man](https://wiseoldman.net/groups/14142)
- Item and rank icons: Jagex, from the OSRS Wiki through [osrs-icons](https://github.com/Dava96/osrs-icons), CC BY-NC-SA 3.0
- Fonts: built from [RuneStar fonts](https://github.com/RuneStar/fonts), CC0
- Colours: [SkelsPanels OSRS Style Guide](https://skelspanels.com/osrs/styleguide/)

This is a fan-made site. Jagex does not run or endorse it.
