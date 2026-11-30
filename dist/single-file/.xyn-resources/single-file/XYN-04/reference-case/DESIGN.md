---
name: Harbor Line advisory
colors:
  canvas: "#FAF6EF"
  text: "#202624"
  muted: "#495452"
  accent: "#08463F"
  on-action: "#FFFFFF"
typography:
  title:
    fontFamily: system-ui
    fontSize: 3rem
  body:
    fontFamily: system-ui
    fontSize: 1rem
spacing:
  sm: 0.5rem
  md: 1rem
  lg: 2rem
---

# Harbor Line advisory

Use warm canvas and dark text to evoke a posted transit notice. A dark green action marks access to replacement bus details. The title names the affected station and the lead gives the closure window. Keep two columns only while both stop addresses and directions fit. Reflow according to content order, so the most useful answer remains close to the heading on small screens.

Use the `text` and `muted` roles on `canvas`. Use `on-action` on `accent`. The native disclosure summary identifies the revealed timetable and its focus ring is visible against the canvas. Opening it reveals content immediately. Status uses plain text with times and directions.
