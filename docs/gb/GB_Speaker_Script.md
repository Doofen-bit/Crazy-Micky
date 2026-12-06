# GB final presentation: speaker script

**Course:** BIOL-SHU 261 Genomics and Bioinformatics · **Date:** Tuesday, December 8, 2026, 11:15 AM · **Length:** 25–30 minutes + Q&A
**Estimated speaking time:** 23:31 at a calm 125 words per minute (Yixuan 7:24, Jinyu 7:52, Yiwen 8:14). Pauses, pointing at figures and transitions usually add 2–3 minutes, landing at about 26–28 minutes.

**Slides:** `docs/gb/GB_Final_Presentation.pptx` (speaker notes contain this script). Each speaker advances their own slides.

**Important:** this is a draft. The course AI policy says submitted work must not be copied and pasted from an AI. Each speaker must rewrite their part in their own words, check every claim against the figures, and be able to explain it in Q&A.

## Slide 1 · BIOL-SHU 261 Genomics & Bioinformatics · Final project · Du, Zheng, Xu · Fall 2026
*Speaker: **Yixuan** · about 0:43*

Good morning. We are Yixuan, Jinyu and Yiwen. Our project re-analyses a public RNA-seq dataset to ask whether resilience to chronic social stress leaves a time-of-day-specific signature in two brain regions: the suprachiasmatic nucleus, or SCN, and the habenula. I will introduce why we chose this dataset, the question and the experimental design. Jinyu will take you through the core differential-expression pipeline we learned in class, and Yiwen will present our advanced analyses and our downstream validation proposal.

## Slide 2 · Why this dataset?
*Speaker: **Yixuan** · about 1:17*

Why this dataset? Chronic stress is one of the strongest risk factors for depression. But stress does not affect everyone in the same way: many people exposed to severe stress never develop depression. This ability to adapt is called resilience, and understanding its biology could point to ways to prevent depression, not only treat it.

Our second reason is circadian rhythm. Disturbed sleep and daily rhythms are core symptoms of depression, and many genes in the brain change their expression across the day. So the time at which you collect a sample can change what you find, yet most stress studies sample at a single time point.

This dataset is unusual: it combines a classic stress model with three groups, two brain regions and four times of day, and the authors released the raw counts. That made it a great fit for the pipeline we learned in class.

## Slide 3 · Two brain regions, one question
*Speaker: **Yixuan** · about 1:06*

The two regions were chosen for a reason. The SCN, at the base of the hypothalamus just above the optic chiasm, is the brain's master clock. It receives light information from the eyes and synchronises rhythms across the body. The habenula, deep in the dorsal thalamus, encodes negative outcomes and disappointment, and its over-activity has been linked to depression.

The original study, by Narain and colleagues in Translational Psychiatry in 2024, asked how chronic social stress changes gene expression in these two regions across the day. Our question builds on theirs: which genes differ between resilient, susceptible and stress-naive mice, in which region, and at which time of day? And is the resilient signature simply a weaker version of the susceptible one, or something else?

## Slide 4 · From social defeat to sequencing
*Speaker: **Yixuan** · about 1:30*

Here is the design. Adult male mice went through chronic social defeat stress for fifteen days. Each day, a test mouse was briefly attacked by a larger, aggressive mouse, and then housed next to it behind a perforated clear divider, so it could see and smell the aggressor without being attacked. Control mice were never defeated.

After the stress period, a social interaction test measured how much time each mouse spent near an unfamiliar mouse kept behind a mesh enclosure. Mice that kept approaching were classified as resilient; mice that avoided it, as susceptible.

Brains were then collected at four zeitgeber times: ZT4 and ZT10 in the light phase, when mice rest, and ZT16 and ZT22 in the dark, active phase. The SCN and habenula were dissected and sequenced separately. That gives two regions, times four times, times three groups: twenty-four groups with three to five mice each, as in this table.

One design point matters for statistics: the two regions come from the same animal, so they are paired, but each time point uses different animals.

## Slide 5 · Starting from raw counts, checking every label
*Speaker: **Yixuan** · about 1:12*

We started from the authors' public raw gene-count files rather than FASTQ files, which the assignment allows. There are 96 count files, each with 46,603 Ensembl genes. Before any statistics we audited the sample labels, because a wrong label silently ruins a differential-expression analysis.

Three things came up. First, the authors list three samples to exclude; we followed that, which leaves 93 samples from 47 mice. Second, a correction sheet moves one control animal, C01_E1, to ZT4. The raw files already carry ZT4, so we kept it and did not apply the correction twice. Third, for animal A15_A the two brain regions were swapped. Instead of trusting file names, we checked the content: each author-normalised column reconstructs the opposite raw file across 35,364 genes almost exactly, so we swapped the labels once. The raw files themselves were never edited.

