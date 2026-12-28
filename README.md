# tidy-downloads

Small CLI that cleans up a downloads folder. I made it because my Downloads always turns into a mess of pdfs,
installers and five copies of the same photo, and sorting it by hand is boring.

It shows the plan first and moves nothing until you say yes. And if you don't like the result, one command puts
everything back.

## What it does
- sorts files into folders by type and month: `Images/2024-05/photo.jpg`
- finds duplicates by content (sha256), not by name
- extra copies go to `_duplicates/`, nothing is deleted
- `--dry-run` to only look at the plan
- `undo` for the last sort

Only files right in the folder are touched, subfolders stay as they are. Hidden files and unfinished
downloads (`.crdownload`, `.part`) are skipped too.

## How to run
Python 3.9+, no extra packages.

```
git clone https://github.com/AlexLinProg/tidy-downloads.git
cd tidy-downloads
python -m tidy sort ~/Downloads --dry-run
```

## Commands

```
python -m tidy sort PATH            # show plan, ask, then move
python -m tidy sort PATH --dry-run  # only show plan
python -m tidy sort PATH --dupes    # also put extra copies to _duplicates/
python -m tidy sort PATH --by type  # only by type (or --by date)
python -m tidy dupes PATH           # just list duplicates
python -m tidy undo PATH            # put files back after the last sort
```

`-y` skips the question, handy for cron.

Example:

```
$ python -m tidy sort ~/Downloads --dupes
  invoice.pdf  ->  Documents/2024-05/invoice.pdf
  IMG_2041.jpg  ->  Images/2024-05/IMG_2041.jpg
  IMG_2041 (1).jpg  ->  _duplicates/IMG_2041 (1).jpg
  setup.exe  ->  Installers/2024-04/setup.exe

4 file(s) to move
Move these files? [y/N] y
Moved 4 file(s).
```

## How undo works
After each sort the list of moves is saved to `PATH/.tidy/last.json`. `undo` reads it and moves files back in
reverse order. If a file with the same name already appeared in the old place, undo leaves it alone and does not
overwrite anything. Empty folders made by sort get removed.

Only the last operation is kept, so it's one step back, not full history.

## Categories
They are in `tidy/rules.py`, just a dict of extensions. Want your own folder, like `Books` for `.epub` - add it there.

## Tests

```
python -m unittest
```

## What's next
Maybe a config file for own rules and an option to sort by year only. For now it works for me as is)
