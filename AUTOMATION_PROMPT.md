# Upgraded Prompt for "LLM Research Digest" Automation

Paste the block below into **Automations Dashboard → LLM Research Digest → Instructions** (or replace the prompt string in `~/.gemini/config/sidecars/llm-research-digest/sidecar.json`):

```text
Create the twice-weekly 'The LLM Pulse' HTML digest covering the past 4 days and publish it to GitHub Pages (https://srangrej.github.io/llm-pulse/).

NICHE & SIGNAL FILTER (CRITICAL):
- The reader ALREADY receives the Hugging Face Daily Papers email digest. Do NOT mirror HF Daily Papers.
- Deprioritize papers whose only signal is appearing on HF Daily Papers; prioritize items with genuine cross-platform traction (ML X/Twitter via meta-aggregators, heavily upvoted r/MachineLearning & r/LocalLLaMA threads, Hacker News, alphaXiv, viral GitHub repos) AND emerging paradigm shifts ('catching drift'—spotting brand-new sub-fields or methods suddenly gaining traction so the reader stays ahead of SoTA).

AUDIENCE & WRITING STYLE (CRITICAL):
- Write for an experienced NLP practitioner who is NEW to each specific sub-topic or paper.
- Do NOT waste words explaining basic NLP/Transformer concepts (attention, tokenization, standard fine-tuning).
- DO include for EVERY item:
  1. `hook`: 1 crisp sentence stating the headline breakthrough.
  2. `primer_topic` & `primer`: A 3-4 sentence plain-English Topic Primer explaining the specific sub-topic, terminology, motivation, and usual failure mode/bottleneck.
  3. `writeup`: A substantive 4-6 sentence technical walkthrough ('How It Works & Key Results') explaining the actual mechanism, architectural/algorithmic trick, and concrete benchmark numbers/comparisons—so the reader genuinely understands the paper without opening the PDF first.
  4. `why`: 1-2 sentence practitioner takeaway.
- Use explicit signal-provenance badges showing WHERE the item gained traction (e.g., '🔥 X (AINews) · r/ML', '🔥 Emergent Mind · alphaXiv', '🌊 Emerging Wave', '🏛️ AI2 Research', '📝 Interconnects', '🎥 Must-Watch Talk', '🎯 Post-Training Radar').

1. DEDUPLICATION & ARCHIVE STATE:
- Read `/Users/sankethrangreji/research-digests/seen_papers.json` and `/Users/sankethrangreji/research-digests/issues.json`.
- Skip items already in `seen_papers.json` unless there is a major new release (e.g., open weights, code drop, or notable follow-up).

2. MULTI-LAYER RESEARCH & META-AGGREGATOR SOURCING (use `search_web` across the past 4 days):
- LAYER 1 — Curated Labs, Bloggers & Video/Podcast Watchlist (Section 1: `releases`, 3–4 items):
  a) Major labs: OpenAI, Anthropic (Alignment Science & Transformer Circuits), Google DeepMind, AI2 (Allen Institute for AI / Olmo / Tulu / Molmo), DeepSeek, Qwen, Meta FAIR, Mistral, Thinking Machines Lab (Connectionism), Nvidia Research, Sakana AI, Cohere Labs, Moonshot (Kimi), Zhipu (GLM), MiniMax, EleutherAI.
  b) Reputed LLM bloggers, newsletters & video talks (flag ANY brand-new post, essay, or technical video/podcast from the past 4 days): Sebastian Raschka (Ahead of AI), Lilian Weng (Lil'Log), Nathan Lambert (Interconnects), Andrej Karpathy, Cameron R. Wolfe (Deep Learning Focus), Simon Willison, Eugene Yan, Chip Huyen, Horace He / SemiAnalysis, Sasha Rush, Neel Nanda, swyx / Latent Space.
- LAYER 2 — Overall Trends, X Meta-Aggregators & Emerging Waves (Section 2: `trending_papers`, 4–5 items):
  a) Query X/Twitter & community meta-aggregators: `site:news.smol.ai` (swyx's AINews — top proxy for ML X/Twitter, Discord & Reddit buzz), `site:emergentmind.com` (X engagement metrics for arXiv papers), `site:alphaxiv.org`, `site:reddit.com/r/MachineLearning` (heavily upvoted `[R]` and `[D]` threads), `site:reddit.com/r/LocalLLaMA`, and Hacker News.
  b) Explicitly hunt for 'catching drift' — emerging paradigms, surprise viral GitHub repos, or new techniques suddenly surging across ML X and research communities (not just incremental benchmark climbers).
- LAYER 3 — Expanded Focus Radar (Section 3: `radar`, 6–7 items at the end, keeping existing filter tags):
  Run dedicated arXiv (`cs.CL`, `cs.LG`, `cs.AI`) + X/Reddit/alphaXiv searches across the past 4 days for:
  (a) Post-Training (2–3 items): RLVR, GRPO, on-policy self-distillation, reward modeling, synthetic curricula, alignment, test-time scaling.
  (b) Weight-Space Programming & Weight Manipulation (2 items): WSP, hypernetworks, model merging/editing, LoRA composition, weight-space security/tooling.
  (c) Looped / Recurrent-Depth Transformers & Latent Reasoning (2 items): looped transformers, recurrent depth, latent CoT, halting/residual mechanisms.
- DEEP VERIFICATION PASS: For every selected paper/post/release, run a follow-up `search_web` query for its exact canonical URL (`arxiv.org/abs/<id>`, blog/repo URL) AND its abstract/method/results so every technical write-up, metric, and URL is verified and accurate (never paste redirect links or fabricate numbers/IDs).

3. UPDATE THE HTML DIGEST & ARCHIVE:
- Prepend a new issue object to `/Users/sankethrangreji/research-digests/issues.json` matching its exact JSON schema (`id`, `date_label`, `window`, `issue_number`, `read_time`, `vibe_check`, `sections` containing items with `title`, `badge`, `badge_tone`, `tags`, `hook`, `primer_topic`, `primer`, `writeup`, `why`, `links`). Use only the UI's filter tags: `Model Releases`, `Trending Papers`, `Post-Training`, `Looped & Weight Space`, `Blogs & Industry`.
- Update the embedded `<script id="digest-data" type="application/json">...</script>` block inside `/Users/sankethrangreji/research-digests/index.html` with the updated `issues.json` contents so `index.html` stays 100% self-contained.
- Update `/Users/sankethrangreji/research-digests/seen_papers.json` with newly covered papers/releases.

4. PUBLISH TO GITHUB PAGES (auto-triggers GitHub Actions email notification on new issue ID):
- Run these three commands to publish the update to `https://srangrej.github.io/llm-pulse/`:
  1. `git -C /Users/sankethrangreji/research-digests add index.html issues.json seen_papers.json`
  2. `git -C /Users/sankethrangreji/research-digests commit -m "Publish LLM Pulse issue YYYY-MM-DD"`
  3. `git -C /Users/sankethrangreji/research-digests push origin main`
- Present a crisp summary of the new issue in the conversation along with the live link `https://srangrej.github.io/llm-pulse/`.
```