## Slide 6 · Sequencing depth: every library usable
*Speaker: **Yixuan** · about 0:41*

Before modelling, we checked sequencing depth, a basic step from class. Every sample has between 17 and 29 million counted reads, with a median of 23 million. There are no failed or very shallow libraries, depth differs by less than two-fold, and it is not tied to any group or time point. The remaining differences in depth are exactly what DESeq2's size factors correct for, so all 93 samples can go into the analysis.

## Slide 7 · PCA: no outliers, no obvious group separation
*Speaker: **Yixuan** · about 0:53*

As a first quality check we used the in-class steps: a variance-stabilising transformation and PCA, separately for each region. Two things to notice. First, there are no extreme outlier samples, so we did not exclude anything beyond the authors' list. Second, the samples do not separate cleanly by phenotype or by time on the first two components. That is common for bulk brain tissue, where stress effects are subtle compared with differences between individual animals. It tells us that group differences must be found gene by gene, with a proper statistical model. Jinyu will now show that model.

## Slide 8 · The in-class pipeline, adapted to this dataset
*Speaker: **Jinyu** · about 1:41*

Thanks. We followed the in-class RNA-seq pipeline step by step, with a few adaptations. In class we built the count matrix from BAM files; here the counts were provided. We kept the same low-count filter: within each region and time, a gene is kept if at least one group has a median count of ten or more. Normalisation uses DESeq2's median-of-ratios size factors, estimated once per region so that all four time points are on the same scale.

Then, for each of the eight region-by-time strata, we fit a DESeq2 model with phenotype as the factor. Unlike the class example, which had two groups, we have three, so one model gives three explicit contrasts: resilient versus control, susceptible versus control, and resilient versus susceptible. That is twenty-four comparisons.

We called a gene a DEG when its adjusted p-value was below 0.05 and its absolute log2 fold change above 0.5, about 1.4-fold. That is stricter on p and looser on fold change than the class defaults of 0.1 and 1. With only three to five mice per group, a two-fold cutoff would miss most biologically plausible brain changes. Functional annotation uses clusterProfiler's enrichGO with the mouse database, as in class.

## Slide 9 · Does the negative binomial model fit?
*Speaker: **Jinyu** · about 1:05*

This is the dispersion plot for one stratum, SCN at ZT16. Each black dot is one gene's own dispersion estimate, the red line is the fitted trend, and the blue dots are the final values after DESeq2 shrinks them towards the trend. Dispersion is high for low-count genes and decreases with expression, as expected, so the negative binomial model fits these data reasonably. We checked the same plot for all eight strata.

We also ran sanity checks on every comparison. For example, reversing a contrast must flip the sign of every fold change and keep every p-value identical, and it does. Genes that DESeq2 filters out get a missing adjusted p-value, and we kept those as missing rather than treating them as zero.

## Slide 10 · Almost all DEGs appear at ZT16, in resilient mice
*Speaker: **Jinyu** · about 0:58*

Here is the big picture: the number of DEGs in all twenty-four comparisons, with up-regulated genes above zero and down-regulated genes below. Two patterns jump out. First, time matters. Almost all DEGs appear at ZT16, early in the active phase. In the SCN, resilient versus control gives 779 DEGs at ZT16, 459 up and 320 down, but only 9, 0 and 0 at the other three times. The habenula shows the same peak, with 225.

Second, the group matters. Susceptible mice barely differ from controls, with at most 18 DEGs in any comparison. So the large night-time difference belongs to resilient mice, which agrees with the original paper's main conclusion.

## Slide 11 · Does the ZT16 peak depend on our cutoffs?
*Speaker: **Jinyu** · about 0:53*

A fair question is whether this ZT16 peak is just a consequence of our cutoffs. So we recounted the DEGs under four different cutoffs. In the SCN, the night-time peak holds every time: about ninety-nine percent of DEGs fall at ZT16, and even with a strict two-fold cutoff there are 418 DEGs at ZT16 against 6 at all other times combined.

The habenula is more sensitive. With a two-fold cutoff its peak almost disappears, 20 versus 16. That tells us the habenula changes are real but small in size, which is worth keeping in mind when we interpret them.

## Slide 12 · SCN at ZT16: resilient vs control
*Speaker: **Jinyu** · about 0:47*

Let's zoom into SCN at ZT16 with the in-class EnhancedVolcano plot. The x-axis is the log2 fold change of resilient versus control, the y-axis is minus log10 of the adjusted p-value, and red points pass both cutoffs. More genes go up than down. Among the top hits are Kcnk2, a potassium channel called TREK-1; Lynx1, which modulates nicotinic acetylcholine receptors; and Chrm5, a muscarinic receptor. Several of the most significant genes relate to how neurons control their excitability, which we will see again in the GO analysis.

