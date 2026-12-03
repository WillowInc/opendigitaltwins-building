---
name: ontology-sample-diagram
description: Add or update a diagram in the Willow ontology Samples (WillowInc/opendigitaltwins-building, Samples/*.md and Samples/Images/*.png). The diagrams are rendered by small Python scripts, not drawn by hand, and this skill carries the house style, a starter script, and the checks that keep a picture true to the DTDL. Use it whenever someone wants to update the ontology samples, add a sample or example for a modeling pattern, redraw or fix a sample image, change an arrow or relationship direction in a sample, add a box or point to a sample diagram, or document a new modeling standard in the Samples, even if they only mention the markdown and never say "image". Also use it when a modeling change leaves a Samples picture stale. Not for changing DTDL model files, and not for STP validations or skills in RulesLibrary.
---

# Ontology sample diagrams

The Samples folder of the ontology repo (`WillowInc/opendigitaltwins-building`) is where Willow's modeling standards are shown to people: each section of `Samples/*.md` has a diagram and a numbered list explaining it. People model customer buildings from these pictures, and STP validations and skills take relationship direction from them, so a wrong arrow here turns into wrong twins and wrong rules elsewhere.

The diagrams are generated. Each one has a Python script that draws it with Pillow, so a change is a code edit and a re-render, reviewed as a diff. There is no drawing tool and no source file other than the script.

## How the files fit together

| File | What it is |
|---|---|
| `Samples/NN-Topic.md` | The prose. Each section has `![Name](Images/Name.png)` followed by a numbered list. |
| `Samples/Images/Name.png` | The rendered diagram. Committed, because GitHub shows it in the markdown. |
| `Samples/Images/Source/Name.py` | The script that renders `Name.png`. Same name as the image. |

Run a script from the repo root. It writes the PNG next to the others:

```
python Samples/Images/Source/Name.py
```

It needs only Pillow (`pip install pillow`).

Only the diagrams drawn or redrawn since October 2026 have a script. The older ones are PNG or JPG files with no source. List `Samples/Images/Source/` to see which is which.

## Workflow

### 1. Start from the latest main

Work in a checkout of `WillowInc/opendigitaltwins-building`, on a new branch cut from a freshly fetched `origin/main`. The Samples change often, and a stale checkout means redrawing a picture that has already moved on. If the user has already put you on a branch or in a worktree for this change, stay there, and check it is not behind `origin/main` for the section you are touching.

### 2. Find the section and its image

Open the `.md` section being changed and note the image name. Read the whole section, and any section it points to ("see Where Zone Air Points Belong above"), because the numbered list and the picture have to say the same thing after the change.

Then check `Samples/Images/Source/` for a script with that name.

- **Script exists:** edit it.
- **No script (a legacy image):** write one. Look at the existing image, reproduce what it shows in a new script, then make the change. Tell the user the whole picture is being redrawn in the current style, because the diff will replace the image, and ask before dropping anything the old picture showed.
- **New diagram:** copy `assets/diagram_template.py` from this skill to `Samples/Images/Source/<Name>.py`. Name it like its neighbours: topic, then `-ExampleN` (`HVACDuctHeater-Example1`, `Metering-MakeupWater-Example1`). For N, take the next number after the highest existing example of that topic. The template names its output after its own filename, so the rename is all it needs. Give the new section a heading that names the pattern the way its neighbours do ("Duct Heater with No Terminal Unit"), and put it next to the sections it is closest to.

When the request is "same as an existing example, but…", start from that example's script and keep its boxes, so the two read as a pair. Leave a box out only when it would be wrong for the variant, and say which you left out and why.

### 3. Check every relationship against the DTDL before drawing

A diagram is a claim about the ontology. Before drawing or changing an arrow, look up every model that will be a box. The model files are deep under `Ontology/` in folders with spaces in their names, and most relationships are declared on an ancestor, so use the lookup script bundled with this skill instead of searching by hand:

```
python .claude/skills/ontology-sample-diagram/scripts/show_model.py HotWaterDuctHeater "Heating Coil" HVACZone
```

For each model it prints the file, the chain of models it extends, and every relationship it can be the source of: the name, the target, which ancestor declares it, and the allowed substance values. A name that matches nothing lists the models whose names contain it, which is how to find the real spelling (`DischargeAirFlowSensor`, though the box says "Discharge Airflow Sensor").

Confirm four things:

- **The models exist.** The text on a box is the model's name with spaces.
- **The relationship exists on the source model or one it extends**, and its target allows the model at the other end. `isPartOf` on an asset targets Asset, for example, so an asset cannot be part of a space.
- **The substance is allowed for that source.** The list differs by model: an HVAC Zone can only be fed air substances, while equipment can be fed water, steam, electricity and more. Use a value exactly as the script prints it.
- **The direction is right.** Read every arrow as a sentence, source first: "HVAC Zone isFedBy Duct Heater". The arrowhead points at the target, the thing doing the feeding or the whole a part belongs to. So air flows AHU → box → zone, and the arrows point zone → box → AHU. This is the easiest thing to get backwards, and the one that matters most downstream.

The DTDL cannot settle direction for the most common arrows. `isFedBy`, `isCapabilityOf`, `servedBy` and `hostedBy` have no target (the script shows "any twin"), so the ontology allows them between any two twins, either way round. For these the authority is the Samples themselves: find the existing section that shows the same pattern (Asset Components for a coil and its valve, Where Zone Air Points Belong for zone points) and follow it. In the report at the end, cite that section for each such arrow, and say so when no existing section covers it, because then the new diagram is setting the standard and a reviewer needs to know.

Where two models both fit a box (a general one and a more specific one), use the one the neighbouring sections use for the same thing. If nothing settles it, pick one, and tell the user which other model you considered.

If the user's request contradicts the DTDL or another Samples section, stop and say so with the model file quoted. Do not draw a relationship the ontology does not allow.

### 4. Draw

Keep the house style, so every diagram reads the same way:

- **Box colour is the twin's kind**, from the legend: Space, Asset, Capability, Agent, Document, Event, Collection, Building Component. Use the colour constants; do not add colours.
- **Every arrow has its relationship name as a label** (`isFedBy`, `isPartOf`, `isCapabilityOf`, `includedIn`, `hostedBy`, `servedBy`). Add the substance on its own line where it matters: `isFedBy\n(substance: SupplyAir)`.
- **Capabilities sit in a column beside their twin**, joined by one bracket and one `isCapabilityOf` arrow (`capabilities_of`).
- **Several twins with the same relationship to one target share a bus** and one arrowhead (`related_up`, `related_down`).
- **Numbered black callouts** mark the things the numbered list explains. Callout 3 is item 3.
- **The legend goes at the right edge**, clear of every box.

The helpers in the template cover most layouts. Positions are plain pixel coordinates: `box(cx, cy, text, colour)` takes a centre and returns its edges, and the helpers work from those. Lay boxes out on a grid (the existing diagrams use roughly 420 px between columns and 290 px between rows) and widen `W` or `H` when it gets tight, moving the legend with it. Write a one-off helper in the script when a layout needs one; the scripts are deliberately self-contained, one per image, so a change to one diagram cannot disturb another.

Keep the docstring at the top of the script current. It says in a few sentences what the diagram shows and why, and is what a reviewer reads first.

### 5. Render and look at it

Run the script, then open the PNG and actually look at it. A script made from the template prints a warning when text is too big for its box, and that is the only thing it catches; everything else about drawing by coordinates fails silently, so check for:

- text running outside or touching its box (make the box wider with `w=`, or break the line)
- a label sitting on a line or on another label
- a callout covering text or an arrowhead
- a line passing through a box it is not connected to
- the legend overlapping the drawing, or a wide band of empty canvas (trim `W` and move the legend in)
- every arrowhead on the end the DTDL check said it should be

Fix and re-render until it is clean. When changing an existing diagram, compare against the committed image before overwriting it. A script made from the template takes an output path for this (`python Samples/Images/Source/Name.py preview.png`; delete the preview afterwards). The scripts written before the template do not, and their helpers have slightly different names (`fed_by_up` where the template has `related_up`), so read the script you are editing before reusing a call from another.

### 6. Bring the markdown in line

Update the numbered list under the image so it matches the picture one for one: a callout for every item, and no callout without an item. An item about what not to model still gets a callout, placed on the twin it concerns, as the duct heater example does for the box that has no relationship to the zone. Renumber both if an item is added or removed.

Write the items the way the existing ones are written: name the twins, state the relationship as a sentence ("The HVAC Zone isFedBy the Duct Heater"), and say why. Where a pattern is easy to get wrong, say what not to do.

Then search the other `Samples/*.md` files for the same pattern. A rule shown in one section is often restated in another (zone air points, coil and valve components, fan groups), and both need to agree. Where an older section describes in words what the new diagram now shows, add a short pointer to the new section, and list that edit in the report so the reviewer sees it.

### 7. Commit and open a draft PR

Commit the three things together: the `.md`, the `.png` and the `.py`. A PNG without its script cannot be changed by the next person, and a script without its PNG does not show on GitHub.

Use a `Samples:` subject line that states the modeling rule, as the history does ("Samples: Duct Heater and the HVAC Zone"), with a body explaining the change in terms of twins and relationships.

Open the PR in `WillowInc/opendigitaltwins-building` as a draft. The repo's code owners are `@WillowInc/dtdl-maintainers`, and the Samples are the published standard, so a person reviews before it merges. If the same change also needs STP or skill updates in RulesLibrary, that is a separate PR in that repo; link the two.

## What to tell the user at the end

Show the rendered image, list each relationship in it as a sentence with the model file that backs it (and, for a relationship with no target, the Samples section that sets its direction), quote the numbered list as it now reads, and give the PR link if one was opened. Say plainly if anything could not be confirmed, and list the choices you made that the request did not settle, such as which of two models you used or a box you left out.
