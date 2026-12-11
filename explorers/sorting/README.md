# Sorting activities

`../card-sorter.html` shows one tab for each activity in `index.json`. Each activity is its own JSON file in this folder, so adding one means adding data and no code.

## index.json

```json
{ "decks": [
  { "id": "poverty-from-space", "title": "Poverty from Space", "blurb": "One line under the tab name.", "file": "poverty-from-space.json" },
  { "id": "urban-heat", "title": "Urban Heat", "blurb": "", "file": null }
] }
```

A tab with `"file": null` shows "Soon" and a short notice. Give it a file when the activity is ready.

## An activity file

| Field | What it does |
|----|----|
| `id`, `title` | Must match `index.json` for the id. The title is the heading. |
| `prompt` | The task, shown under the title. A blank line starts a new paragraph. |
| `mode` | `"classify"` (fixed groups, checked against the answer) or `"cluster"` (students make their own piles, no answer key). |
| `bins` | For `classify`. A list of `{ "id", "label" }`. |
| `rounds` | A list of rounds, each with `short` (the button text), `title`, `instructions` and `cards`. A single round is fine. Rounds unlock one at a time. |
| `askRule` | `false` hides the "what rule did you use" box. It is on by default. |
| `debrief` | Text shown after the last round. |
| `discussion` | A list of questions shown at the bottom of the activity, each with a box for the student's answer. The answers are saved in the browser and added to "Copy my results". Leave it out for no questions. |
| `placeholder` | `true` shows a "sample activity" tag. Remove it when the real tiles are in. `placeholderNote` changes the tag text. |
| `nodeTypes` | For graph cards. A map such as `{ "park": { "label": "Park", "color": "#2f9e44" } }` that sets the name and color of each kind of dot. |

## A card

```json
{ "id": "t01", "title": "Tile 1", "image": "poverty-from-space/tile01.jpg",
  "alt": "Describe the image for screen readers.",
  "label": "poorer", "note": "Optional text shown if a student gets this card wrong.",
  "values": { "Median income": "$32,000" } }
```

- `image` is a path relative to this folder. Use about 400 pixels across.
- `values` is optional, for table-style cards, and can be used with or without an image.
- `label` is the id of the correct bin. Leave it out in a `cluster` activity.
- `details` is optional and is shown in the detail pane on the right but not on the card.
- `graph` makes the card a small graph. Select it and the pane on the right draws it larger, and selecting a dot shows its information.
- A card with `"placeholder": { "kind": "dense" | "sparse" | "mixed", "seed": 1 }` and no image is drawn in code. This is only for testing.

## What is saved

Each student's progress is saved in their own browser, so they can leave and come back. Nothing is sent anywhere. The "Copy my results" button gives them text to paste into Canvas or an email.

## A graph card

```json
{ "id": "s01", "title": "School 1",
  "graph": {
    "center": "s",
    "nodes": [
      { "id": "s", "type": "school", "label": "School 1", "values": { "Grades": "K-5" } },
      { "id": "n1", "type": "park", "label": "Park", "values": { "Distance from school": "0.3 mi" }, "note": "Optional text." }
    ],
    "edges": [ ["s", "n1"] ] },
  "label": "lower" }
```

- `type` must be a key in the activity's `nodeTypes`, which sets the color. Dots of the same type share a color.
- `center` is the big dot in the middle. If it is left out, the first node is used.
- Positions are worked out automatically. To place dots by hand, give every node `x` and `y` between 0 and 1.
- Keep graphs to about 20 dots or fewer so they stay readable at card size.