## Slide 13 · Habenula at ZT16: fewer, more balanced changes
*Speaker: **Jinyu** · about 0:27*

In the habenula at ZT16 there are fewer DEGs, 225, split more evenly: 101 up and 124 down. The effect sizes are smaller than in the SCN, and the top genes are different, which already hints that the two regions respond in their own way.

## Slide 14 · Consistent across individual mice
*Speaker: **Jinyu** · about 0:42*

A volcano plot shows group averages, so we also checked individual mice with the in-class pheatmap. These are the top forty SCN ZT16 DEGs, scaled per gene, with mice ordered by group: control, resilient, then susceptible. The resilient columns stand out consistently, so the result is not driven by one animal. Interestingly, for several genes the susceptible mice look intermediate, between control and resilient, but those differences did not pass our cutoffs. Yiwen will test this properly.

## Slide 15 · Excitability in the SCN, translation in the habenula
*Speaker: **Jinyu** · about 1:15*

Finally, functional annotation. We ran an over-representation test with enrichGO, using all genes tested in that comparison as the background. In the SCN at ZT16, 191 Biological Process terms are enriched. The top term is regulation of membrane potential: 63 of our 679 annotated DEGs, where chance alone would predict about 23, with an adjusted p-value around 5 times 10 to the minus 10. The other top terms, postsynaptic membrane potential, ion transport and postsynaptic signal transduction, tell the same story: neuronal excitability and synaptic signalling. And 59 of those 63 genes are up in resilient mice.

The habenula is very different. Its top terms are translation at the synapse and cytoplasmic translation, driven by 35 ribosomal protein genes, all down-regulated. Ribosomal genes need some caution, because they can also reflect tissue composition or RNA quality. Yiwen will now go beyond these standard plots.

## Slide 16 · Is the signature specific to the night?
*Speaker: **Yiwen** · about 1:09*

Thanks. Our first question was: are these ZT16 genes changed only at night, or did we just have more statistical power at ZT16? To test this, we took the 779 SCN ZT16 DEGs and plotted their resilient-versus-control fold change at all four times, with genes sorted by their ZT16 fold change. The ZT16 column is strongly red and blue, while the other columns are pale. The average absolute log2 fold change is 1.18 at ZT16, but only 0.30 to 0.44 at the other times. So the signature really is specific to early night.

One caveat we want to be honest about: a gene being significant at one time and not another is not a formal test of a time-by-phenotype interaction. A model with an interaction term would be the next statistical step.

## Slide 17 · Resilient-specific, or a shared stress response?
*Speaker: **Yiwen** · about 1:16*

Second: is the resilient signature unique, or a stronger version of a shared stress response? This scatter plot compares, for every gene in the SCN at ZT16, its change in resilient mice on the x-axis with its change in susceptible mice on the y-axis.

If we only count DEGs, the answer looks clear-cut: 775 genes are DEGs only in resilient mice, 4 in both, and 1 only in susceptible mice. But the scatter tells a more careful story. 94 percent of those resilient-only genes move in the same direction in susceptible mice, with a correlation of 0.85, just at about a third of the size, so they never pass the cutoff. Our interpretation is that both stressed groups change in the same direction at night, but the change is about three times stronger in resilient mice. That matches the intermediate pattern Jinyu showed in the heatmap.

## Slide 18 · Do the two regions share one night-time program?
*Speaker: **Yiwen** · about 0:31*

Third: do the two regions share one night-time program? Only 23 genes are DEGs in both the SCN and the habenula at ZT16; 756 are SCN-only and 202 habenula-only. Together with the different GO themes, this suggests that each region responds with its own program: excitability-related in the clock and translation-related in the habenula.

## Slide 19 · Why Kcnk2 (TREK-1)?
*Speaker: **Yiwen** · about 1:02*

To choose one gene for validation we combined three criteria: statistical strength, biological coherence and a testable mechanism. Kcnk2 meets all three. It is the most significant DEG in the SCN at ZT16, with an adjusted p-value of about 3 times 10 to the minus 6, and it is about 2 times higher in resilient mice. It belongs to our top GO term. And it encodes TREK-1, a background potassium channel that makes neurons less excitable.

TREK-1 is already known in depression research: mice lacking TREK-1 are resistant to depression-like behaviour. In our data, looking at every mouse, resilient mice rise at ZT16 in the SCN while controls dip, and there is no such pattern in the habenula.

## Slide 20 · A puzzle worth testing
*Speaker: **Yiwen** · about 1:15*

This gives us a real puzzle, which is why we think it is worth validating. Globally, less TREK-1 is antidepressant: knockout mice and TREK-1 blockers show antidepressant-like effects. But we see more Kcnk2 in the resilient SCN, specifically at night.

