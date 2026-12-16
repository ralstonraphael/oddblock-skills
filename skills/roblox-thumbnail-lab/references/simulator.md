# Make a local Home preview

The agent should build and check this preview when the user asks for a simulation. The creator can also run it directly. The builder uses Python 3.9+ with no extra packages. The finished file opens offline in a modern browser. No accounts or credentials are needed.

1. Make a new project folder outside the skill. Copy the chosen PNG/JPEGs there. Place a UTF-8 file named `brief.json` next to the images. Replace the sample titles and filenames below. Relative paths may point into subfolders inside that directory.
2. From the skill folder run `python3 scripts/build.py /path/to/brief.json /path/to/Home.html`. On Windows use `py -3` in place of `python3`. The output directory must exist. Use a fresh output filename each run so you preserve earlier versions.
3. To fill missing peer images from Roblox, add `--fetch` to that command. This flag sends only the public universe IDs to Roblox and retrieves public thumbnail images. No artwork leaves the computer. Omit it for a fully offline run. Preview locally before sharing a file containing reference art.

Minimal offline example with a single candidate and comparison game:

```json
{
  "game": "My Game",
  "covers": [{"name": "Close-up", "file": "cover.jpg"}],
  "peers": [{"name": "Sibling game", "covers": ["reference.jpg"]}]
}
```

Example with a control, multiple concepts, square icons and local peer images.

```json
{
  "game": "My Game",
  "covers": [
    {"name": "Last slice", "file": "near.jpg", "control": "current.jpg"},
    {"name": "Reward", "file": "reward.png", "control": "current.jpg"}
  ],
  "icon": {"file": "square.png", "control": "old-square.png"},
  "peers": [
    {"name": "Pizza Dash", "covers": ["pizza.jpg"], "icon": "pizza-icon.png", "group": "Direct peers"},
    {"name": "Another game", "covers": ["peer/a.jpg", "peer/b.jpg"], "icon": "peer/icon.png", "group": "Adjacent games"}
  ]
}
```

- Provide at least one wide candidate. Omit missing keys. A control is an existing image for comparison. Without a control, that card stays fixed. Missing icons are skipped. If only designing an icon, supply an existing wide cover for the Home context and switch to Icons. For a review without peers the lineup still works, but glance tests require at least one peer of that shape.
- Each peer is one game. Its `covers` are rotated on shuffle. A group's first entries appear first. Choose relevant peers for the actual brief. Use the game's **universe ID** for [thumbnail retrieval](https://create.roblox.com/docs/cloud/reference/domains/thumbnails) and the **place ID** from the public game URL for the optional link. For optional fetching, set the peer's `universe` field and optionally its `place` field. Store IDs as digit strings. Verify the name and place on the Roblox page. Do not guess IDs.
- The optional fetch requests up to four 384×216 covers per game and, with a candidate icon, 150×150 icons. It only fills missing media. Check warnings for pending images, network limits, or bad IDs. If blocked, use authorized local comparison images. A missing image is never evidence about performance.
- For speed, use 384×216 or 768×432 peer copies. The builder embeds local files (12 MiB limit per image). Use sRGB, 16:9 wides and square icons. Open the result and check for broken images, unexpectedly cropped faces and fit in narrow and wide windows.

## Prelaunch reviews

Run `python3 scripts/build.py brief.json Review.html --alias Demo` to replace the project title and variant labels before generating HTML. Use an approved alias and a neutral output filename. The option also removes comparison place IDs and replaces custom group names. The simulator keeps public peer names. Check the peer list for private entries, and leave out any unreleased game.

The alias does not obscure the pictures, remove embedded image metadata or hide a name printed in the artwork. Use reviewed, metadata-free copies of images meant for the recipient. Inspect the generated HTML, saved grid and visible preview. **Art only** hides labels visually while retaining the underlying page data. Never distribute a client preview as a generic example.

## Controls

Choose a design or show all. **1–9** selects a cover. **0** shows all. **V** toggles New and Control without shuffling. **S** changes neighbors and position. Click a card to enlarge it or inspect another version. Use Phone, Dark, Art only and Save grid for review. The simulator approximates Home. Ratings and placement are illustrative. For a brief attention check use Glance test, then select the numbered spot noticed first. Describe the action you expect in that spot aloud before clicking Reveal result. Escape cancels. Results stay in the browser for one round. No audio is captured.
