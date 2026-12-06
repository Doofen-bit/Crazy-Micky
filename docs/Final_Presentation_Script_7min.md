# Stress Atlas: 7-minute final presentation (website only)

**Date:** Monday, December 7, 2026 · **Limit:** 7 minutes, all members speak · **Target:** about 6:40
**Present from:** https://doofen-bit.github.io/Crazy-Micky/ (no slides; follow the instructor's tips)

| Part | Speaker | Topic | Time |
|---|---|---|---|
| 1 | Yixuan Du | Purpose and the experiment | 0:00–1:35 |
| 2 | Jinyu Zheng | What the data show (the story through the four views) | 1:35–4:10 |
| 3 | Yi Yao | Design choices and how the website is built | 4:10–6:10 |
| 4 | Yixuan Du | Takeaway | 6:10–6:40 |

**Yixuan drives the laptop for the whole talk.** Lines marked ▶ are actions on the website, not words to say. The others speak while Yixuan clicks. If a click misbehaves, keep talking and move on; the next ▶ step still works.

---

## Before you start (Yixuan, 2 minutes before)

- Chrome, full screen (F11), zoom 90%, the website scrolled to the very top, **Reset all** pressed.
- Hover once over the 3D brain so it is rotating.
- Second tab: the local backup (double-click `start_explorer.cmd` → http://localhost:8000) in case the Wi-Fi fails.

---

## Part 1 · Yixuan: purpose and the experiment (0:00–1:35)

> ▶ The site is at the top. Point at the title and the line "Made for readers with no biology background".

Hi, we are Yixuan, Jinyu and Yi Yao. This is **Stress Atlas**. It is made for people with no biology background, and it helps answer one question: after the same stress, why do some mice bounce back while others don't, and what changes in their brains, where, and at what time of day? It is built on a real public experiment from 2024. Let me walk you through it with these pictures.

> ▶ Scroll down to "The experiment in 30 seconds". Point at each picture as you mention it.

**Stress.** For fifteen days, a small test mouse was briefly attacked by a bigger, aggressive mouse, and then lived next to it behind a clear wall. Control mice were never attacked.

**Sort.** Then came a social test. An unfamiliar mouse sits in a mesh box. **Resilient** mice still walk up to it. **Susceptible** mice hide in the corners, which is a depression-like behaviour.

**Sample.** The researchers took brain tissue at four times of day: two while the lights are on and mice rest, two after lights off, when mice are active. They sampled two regions: the **SCN**, the brain's master clock, and the **habenula**, which reacts to bad experiences.

**Measure.** Finally, RNA-seq counted how active about forty-six thousand genes were in each sample.

> ▶ Scroll a little to the green "Our question" box.

So our question is: which genes differ between these groups, and does that depend on the brain region and the time of day? Jinyu will show what the data say.

---

## Part 2 · Jinyu: what the data show (1:35–4:10)

Thanks. Our data are 93 brain samples from 47 mice. For every region and every time of day, we compared the groups gene by gene with a standard method called DESeq2. That gives 24 comparisons. A gene counts as **changed** when the difference is both big enough and statistically confident. Let's follow the story.

> ▶ Click the story button **"1 When and where do genes change?"** (the page scrolls to View 1).

View 1 is a grid: two brain regions, which you can see on this 3D brain, by four times of day. Each number counts the changed genes between resilient and never-stressed mice. Look at the **ZT16** column, early in the night: **779** changed genes in the clock region and **225** in the habenula. At the other times there is almost nothing.

> ▶ In "Which groups to compare", choose **Susceptible vs control**. Wait two seconds, then switch back to **Resilient vs control**.

If we compare susceptible mice with controls instead, the night-time peak almost disappears. So the big difference belongs to the mice that coped.

> ▶ Point at View 2 (the volcano plot, to the right of View 1).

View 2 opens that clock-region box at ZT16. Every dot is one gene. Red dots at the top are **more active** in resilient mice, blue dots at the bottom are **less active**, and further right means more confident.

> ▶ Click the story button **"2 Follow one gene through the day"** (scrolls to View 3).

Step two picks the most confident gene, **Kcnk2**. It codes for a potassium channel that helps set how easily neurons fire. View 3 shows every single mouse. At ZT16, the triangles, the resilient mice, sit clearly above the grey circles, the controls. That is about twice as active.

> ▶ Click the story button **"3 What do the changed genes do?"** (scrolls to View 4).

Finally, View 4 asks what the changed genes do. The top process, **regulation of membrane potential**, contains **63** changed genes, where chance alone would predict about **23**. Its genes now light up in the volcano plot. Yi Yao will explain how we designed and built this.

---

## Part 3 · Yi Yao: design choices and how it is built (4:10–6:10)

Thanks. Our audience is not biologists, so every design choice tries to make the data readable without a lecture.

> ▶ Scroll up so View 1 and the 3D brain are visible.

In View 1 we print the number in every box, so colour is never the only cue. We added this see-through 3D brain because most people have no idea where a "clock region" is. It is also an interaction. If I click the habenula…

> ▶ Click the green **Hb** dot on the 3D brain (or the "Hb · habenula" button beside it).

…every view switches to the habenula, and our selected gene stays selected. That is the linking: one shared state drives all four views.

> ▶ Point at View 2, then View 3.

After feedback from Professor Gu, we turned the volcano plot sideways, because for most people **up should mean more**. In View 3 we use plain counts instead of a log scale. We zoom the axis to the data, but add this break mark, so we don't hide that it doesn't start at zero.

> ▶ Point at View 4 and its line legend.

View 4 is our node-link diagram. Red and blue show the direction of change. Line thickness shows how strong the evidence is: thick lines come from mouse experiments, thin lines are indirect. We chose a fixed two-column layout because a force-directed layout kept moving and was hard to read.

> ▶ Hover the dotted words "adjusted p" in the dark control bar for two seconds.

Any dotted word gives a plain-language definition. Technically, all statistics run offline in R and Python. The browser only loads small prepared JSON files and draws everything with D3, so this is a static GitHub Pages site with no server. We automatically test all 24 comparisons, every linked click, and phone-sized screens.

---

## Part 4 · Yixuan: takeaway (6:10–6:40)

> ▶ Scroll to the bottom section, **"The takeaway"**.

So our takeaway: **same stress, different brains, and the clock matters.** Ninety-seven percent of the gene changes in resilient mice happen at one moment, early in the night. Resilient mice show about twenty-two times more changed genes than susceptible mice. Bouncing back may be something the brain actively does, and *when* you look matters as much as *where*. The site is public, so try the guided story yourself. Thank you!

> ▶ Leave the takeaway on screen for questions.

---

## If you are running long

- **Cut first:** Yi Yao's glossary sentence, then Jinyu's switch back to resilient (leave it on susceptible and click "Reset all" before step 2).
- **Never cut:** the purpose sentence, the ZT16 numbers, the brain click (linking), and the takeaway.

## Likely questions (who answers)

- **Why a volcano plot, and why sideways?** (Yi Yao) It shows "how big" and "how sure" for all ~16,000 genes in one picture. Lay readers expect up to mean more, so up-regulated genes go on top.
- **Isn't a zoomed axis misleading?** (Yi Yao) It can exaggerate, so we mark the break and say so in the caption. Individual mice are always shown, so the spread is visible.
- **What does the line thickness mean exactly?** (Yi Yao) It shows the evidence type in Gene Ontology: a direct mouse experiment, a direct but inferred link, or indirect via a more specific process. It is not effect size and not causation.
- **What does "changed" mean statistically?** (Jinyu) Adjusted p < 0.05 and at least about 1.4× up or down. The adjustment corrects for testing ~16,000 genes at once.
- **Is ZT16 a proven time effect?** (Jinyu) No. A difference at one time but not another is a pattern, not a formal interaction test. Groups are small, 3–5 mice.
- **Did you reproduce the paper?** (Jinyu) We re-ran a standard pipeline with documented settings. The numbers differ, but the night-time, resilient-mouse pattern agrees with the paper.
- **Is the 3D brain anatomically exact?** (Yixuan) It is a schematic. The positions are approximate, after the Allen Mouse Brain Atlas, and the page says so.
- **Is this the same work as your Genomics project?** (Yixuan) Same public dataset, used with both instructors' approval. Genomics grades the biological analysis and interpretation. InfoVis grades the audience, tasks, visual design, interaction and the website. Our cross-course statement lists who did what.
- **How did you use AI?** (Yi Yao) Codex and Claude helped draft code and text. We reviewed, tested and can explain every part; AI_USAGE.md in the repository lists it.