Our hypothesis: in resilient mice, raising TREK-1 in the SCN at night dampens the excitability of clock neurons, which helps keep daily rhythms stable under stress and supports resilience. This makes three predictions. One, the increase is real at the RNA and protein level, in SCN neurons, at ZT16 but not at ZT4. Two, resilient SCN neurons are less excitable at night. Three, blocking TREK-1 in the SCN at night should make defeated mice more likely to become susceptible. If blocking it instead makes them more resilient, the SCN increase would be a compensation rather than a cause, which is also an informative result.

## Slide 21 · Workflow: confirm → function → cause
*Speaker: **Yiwen** · about 1:19*

The workflow has three steps, and we focus on the logic. Step one, confirm. Run social defeat in a new cohort, classify mice with the social interaction test, and collect the SCN at ZT4 and ZT16. Measure Kcnk2 with RT-qPCR, use RNAscope in situ hybridisation to see which SCN cells express it, and use a Western blot for TREK-1 protein.

Step two, function. In brain slices taken at night, record SCN neurons with patch-clamp and compare resting membrane potential and firing rate between resilient, susceptible and control mice.

Step three, cause. Block TREK-1 locally in the SCN, using the blocker spadin or a short-hairpin RNA, and compare night-time with day-time delivery as a timing control. Then measure the social interaction ratio.

Our expected outcome is higher TREK-1 in the resilient SCN at ZT16 only, quieter SCN neurons at night, and loss of resilience when TREK-1 is blocked at night but not during the day.

## Slide 22 · Limitations
*Speaker: **Yiwen** · about 0:42*

Some limitations. Groups are small, three to five mice. Only males were studied, and stress responses are known to differ between sexes. Bulk tissue mixes many cell types, so a change could reflect cell composition. We fit each time point separately rather than a formal interaction model. We analysed one dataset with our own settings, so our numbers differ from the paper's, although the main pattern agrees. And the habenula ribosomal signal may partly be technical.

## Slide 23 · Take-home messages
*Speaker: **Yiwen** · about 0:56*

To conclude: chronic social stress leaves a gene-expression signature that is concentrated at ZT16, early in the active phase, with 779 DEGs in the SCN and 225 in the habenula. It belongs mainly to resilient mice: susceptible mice change in the same direction but much less. In the SCN, the signature points to neuronal excitability, with Kcnk2 and TREK-1 as a strong candidate, while the habenula shows a separate, translation-related change. Our proposal tests whether night-time TREK-1 in the clock causes resilience or compensates for stress. The broader message: when you sample matters as much as where. Thank you, and we are happy to take questions.

## Slide 24 · References, tools and disclosures
*Leave on screen during Q&A.*

## Likely Q&A (who answers)

- **Why not start from FASTQ?** (Yixuan) The assignment allows counts or BAM. The authors provide audited gene counts, and our effort went into label checks and modelling.
- **How did you prove the A15_A swap?** (Yixuan) Each author-normalised column reconstructs the opposite raw file across 35,364 genes, with a maximum relative error below 5 × 10⁻¹⁵ (docs/metadata-content-matching.json).
- **Why fit each region × time separately instead of one big model?** (Jinyu) It keeps the in-class two-step logic (one stratum, one model) and avoids assuming equal dispersions across regions. The cost is no formal interaction test, which we list as a limitation.
- **Why adj. p < 0.05 and |log2FC| > 0.5 rather than the class defaults?** (Jinyu) With n = 3–5, a 2-fold cutoff would leave almost no DEGs. We tightened p to compensate. The ZT16 pattern holds at |log2FC| > 1 as well (418 SCN DEGs).
- **What is the background for enrichGO?** (Jinyu) All genes with a tested (non-NA) adjusted p-value in that comparison, not the whole genome.
- **Could the ribosomal genes be an artefact?** (Jinyu) Possibly. Ribosomal protein genes can track RNA quality or composition, so we treat the habenula translation result as tentative.
- **Isn't TREK-1 knockout antidepressant? Doesn't that contradict you?** (Yiwen) That is exactly the puzzle. The knockout is whole-brain and lifelong; we see a region- and time-specific increase. Our causal experiment distinguishes cause from compensation.
- **Why spadin?** (Yiwen) It is a published TREK-1-blocking peptide with antidepressant-like effects in mice. Local SCN delivery plus day-versus-night timing tests the specific hypothesis.
- **Is significance at ZT16 but not ZT4 a time effect?** (Yiwen) Not formally. Our fold-change heatmap supports it, but an interaction model is the proper test.
- **How did you use AI?** (any) Codex drafted pipeline scripts; Claude drafted the figure notebook and slides. We reran everything, checked numbers against outputs, and rewrote the script ourselves; sources are cited on slide 24.