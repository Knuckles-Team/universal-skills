# How to make a world film

A world film teaches by showing one small case, from a person's problem to its
solution, in one drawn world. This page holds the reasons behind the gates and
the shape of the files. `example/` holds two whole films that pass them, about a
made-up product (`example/product/`), so that anybody can build them. `example/play/`
holds one chapter of a walkthrough.

## Three formats

| Format | For | Length | Shape |
|---|---|---|---|
| **flagship** | Somebody who has never heard of the project | 115 to 155 s | Problem, place, case, result, start |
| **connector** | Somebody who uses the connected system | 60 to 75 s | The service's own real question, two places, pages that meet, an answer |
| **walkthrough** | A developer who wants to know what it does and how | 9 to 13 min | Chapters of 55 to 125 s that each stand alone, one case through all of them, a contents card, chapter marks |

The scene `contents` draws the contents card: one long root with a sign for each chapter
(`title`, `icon`, `color` in `chapters`; `case.contents` names the sentence that opens it).
It comes back before every later chapter, so end a chapter with a `pause` of 3.0.

Make a walkthrough chapter by chapter. `alone` in `script.json`, `film.json` and
`brief.json` names the one chapter that this project holds; the other chapters need only
their sign, and the card stands from the first frame. Its length, questions and rows are
checked as in the whole film.

The scene `play` tells such a chapter from data alone (`case.play`, example in
`example/play/`): a question at home, then the memory below, then home again. Every time
in it is a cue: `"gap"`, `"gap:end"`, `"gap:nobody+0.3"`. It knows

- `nodes`, `links`, `gaps` (a link that nobody wrote), `holes` (a thing that is missing),
  `tags`, `lights`, `rays`, `times` (a line of months with a light on it) and `dark`;
- `items`: what somebody takes and puts in its place, so that the fact grows out of a deed;
- `boards`: a query or its answer, line by line. Give each line `plain`: the same in
  everyday words, which stand below it while the line is new;
- `people` with `walk`, `aims` (`"lamp"` holds the lantern there) and `feel`;
- `home`: the mood of the room, and `things` that lie about in it: papers, a found part.

Let the person work with the facts: bring one, put it beside the other, hold the lantern
to the gap, try the rule on a second case. Somebody who stands and points for a minute
teaches nothing. Keep the left half for the net and the right half for the board.

A walkthrough shows only what the requirement rows call VERIFIED. Each chapter
names its rows. Code appears only as a query or its answer: large, short, and
with a visible effect on the picture.

## The brief comes first

Write `brief.json` before any picture. It answers:

- `viewer`: who watches, and what they already know;
- `problem` and `remember`: one sentence each;
- `case`: the question, the answer and what changes, from the use-case catalogue
  or the project's own demo data. When the catalogue lacks the case, say what it
  needs; do not pretend;
- `ideas`: at most three, each with the picture that shows it;
- `terms`: each new name, and the sentence whose picture shows the thing first;
- `facts`: each claim with repository, file and an exact quote;
- `counts`: what is countable, once (`{"doors": 4}`), so no sentence contradicts it;
- `proof` and `sentences` in a fact: the test that shows the claim, and the sentences
  that rest on it. A claim without a test gets `open` with the row that will prove it;
- `story`: the sentences that only tell what happens to the people and claim nothing;
- `release`: `public: true` needs every sentence in `story` or proven. Otherwise
  `public: false` with `until`. Change the sentence or prove it; never stretch a test;
- `questions`: what a stranger must be able to answer afterwards. `must` holds
  groups of words; an answer needs one word of each group.

`film_brief.py` reads the quotes in the real files and refuses what is not there.

## The script is spoken

- Begin with a person and a problem, not with the project's name. Good troubles are
  small and known to all: an order waits, the heater stops in winter.
- One question runs through the film. Ask it early, answer it, then say why.
- In the two main formats use the words of the house: page, key, door, letter. A figure of speech such as "shows
  the way back" confuses a viewer who only hears it. In a connector film use the words
  that the service itself uses for its records: monitor, incident, repository, snapshot.
