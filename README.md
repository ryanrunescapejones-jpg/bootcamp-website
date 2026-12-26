# Bootcamp clan website

The homepage for Bootcamp, an Old School RuneScape PvM clan.

## Making a change

1. Edit the wording or layout in `src/template.html`. Don't edit the clan figures, which are fetched (see below).
2. Commit to `main`. GitHub builds and publishes the site by itself.

To preview on your own computer, run `pip install pillow`, then `python3 src/build.py`, and open `site/index.html`.

## Clan figures

Stats, events, achievements, gains and rank counts come from Wise Old Man once a day, at about 05:23 UTC, or at 10:23 or 14:23 if the earlier run was missed or failed. The figures are saved in `data/wom.json` and the site is then published again.

If Wise Old Man can't be reached or sends something odd, the run fails and the site keeps the last good figures. To refresh by hand, open the Actions tab, pick "Build and publish the site" and press "Run workflow".

- `src/fetch.py` gets the figures
- `src/wom.py` holds boss names, icons and wording

The Discord member count is Discord's own approximate figure, read from the public invite link. If that link stops working the last count stays.

## Credits

- Clan figures: [Wise Old Man](https://wiseoldman.net/groups/14142)
- Item and rank icons: Jagex, from the OSRS Wiki through [osrs-icons](https://github.com/Dava96/osrs-icons), CC BY-NC-SA 3.0
- Fonts: built from [RuneStar fonts](https://github.com/RuneStar/fonts), CC0
- Colours: [SkelsPanels OSRS Style Guide](https://skelspanels.com/osrs/styleguide/)

This is a fan-made site. Jagex does not run or endorse it.