- One sentence says one thing, in at most 16 words.
- Show the thing, then name it. Leave 20 seconds before the next new name.
- Say what somebody does. "Ida says yes" shows; "approval is supported" does not.
- Never repeat the film at its end. The last words say what to do next.
- Give the viewer time: a `pause` after a sentence in which something happens.
- Too long? Cut words, never speak faster.

| Do not | Do |
|---|---|
| The gateway projects capabilities over several protocols, which means every surface stays in sync. | Ida asks from the phone. The laptop shows the same answer. |

## The picture explains

![A sheet of empty boxes with small words](frames/bad-sheet.jpg)
![A diagram from the documentation with a file path above it](frames/bad-zoom.jpg)

Both frames fail. They show documentation: small words in blank boxes, a path, and
a caption that reads it aloud. Nothing acts, so there is nothing to watch.

![Two checks are ticked beside the door of a tree while a letter waits](frames/good-door.jpg)
![Facts from three places join at the roots, and a new one follows](frames/good-net.jpg)
![A person's finger approves a letter on a phone](frames/good-yes.jpg)

These pass. Cover the caption and the event is still clear.

- Every sentence has one event on one of its words: `cues.at('door', 'may')`.
- One place to look at a time. Move the camera there, then act. It is one camera in
  one world: no fade, no cut to a sheet.
- First the person does it, then the label names it. Two pages are carried, hung side
  by side and grow together; only then the net with its words appears.
- A lit frame always holds its words. When two pages say the same, both keep their words
  for a good second, then lie edge to edge. Nothing fades to make room.
- Change the place after about 20 seconds. A labelled net is the weakest picture of a
  film however well it is drawn; keep it short and let a person work in it.
- What somebody may not see is not there. A padlock tells them that something is hidden.
- The film ends where it began: the trouble is gone and the people are glad.
- At least 32 px for text, 40 px for captions, 14 words at most beside the caption.
- A real screen is shown in a device, cropped to what matters, large enough to read
  and as long as reading takes. Set its words again when a crop is too small, and
  record that in the brief under `material`.
- No picture rests longer than four seconds. Do not shake the camera to pass: the
  gate holds its breath. Let somebody do something.
- Somebody is there. A figure brings a thing, looks at what happens and shows what it
  thinks: `pose({ gaze, mood, awe, joy, sit })`. `gazeAt` turns a look to a place.
- A thing that is carried is in the hand: `node.give('front', 'page', drawing)` once,
  then `pose({ hold: { front: 'page' } })`. `node.held` says where to hand it over.
- Give a person two places and three poses in a room: walk, turn, lean, point, type.
- After a change of a figure run `world_film.py poses --out poses.png` and look at every
  pose at full size. Add each new pose of a scene to `poses.js`.
- Hair hangs behind the neck. Hair that closes under the chin is read as a beard.
- A finger that presses lies on the button at the word, and hides neither its label nor
  the text above it.
- Of several figures that greet, each greets in its own way: `greeting(i, t)`.
- No logos of other companies. Draw a symbol and write the plain name.

## What the gates measure

| Finding | Limit | Why |
|---|---|---|
| `STANDS_STILL` | 4 s, 20 % of the film | The retired films stood still for 85 % |
| `NOTHING_DRAWN` | 40 % of the picture holds drawn things | Boxes and text do not count; the retired films reached 11 to 38 % |
| `SAME_PICTURE` | difference of 9 between neighbours | A sheet with other words is the same picture |
| `TEXT_TOO_SMALL`, `TOO_MANY_WORDS`, `SCREEN_TOO_SHORT` | 32 px, 14 words, 6 words a second | A phone is a small screen |
| `WEAK_CONTRAST` | 3 : 1 on the painted pixels | Text of this size, WCAG AA |
| `TOO_FAST` | 170 words a minute in each sentence | Most people watch once; the voice slows a hurried sentence by itself |
| `CUT_BY_EDGE` | 1 s | A letter or a person standing half out of the picture looks like a mistake; walking in or out is fine |
| `SIGN_TIGHT` | a third of the letter height | A name that touches the edge of its sign looks like a mistake |
| `TEXT_OVER_EDGE`, `TEXT_COVERED`, `FACE_COVERED` | 0.6 s | A word cut by its box or a face behind a page or an arm looks careless |
| `FLOATS_BESIDE` | 1.2 s | Give it to the hand with `node.give` and `pose({ hold })` |
| `SAME_POSE` | 8 s | A figure that is seen acts: it looks, points, types, sits, is glad |
| `UNDER_CAPTION`, `MACHINE_WORDS` | none | Paths, ids and tool names are not for viewers |

Repair the film, never the limit.

## The files of a project

- `script.json`: `sentences` with `id`, `shot`, `text` and `pause`; a walkthrough adds
  `chapters` with `id`, `title`, `from` (a sentence) and `rows`.
- `film.json`: `title`, `logo`, `pictures` (screens with `size`, `crop`, `smallest` text
  height, `words`, `patches`), optional `scenes` in order, and `case`: person, customer,
  question, `systems` (the houses), `net` (facts, links, the rule), letters, doors,
  `start` (one command). Every cue is `[sentence, word]`. `words` lets the case say a word
  of a scene in its own way: `{"guarantee": "warranty"}`.
- Scenes of the library: problem, promise, ask, door, gather, roots, answer, yes, after,
  doors, start play one case (`example/`); cold, memory and own play a house and its
  memory (`example/home/`, with `case.family`), named in `scenes`. They hold no names. A new kind
  of event is a new scene module that
  takes its words from `case`; it must be a pure function of time.
- The project brings its logo and its font as `font.woff2`. Without a font the film uses one
  of the host. Screens may be real pictures or drawn ones, as in the example.

## Cold viewers

The gates cannot tell whether a stranger understands. `cold_viewer.py pack` makes a
folder for each of three viewers:

| Folder | Sees | Is asked |
|---|---|---|
| `mute` | pictures without a word | the questions of the brief: trouble, help, course, end |
| `words` | the spoken words alone | the same questions |
| `look` | the pictures as they are shown | four marks with reasons, and the weakest pictures |

Each starts in a new session and has seen nothing else. A small model is enough for
`mute` and `words`; give `look` to a strong one. The maker is never a viewer, and a
made-up answer is worth less than none.

A wrong answer shows which sentence or picture failed: repair that one. `look` is a hard
judge. Use its list of weak pictures, and pass its marks on as they are; under four, the
owner of the film decides, not its maker.

## Connector films from a case file

A connector film needs no drawing by hand.

1. **Find the pair.** Two connectors fit when both declare the same key contract:
   `git grep -h '"contract"' -- '*connector_sources.py'` in each repository shows them. Take
   a question from one of them (`### CQ-1 ...` in `specs/*/spec.md`) that the other one helps
   to answer. The same contract is not enough: run both records through its key function and
   compare. A book never meets a game, and a machine named by its hardware address never
   meets one named by its host name. No pair, no film.
2. **Find the reason.** Take the question as the person asks it who runs the service, and say
   in the first sentence why: a server goes off tonight, an alert wakes somebody. The answer
   comes from the two records alone. Never turn the question into a picture from another
   world: a secret is not a key under a mat, and a monitor is not a lamp in a window. Where
   the person lives or works may be any room; what they ask, get and do is the real use.
   `NO_USE_CASE` refuses a story whose question, answer, thing or card does not come from the
   named question and the records, or a page that shows a field which no source or tool has.
   **Keep the question open.** The answer may not stand on the first card or in the first
   sentence, or the viewer knows it before anybody asks: a card "Order Desk" and the answer
   "The Order Desk" make no film. Ask for what only the other service knows, such as what the
   thing is for, whether it is still in use, or who looks after it. The same check refuses it.
   Avoid words that only the operators of a service know: "two secrets for this repository",
   not "the mount of this repository".
   It compares words; whether the action in `after` is possible, read in the tools yourself.
   Read how the two records become one (the contract, and the test of the link): `same` may
   name only those signs. The film shows a title and one more sign, such as a year.
3. **Check the keys.** The film says that each door has its own key. Name in `keys` only the
   places whose read really needs one. The partner must have one, since the film shows its
   key turning; if the first place is open, the film says so for the partner alone.
4. **Write the case.** Copy `references/example/connector/case.json` and change it:

| Field | Holds |
|---|---|
| `connector`, `with` | the two repositories |
| `question` | the number of a cross-connector question, and its spec folder if two specs use the number: `CQ-2 connector-content`; `questionFrom` names the repository when it is the partner |
| `sources` | optional: which source a system reads when more than one carries the key |
| `contract` | the key contract that a source of both declares in `connector_sources.py` |
| `keys` | the setting in each README that holds the system's own key |
| `person`, `item`, `wish` | made-up people and things, never the name of a real book, film or firm; `wish` is a tag of one or two words; `item` is one of the two records, never a stand-in, and `thing` is the plain word for it; `becomes` is a symbol that the answer puts on it, and `done` a tag that says what the person changed; `mark` is the second sign of sameness, such as a year. When the key is one sign only, such as a number or an address, set `signs` to 1: both pages then show the mark alone |
| `furniture` | what stands in the room: only what belongs to the story, since everything else draws the eye. With nothing to tell, `["picture", "shelf", "sideboard", "plant"]`. A room that is too bare fails the gates: put one large piece at the left wall (`bookcase`, `coats`, `bike`, `boxes`, or the `armchair` with its `lamp`), a `shelf`, and two or three more on the right |
| `shows` | for each system the record that is on the screen: `record` (its name), `source` (the source that holds it, or `tool:<name>`), `field` (a field that is really declared), `says` (what stands there, made up) and `draws` (the drawing of its kind: monitor, ticket, dashboard, container, snapshot). The card, both pages and the walls of both houses show it. The drawings are our own in `records.js`; never copy a screen or a logo |
| `spoken` | optional, in a place or a system: how the voice says the name, as a respelling (`list monk`) or as phonemes between slashes. Captions keep the written name |
| `ending` | the last picture shows what changed: `note` (the person changes the record, needs `done`), `take` (the person takes the thing along), `sit` (the thing on the lap, needs `armchair`), `cheer`, `call` (a phone call), or `listen` (headphones, the book closed on the table; needs `armchair` and `table`) |
| `grave` | optional, `true` when the answer is bad news: the person looks worried, and no tick appears. Use it with the ending `call` or `note` |
| `room`, `house` | optional colours of the home, and for each system the kind of house |
| `stage` | how the home is set: `mirror`, `place` of the card (`wall`, `screen`, `easel`), `view` (`window`, `door`, `round`), `sky` (`evening`, `morning`, `rain`, `snow`) and how the pages `hang` (`level`, `up`, `down`). `fill` deals these out, so that two neighbours in a series never look alike; a story overrides single ones |
| `cues.differs` | optional: the word of `join` at which the two values on the pages light up because they are not the same. Use it when the answer is that two places disagree; a story gives its own `join` and `differs` |
| `systems` | first the connector, then its partner: the plain name and a drawn `kind`; what each place knows comes from `shows`; no logo |
| `asks`, `bubble`, `reply`, `say` | the words; `where` and `after` are story only and claim nothing: in `where` the signs of both places appear, in `after` the ending plays |
| `cues` | the word of `home`, `same`, `join` and `after` at which the picture acts |
| `proof` | for `read`, `key`, `join` and `answer` the test that shows it, in one of the checkouts; without all four the film stays private |
| `summary`, `check` | one sentence for the page, and what a stranger must be able to answer |

Symbols, colours, hair, furniture and endings come from the library. An unknown name is refused, and the message
lists all that exist.

5. **Make the storyboard, and then the film:**

```bash
python scripts/film_series.py write --case case.json --root one-mcp=../one --root two-mcp=../two --assets assets --draft --project draft
python scripts/film_series.py board --project draft --voice "--engine local --engine-model voice/model.onnx --engine-voices voice/voices.bin"
python scripts/film_series.py run --list series.json
```

`write --draft` and `board` make `draft/storyboard.png` with one still for each sentence.
The storyboard also says how long the film is, and the brief check refuses a length outside
the format: then make a sentence longer or shorter. Run `film_gates.py --project draft` as well: it needs
two minutes and finds what a still cannot show. Look at each still in `draft/stills` at full size and show the storyboard to the owner
**before** anything is rendered. `run` then takes each case of a list
(`references/example/connector/series.json`) through voice, checks, gates, render, viewer
packs and release files, and stops at the first step that fails. `assets` is a folder with
your `logo.png` and `font.woff2`. `loads` names the results of the
last load of all sources, and nothing else says whether a connector has proof. It is JSON:
`{"columns": ["source", "result", "detail"], "rows": [["<connector>/<source>", "loads", ""]]}`.
**No film without proof:** every declared source must say `loads`. One with a fault, or one
that still waits for a setting, refuses the film. `price.json` holds the seconds of each step; add what the viewers
cost with `note`.

Defaults of a connector film: 60 to 75 seconds, and one file on the web, 720p at about
6 MB, so that about 120 of them fit on one site. The full size stays in the release only.

### Many films from short stories

For a list of connectors write only the stories, in one file (`references/example/connector/stories.json`),
and once the places (`places.json` beside it): plain name, sign, own key, and the form of key that
its records make for each contract.

```bash
python scripts/film_series.py fill --stories stories.json --places places.json --out cases --root one-mcp=../one --root two-mcp=../two
```

`fill` finds a partner that can really meet, the declared question, the sentence for the sign
of sameness, colours, room, houses and the questions for a stranger. By hand stay the reason,
the question, the records with their mark, the answer and the ending. Give every story another
reason, room and person; two films about the same pair ask two different things; a title, a person or a thing used twice is refused. The
answer may say only what the two records hold. Then `write --draft` and `board` each case,
and show the storyboards before anything is rendered.

## Publishing

`film_release.py` (the last step of `build` and `run`) writes everything that belongs to a
film into one folder: `final.mp4`, `final-720.mp4`, `captions.vtt`, `poster.jpg`,
`poster-play.jpg`, `audit.jpg`, `digest.json` and the record `player.json` with the SHA-256
value of each. These files are the assets of one release `film-<version>` of the project.
The repository keeps only the files in `repository/`, as `docs/video/`.

For a film of your own write `text.json`: `title`, `summary` and `scenes`, each with a
`title`, what is `seen`, and `to`, the last sentence of that scene. It becomes the text
version. The captions and the spoken words come from the script.

- Never begin the tag with `v`: package releases start on `v*`, and `video-1.0.0` matches.
  The digest check of the hosting rule also refuses a tag that starts any other workflow
  (`FILM_TAG_STARTS_WORKFLOW`).
- Do not let a page play the release asset. Its type is not a video type and its address
  ends after minutes, so a paused film stops. The site copies the files in `served`.
- A film may show a version that is not out yet. Then a line that is visible without a
  click names that version and the one to install today. The line has one place: the film
  list of the site.
- The end frame is the poster. Look at it at the size of a card.

## Tried and dropped

| Tried | Why not |
|---|---|
| Sheets from the documentation, with a zoom | Nobody acts; the picture stood still for 85 % |
| Cross fades between pictures | Two half pictures at once, and the viewer loses the place |
| The diagram first, a person beside it | 35 seconds of nearly one picture; the look viewer named it as the weakest part |
| A lock on what somebody may not see | It gives away that something is there |
| A faster voice to save seconds | Sentences over 170 words a minute were noticed at once as hurried |
| Round after round for better marks | Each costs a render and three viewers, and moved little after the first |
| A raised finger, a walk through another person, a page beside the hand | Small, yet the viewers named each of them |

## Cost

Measured with six processes: voice 1 to 2 minutes, gates 1 to 2 minutes, stills seconds.
The master takes the longest; `world_film.py film` prints its own time.
The drawing library is done: a further film needs a brief, a script and a case file, and
work on pictures only when it needs a scene that does not exist.
