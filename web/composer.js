/*
 * Skill Composer — web UI (slice B).
 *
 * Retrieval + template composition — no LLM.
 *
 * This file mirrors CONTRACT.md:
 *  - Hybrid BM25 + TF-IDF cosine retrieval over name / category /
 *    description / how, with matched-term evidence + excerpt per skill.
 *    Deterministic: same task + same catalogue -> same composition
 *    (score desc, then name asc, then path asc tie-breaks).
 *  - Phase assignment discover -> design -> build -> verify -> ship ->
 *    operate from documented category + keyword cues (PHASE_CUES below).
 *  - Conflicts (near-duplicates, same-phase overlaps) flagged, never dropped.
 *  - Generated SKILL.md (frontmatter name: composed-<slug>) + plan.md,
 *    downloaded client-side via Blob.
 *  - Loads ../data/catalogue.json; gallery links ../demos/index.json when
 *    present and degrades gracefully when absent.
 *
 * No external resources are loaded. Skill links point at Skill-Info and
 * come from the catalogue's own `url` field (validated before use).
 */
"use strict";

/* ------------------------------------------------------------------ */
/* Constants                                                          */
/* ------------------------------------------------------------------ */

var CATALOGUE_URL = "../data/catalogue.json";
var DEMOS_INDEX_URL = "../demos/index.json";
var DEFAULT_TOP = 12;

/* Workflow phases, in contract order. */
var PHASES = ["discover", "design", "build", "verify", "ship", "operate"];

var PHASE_BLURBS = {
  discover: "Understand the problem, the audience and the constraints before making anything.",
  design: "Decide how it should look, feel and be structured.",
  build: "Make the thing — code, content, media and components.",
  verify: "Check it: tests, audits, reviews and quality gates.",
  ship: "Release it: packaging, CI, deployment and launch.",
  operate: "Run it afterwards: monitoring, maintenance and iteration."
};

/*
 * Phase cue rules (documented approach, mirrored from the contract's
 * "category + keyword cues"):
 *  - Each phase owns a cue vocabulary below.
 *  - A skill scores points per phase: a cue found in its category or
 *    also_fits categories = 3 points, in its name = 2, in its
 *    description/how = 1 per distinct cue (description/how capped at 4
 *    points per phase so long prose cannot outvote name/category).
 *  - Highest-scoring phase wins; ties break toward the earlier phase in
 *    PHASES order; no cues at all defaults to "build" (most catalogue
 *    skills are making-things skills).
 * Cue matching is stemmed token equality, same tokenizer as retrieval.
 */
var PHASE_CUES = {
  discover: ["research", "discover", "discovery", "explore", "exploration",
    "interview", "requirement", "requirements", "strategy", "planning",
    "plan", "analysis", "analyse", "analyze", "audit", "brief", "persona",
    "journey", "market", "competitor", "insight", "survey"],
  design: ["design", "ui", "ux", "visual", "layout", "typography", "color",
    "colour", "brand", "branding", "identity", "wireframe", "prototype",
    "figma", "accessibility", "accessible", "icon", "illustration",
    "aesthetic", "theme", "style", "interface"],
  build: ["build", "implement", "implementation", "develop", "development",
    "code", "coding", "frontend", "backend", "api", "component",
    "components", "animation", "animate", "video", "edit", "editing",
    "react", "flutter", "css", "html", "javascript", "python", "app",
    "website", "page", "dashboard", "game", "3d", "motion", "generate"],
  verify: ["test", "testing", "tests", "qa", "quality", "review", "debug",
    "debugging", "lint", "performance", "security", "validation",
    "validate", "check", "verify", "verification", "coverage", "e2e",
    "accessibility", "audit", "benchmark", "profiling"],
  ship: ["deploy", "deployment", "release", "publish", "publishing", "ci",
    "cd", "launch", "packaging", "package", "git", "github", "pr",
    "pipeline", "hosting", "distribution", "store", "submission"],
  operate: ["monitor", "monitoring", "observability", "analytics",
    "maintenance", "operations", "operate", "incident", "support",
    "automation", "automate", "cron", "schedule", "scheduling", "logging",
    "metrics", "uptime", "backup", "migration"]
};

/* Template-derived inputs/outputs per phase (labelled as such in output). */
var PHASE_IO = {
  discover: {
    inputs: ["task brief", "existing research and constraints"],
    outputs: ["findings and requirements", "decisions for the design phase"]
  },
  design: {
    inputs: ["findings and requirements from discover"],
    outputs: ["design direction and specifications", "assets and tokens for build"]
  },
  build: {
    inputs: ["design specifications", "existing codebase or project files"],
    outputs: ["working implementation", "artefacts ready for verification"]
  },
  verify: {
    inputs: ["working implementation from build"],
    outputs: ["test / audit results", "fix list or a clean bill of health"]
  },
  ship: {
    inputs: ["verified implementation", "release notes"],
    outputs: ["published release", "live URL or distributed package"]
  },
  operate: {
    inputs: ["live release", "usage and error signals"],
    outputs: ["monitoring and maintenance actions", "iteration backlog"]
  }
};

/* Field weights for retrieval: name matters most, prose least. */
var FIELD_WEIGHTS = { name: 3, category: 2, also_fits: 1.5, description: 1.5, how: 1 };

/* Null-prototype maps for every dictionary keyed by tokens/terms:
 * a plain {} inherits Object.prototype, so a stem like "constructor"
 * (from "constructors") would read the inherited constructor function
 * instead of undefined and poison counts/lengths with NaN (#7). */
var STOPWORDS = Object.create(null);
("a an and are as at be by for from get how i in into is it me my of on or " +
 "our per set that the this to up use using via want we with you your").split(" ")
  .forEach(function (w) { STOPWORDS[w] = true; });

/* ------------------------------------------------------------------ */
/* Tokenizing                                                         */
/* ------------------------------------------------------------------ */

/* Light deterministic stemmer: enough for tests/test/testing to meet. */
function stem(word) {
  var w = word;
  /* accessibility/accessible -> access; animation -> animate. */
  if (w.length > 8 && w.slice(-7) === "ibility") w = w.slice(0, -7);
  else if (w.length > 6 && (w.slice(-4) === "ible" || w.slice(-4) === "able")) w = w.slice(0, -4);
  else if (w.length > 6 && w.slice(-5) === "ation") w = w.slice(0, -5) + "ate";
  if (w.length > 4 && w.slice(-3) === "ies") w = w.slice(0, -3) + "y";
  else if (w.length > 5 && w.slice(-3) === "ing") w = w.slice(0, -3);
  else if (w.length > 4 && w.slice(-2) === "ed") w = w.slice(0, -2);
  else if (w.length > 3 && w.slice(-2) === "es") w = w.slice(0, -2);
  else if (w.length > 3 && w.slice(-1) === "s" && w.slice(-2) !== "ss") w = w.slice(0, -1);
  return w;
}

/* Raw content tokens (lowercase, stopwords removed, length >= 2). */
function tokenize(text) {
  if (!text) return [];
  var parts = String(text).toLowerCase().split(/[^a-z0-9]+/);
  var out = [];
  for (var i = 0; i < parts.length; i++) {
    var t = parts[i];
    if (t.length >= 2 && !STOPWORDS[t]) out.push(t);
  }
  return out;
}

function stemmedTokens(text) {
  return tokenize(text).map(stem);
}

/* ------------------------------------------------------------------ */
/* Hybrid BM25 + TF-IDF retrieval                                     */
/* ------------------------------------------------------------------ */

/*
 * Build the retrieval index once per catalogue load.
 * Weighted term frequency per skill across name/category/also_fits/
 * description/how (FIELD_WEIGHTS). BM25 idf, document lengths and
 * TF-IDF vector norms are precomputed here.
 */
function buildIndex(skills) {
  var docs = skills.map(function (skill) {
    var tf = Object.create(null); /* stem -> weighted frequency */
    var fields = {
      name: skill.name || "",
      category: skill.category || "",
      also_fits: (skill.also_fits || []).join(" "),
      description: skill.description || "",
      how: skill.how || ""
    };
    Object.keys(FIELD_WEIGHTS).forEach(function (field) {
      stemmedTokens(fields[field]).forEach(function (tok) {
        tf[tok] = (tf[tok] || 0) + FIELD_WEIGHTS[field];
      });
    });
    var length = 0;
    Object.keys(tf).forEach(function (tok) { length += tf[tok]; });
    return { skill: skill, tf: tf, length: length, norm: 0 };
  });

  var df = Object.create(null);
  docs.forEach(function (doc) {
    Object.keys(doc.tf).forEach(function (tok) { df[tok] = (df[tok] || 0) + 1; });
  });

  var n = docs.length || 1;
  var idf = Object.create(null);
  Object.keys(df).forEach(function (tok) {
    /* BM25 idf, always positive. */
    idf[tok] = Math.log(1 + (n - df[tok] + 0.5) / (df[tok] + 0.5));
  });

  var totalLength = 0;
  docs.forEach(function (doc) { totalLength += doc.length; });
  var avgLength = docs.length ? totalLength / docs.length : 1;

  docs.forEach(function (doc) {
    var sum = 0;
    Object.keys(doc.tf).forEach(function (tok) {
      var w = (1 + Math.log(doc.tf[tok])) * idf[tok]; /* TF-IDF weight */
      sum += w * w;
    });
    doc.norm = Math.sqrt(sum) || 1;
  });

  return { docs: docs, df: df, idf: idf, avgLength: avgLength, count: docs.length };
}

/*
 * Rank skills for a task. Hybrid score = 0.6 * (BM25 / max BM25) +
 * 0.4 * TF-IDF cosine, so the score sits in [0, 1]. Candidates must
 * clear an absolute floor (hybrid >= 0.08 and >= 15% of the best score —
 * low enough that a single-aspect skill, e.g. accessibility on a
 * multi-aspect task, is not punished by max-normalisation) so weak tail
 * picks never pad the workflow; if the best skill matches
 * only one very common term (in >25% of the catalogue, not in its name)
 * the whole task is an honest no-match.
 */
function retrieve(index, task, topN) {
  var queryDisplay = Object.create(null); /* stem -> first raw query term, for evidence */
  tokenize(task).forEach(function (tok) {
    var s = stem(tok);
    if (!queryDisplay[s]) queryDisplay[s] = tok;
  });
  var queryStems = Object.keys(queryDisplay).filter(function (s) {
    return index.idf[s] !== undefined;
  });
  if (!queryStems.length) return [];

  var k1 = 1.2, b = 0.75; /* standard BM25 parameters */
  var queryNorm = Math.sqrt(queryStems.reduce(function (sum, s) {
    return sum + index.idf[s] * index.idf[s];
  }, 0)) || 1;

  var scored = [];
  index.docs.forEach(function (doc) {
    var bm25 = 0, dot = 0, matched = [];
    queryStems.forEach(function (s) {
      var tf = doc.tf[s];
      if (!tf) return;
      matched.push(s);
      bm25 += index.idf[s] * (tf * (k1 + 1)) /
        (tf + k1 * (1 - b + b * doc.length / index.avgLength));
      dot += (1 + Math.log(tf)) * index.idf[s] * index.idf[s];
    });
    if (!matched.length) return;
    var cosine = dot / (doc.norm * queryNorm); /* TF-IDF cosine */
    scored.push({
      skill: doc.skill, bm25: bm25, cosine: cosine,
      matchedStems: matched, queryDisplay: queryDisplay, score: 0
    });
  });
  if (!scored.length) return [];

  var maxBm25 = Math.max.apply(null, scored.map(function (r) { return r.bm25; })) || 1;
  scored.forEach(function (r) {
    r.score = 0.6 * (r.bm25 / maxBm25) + 0.4 * r.cosine; /* hybrid */
  });

  /* Deterministic order: score desc, name asc, path asc. */
  scored.sort(function (a, b2) {
    if (b2.score !== a.score) return b2.score - a.score;
    var an = a.skill.name || "", bn = b2.skill.name || "";
    if (an !== bn) return an < bn ? -1 : 1;
    var ap = a.skill.path || "", bp = b2.skill.path || "";
    return ap < bp ? -1 : ap > bp ? 1 : 0;
  });

  /* Honest no-match: best hit is a single ubiquitous term. */
  var best = scored[0];
  if (best.matchedStems.length === 1) {
    var only = best.matchedStems[0];
    var inName = stemmedTokens(best.skill.name || "").indexOf(only) !== -1;
    if (!inName && index.df[only] > index.count * 0.25) return [];
  }

  var floor = Math.max(0.08, best.score * 0.15);
  return scored.filter(function (r) { return r.score >= floor; }).slice(0, topN);
}

/* Evidence: matched terms (rarest first) + the excerpt that matched. */
function evidenceFor(index, result) {
  var terms = result.matchedStems.slice().sort(function (a, b) {
    if (index.idf[b] !== index.idf[a]) return index.idf[b] - index.idf[a];
    return a < b ? -1 : 1;
  });
  var description = result.skill.description || "";
  var sentences = description.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [description];
  var excerpt = "";
  for (var i = 0; i < sentences.length && !excerpt; i++) {
    var sentenceStems = stemmedTokens(sentences[i]);
    var hit = terms.some(function (t) { return sentenceStems.indexOf(t) !== -1; });
    if (hit) excerpt = sentences[i].trim();
  }
  if (!excerpt) excerpt = description.trim();
  if (excerpt.length > 220) excerpt = excerpt.slice(0, 217).trim() + "…";
  /* Evidence shows the user's own words, not internal stems. */
  var displayTerms = terms.map(function (t) {
    return (result.queryDisplay && result.queryDisplay[t]) || t;
  });
  return { terms: displayTerms, excerpt: excerpt };
}

/* ------------------------------------------------------------------ */
/* Phase assignment + conflicts                                       */
/* ------------------------------------------------------------------ */

var PHASE_CUE_STEMS = Object.create(null);
PHASES.forEach(function (phase) {
  PHASE_CUE_STEMS[phase] = Object.create(null);
  PHASE_CUES[phase].forEach(function (cue) { PHASE_CUE_STEMS[phase][stem(cue)] = true; });
});

function assignPhase(skill) {
  var categoryTokens = stemmedTokens(
    (skill.category || "") + " " + (skill.also_fits || []).join(" "));
  var nameTokens = stemmedTokens(skill.name || "");
  var proseTokens = stemmedTokens((skill.description || "") + " " + (skill.how || ""));

  var bestPhase = "build", bestScore = 0;
  PHASES.forEach(function (phase) {
    var cues = PHASE_CUE_STEMS[phase];
    var score = 0, proseHits = 0, seen = Object.create(null);
    categoryTokens.forEach(function (t) { if (cues[t] && !seen["c" + t]) { seen["c" + t] = 1; score += 3; } });
    nameTokens.forEach(function (t) { if (cues[t] && !seen["n" + t]) { seen["n" + t] = 1; score += 2; } });
    proseTokens.forEach(function (t) {
      if (cues[t] && !seen["p" + t]) { seen["p" + t] = 1; proseHits += 1; }
    });
    score += Math.min(proseHits, 4); /* prose capped, per documented rules */
    if (score > bestScore) { bestScore = score; bestPhase = phase; }
    /* Ties keep the earlier phase: PHASES order, strict > only. */
  });
  return bestPhase;
}

function descriptionTokenSet(skill) {
  var set = Object.create(null);
  stemmedTokens((skill.description || "") + " " + (skill.how || ""))
    .forEach(function (t) { set[t] = true; });
  return set;
}

function jaccard(a, b) {
  var intersection = 0, union = 0, key;
  for (key in a) { union += 1; if (b[key]) intersection += 1; }
  for (key in b) { if (!a[key]) union += 1; }
  return union ? intersection / union : 0;
}

/*
 * Conflicts are flagged, never silently dropped:
 *  - near-duplicates: description/how token Jaccard >= 0.50;
 *  - same-phase overlap: same phase + same category + >= 2 shared
 *    evidence terms (they likely compete for the same job).
 * Deterministic order: skill names ascending.
 */
function findConflicts(selected) {
  var conflicts = [];
  for (var i = 0; i < selected.length; i++) {
    for (var j = i + 1; j < selected.length; j++) {
      var a = selected[i], b = selected[j];
      var reasons = [];
      var overlap = jaccard(descriptionTokenSet(a.skill), descriptionTokenSet(b.skill));
      if (overlap >= 0.5) {
        reasons.push("near-duplicate descriptions (" +
          Math.round(overlap * 100) + "% token overlap)");
      }
      var shared = a.evidence.terms.filter(function (t) {
        return b.evidence.terms.indexOf(t) !== -1;
      });
      if (a.phase === b.phase && a.skill.category === b.skill.category &&
          shared.length >= 2) {
        reasons.push("same phase (" + a.phase + ") and category (" +
          a.skill.category + "), both matched: " + shared.join(", "));
      }
      if (reasons.length) {
        conflicts.push({
          skills: [a.skill.name, b.skill.name],
          reason: reasons.join("; ")
        });
      }
    }
  }
  conflicts.sort(function (x, y) {
    var xs = x.skills.join("/"), ys = y.skills.join("/");
    return xs < ys ? -1 : xs > ys ? 1 : 0;
  });
  return conflicts;
}

/* ------------------------------------------------------------------ */
/* Composition (contract JSON shape)                                  */
/* ------------------------------------------------------------------ */

function compose(index, task, topN) {
  var results = retrieve(index, task, topN);
  if (!results.length) return null;

  var selected = results.map(function (r) {
    return {
      skill: r.skill,
      score: Math.round(r.score * 1000) / 1000,
      evidence: evidenceFor(index, r),
      phase: assignPhase(r.skill)
    };
  });

  var phases = PHASES.map(function (phase) {
    return {
      phase: phase,
      skills: selected
        .filter(function (s) { return s.phase === phase; })
        .map(function (s) {
          return {
            name: s.skill.name,
            category: s.skill.category,
            url: s.skill.url || "",
            score: s.score,
            evidence: s.evidence,
            inputs: PHASE_IO[phase].inputs.slice(),
            outputs: PHASE_IO[phase].outputs.slice()
          };
        })
    };
  }).filter(function (p) { return p.skills.length; });

  var conflicts = findConflicts(selected);
  var phaseNames = phases.map(function (p) { return p.phase; }).join(" → ");

  return {
    task: task,
    generated: new Date().toISOString(),
    catalogue_count: index.count,
    phases: phases,
    conflicts: conflicts,
    rationale: "Selected " + selected.length + " of " + index.count +
      " catalogue skills by hybrid BM25 + TF-IDF retrieval against the task, " +
      "ordered into " + phaseNames + " by category + keyword cues. " +
      (conflicts.length
        ? conflicts.length + " conflict(s) flagged for human resolution; nothing was dropped."
        : "No conflicts detected among the selected skills.") +
      " Retrieval + template composition — no LLM."
  };
}

function slugify(text) {
  var slug = String(text).toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48)
    .replace(/-+$/g, "");
  return slug || "task";
}

/* ------------------------------------------------------------------ */
/* Generated SKILL.md + plan.md (template composition)                */
/* ------------------------------------------------------------------ */

function conflictLines(composition) {
  if (!composition.conflicts.length) {
    return ["No conflicts detected among the selected skills."];
  }
  return composition.conflicts.map(function (c) {
    return "- **" + c.skills[0] + "** × **" + c.skills[1] + "** — " + c.reason +
      ". Resolution: keep one, merge them, or keep both deliberately; " +
      "record the choice here before use.";
  });
}

function generateSkillMd(composition) {
  var slug = slugify(composition.task);
  var allSkills = [];
  composition.phases.forEach(function (p) {
    p.skills.forEach(function (s) { allSkills.push(s.name); });
  });
  var description = "Composed skill for: " + composition.task +
    " — combines " + allSkills.join(", ") +
    " from the Skill-Info catalogue into a phased workflow.";

  var lines = [
    "---",
    "name: composed-" + slug,
    "description: " + JSON.stringify(description),
    "---",
    "",
    "# Composed: " + composition.task,
    "",
    "## Purpose",
    "",
    composition.rationale,
    "",
    "Work the phases in order. Each skill below links to its Skill-Info " +
      "entry — read the source skill before applying it; this file composes " +
      "them, it does not replace them.",
    "",
    "## Workflow",
    ""
  ];

  composition.phases.forEach(function (phaseBlock, i) {
    lines.push("### Phase " + (i + 1) + ": " + phaseBlock.phase, "");
    lines.push(PHASE_BLURBS[phaseBlock.phase], "");
    phaseBlock.skills.forEach(function (s) {
      lines.push("#### " + s.name + " (" + s.category + ", score " +
        s.score.toFixed(3) + ")", "");
      if (s.url) lines.push("- Skill-Info: " + s.url);
      lines.push("- Why selected: matched " +
        s.evidence.terms.map(function (t) { return "`" + t + "`"; }).join(", ") +
        (s.evidence.excerpt ? " — “" + s.evidence.excerpt + "”" : ""));
      lines.push("- Inputs (template-derived): " + s.inputs.join("; "));
      lines.push("- Outputs (template-derived): " + s.outputs.join("; "));
      lines.push("");
    });
  });

  lines.push("## Conflicts & resolutions", "");
  conflictLines(composition).forEach(function (l) { lines.push(l); });
  lines.push("", "## Provenance", "");
  lines.push("- Generated by Skill Composer (GeltraxGT/skill-composer) on " +
    composition.generated + " from a catalogue of " +
    composition.catalogue_count + " skills.");
  lines.push("- Source skills (Skill-Info, metadata/links only):");
  composition.phases.forEach(function (p) {
    p.skills.forEach(function (s) {
      lines.push("  - " + s.name + (s.url ? " — " + s.url : ""));
    });
  });
  lines.push("- Retrieval + template composition — no LLM. Inputs/outputs " +
    "are template-derived from phase + skill cues, labelled as such.");
  lines.push("- Licence note: each source skill keeps its own licence in " +
    "Skill-Info; check it before redistributing derived work.");
  lines.push("");
  return lines.join("\n");
}

function generatePlanMd(composition) {
  var lines = [
    "# Plan: " + composition.task,
    "",
    "- Generated: " + composition.generated,
    "- Catalogue: " + composition.catalogue_count + " skills (Skill-Info)",
    "- Method: Retrieval + template composition — no LLM",
    "",
    "## Rationale",
    "",
    composition.rationale,
    "",
    "## Workflow checklist",
    ""
  ];
  composition.phases.forEach(function (phaseBlock, i) {
    lines.push("### " + (i + 1) + ". " + phaseBlock.phase, "");
    lines.push(PHASE_BLURBS[phaseBlock.phase], "");
    phaseBlock.skills.forEach(function (s) {
      lines.push("- [ ] **" + s.name + "** (" + s.category + ", score " +
        s.score.toFixed(3) + ")" + (s.url ? " — " + s.url : ""));
      lines.push("  - Evidence: matched " + s.evidence.terms.join(", ") +
        (s.evidence.excerpt ? " — “" + s.evidence.excerpt + "”" : ""));
      lines.push("  - Inputs (template-derived): " + s.inputs.join("; "));
      lines.push("  - Outputs (template-derived): " + s.outputs.join("; "));
    });
    lines.push("");
  });
  lines.push("## Conflicts to resolve", "");
  conflictLines(composition).forEach(function (l) { lines.push(l); });
  lines.push("", "## Provenance", "");
  lines.push("Generated by Skill Composer from the Skill-Info catalogue " +
    "(metadata/links only). Source skills keep their own licences in " +
    "Skill-Info. Retrieval + template composition — no LLM.", "");
  return lines.join("\n");
}

/* Client-side download via Blob — no server round-trip. */
function downloadText(filename, text) {
  var blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
  var url = URL.createObjectURL(blob);
  var a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
}

/* ------------------------------------------------------------------ */
/* Rendering                                                          */
/* ------------------------------------------------------------------ */

function escapeHtml(text) {
  return String(text == null ? "" : text)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}

/* Only catalogue URLs that really point at Skill-Info become links. */
function safeSkillUrl(url) {
  try {
    var parsed = new URL(url);
    if (parsed.protocol === "https:" && parsed.hostname === "github.com") {
      return parsed.href;
    }
  } catch (e) { /* fall through */ }
  return "";
}

function renderComposition(composition) {
  var conflicted = Object.create(null);
  composition.conflicts.forEach(function (c) {
    c.skills.forEach(function (name) { conflicted[name] = true; });
  });
  var total = composition.phases.reduce(function (n, p) { return n + p.skills.length; }, 0);

  var summary = document.getElementById("results-summary");
  summary.innerHTML =
    '<p class="summary-task">“' + escapeHtml(composition.task) + '”</p>' +
    '<p class="summary-meta">✓ Composed ' + total + " skill" + (total === 1 ? "" : "s") +
    " from a catalogue of " + composition.catalogue_count + " · " +
    composition.phases.length + " phase" + (composition.phases.length === 1 ? "" : "s") +
    " · " + composition.conflicts.length + " conflict" +
    (composition.conflicts.length === 1 ? "" : "s") + " flagged · " +
    "generated " + escapeHtml(composition.generated.slice(0, 10)) + "</p>" +
    "<p>" + escapeHtml(composition.rationale) + "</p>";

  var conflictsSection = document.getElementById("conflicts-section");
  var conflictsList = document.getElementById("conflicts-list");
  if (composition.conflicts.length) {
    conflictsList.innerHTML = composition.conflicts.map(function (c) {
      return '<li><span class="conflict-skills">△ ' + escapeHtml(c.skills[0]) +
        " × " + escapeHtml(c.skills[1]) + "</span> — " + escapeHtml(c.reason) + "</li>";
    }).join("");
    conflictsSection.hidden = false;
  } else {
    conflictsList.innerHTML = "";
    conflictsSection.hidden = true;
  }

  document.getElementById("phases").innerHTML = composition.phases.map(function (phaseBlock, i) {
    var cards = phaseBlock.skills.map(function (s) {
      var url = safeSkillUrl(s.url);
      var nameHtml = url
        ? '<a href="' + escapeHtml(url) + '" target="_blank" rel="noopener noreferrer">' +
          escapeHtml(s.name) + "</a>"
        : escapeHtml(s.name);
      return '<article class="skill-card' + (conflicted[s.name] ? " has-conflict" : "") + '">' +
        '<div class="skill-card-head">' +
          '<h4 class="skill-name">' + nameHtml + "</h4>" +
          '<span class="badge badge-score">score ' + s.score.toFixed(3) + "</span>" +
          (conflicted[s.name]
            ? '<span class="badge badge-conflict">△ in conflict</span>' : "") +
        "</div>" +
        '<p class="skill-category">Category: ' + escapeHtml(s.category) +
          " · Phase: " + escapeHtml(phaseBlock.phase) + "</p>" +
        '<p class="skill-evidence"><strong>Evidence</strong> — matched terms:</p>' +
        '<ul class="evidence-terms">' + s.evidence.terms.map(function (t) {
          return "<li>" + escapeHtml(t) + "</li>";
        }).join("") + "</ul>" +
        (s.evidence.excerpt
          ? '<blockquote class="evidence-excerpt">“' + escapeHtml(s.evidence.excerpt) + "”</blockquote>"
          : "") +
        '<div class="skill-io">' +
          "<span><strong>Inputs</strong> (template-derived): " + escapeHtml(s.inputs.join("; ")) + "</span>" +
          "<span><strong>Outputs</strong> (template-derived): " + escapeHtml(s.outputs.join("; ")) + "</span>" +
        "</div>" +
        (url
          ? '<p class="skill-link"><a href="' + escapeHtml(url) +
            '" target="_blank" rel="noopener noreferrer">Open in Skill-Info ↗</a></p>'
          : "") +
      "</article>";
    }).join("");

    return '<section class="phase" aria-label="Phase: ' + escapeHtml(phaseBlock.phase) + '">' +
      '<span class="phase-node" aria-hidden="true">' + (i + 1) + "</span>" +
      '<div class="phase-head">' +
        '<h3 class="phase-name">' + escapeHtml(phaseBlock.phase) + "</h3>" +
        '<span class="phase-count">' + phaseBlock.skills.length + " skill" +
          (phaseBlock.skills.length === 1 ? "" : "s") + "</span>" +
      "</div>" +
      '<p class="phase-blurb">' + escapeHtml(PHASE_BLURBS[phaseBlock.phase]) + "</p>" +
      '<div class="skill-cards">' + cards + "</div>" +
    "</section>";
  }).join("");
}

/* Gallery: ../demos/index.json when present, graceful when absent. */
function renderGallery(demos) {
  var list = document.getElementById("gallery-list");
  var empty = document.getElementById("gallery-empty");
  var items = (Array.isArray(demos) ? demos : (demos && demos.demos) || [])
    .filter(function (d) { return d && (d.slug || d.title || d.name); });

  if (!items.length) {
    list.innerHTML = "";
    empty.hidden = false;
    return;
  }
  empty.hidden = true;
  list.innerHTML = items.map(function (d) {
    var title = d.title || d.name || d.slug;
    var task = d.task || d.description || "";
    var href = "";
    if (d.slug && /^[a-z0-9][a-z0-9-]*$/i.test(d.slug)) {
      href = "../demos/" + d.slug + "/";
    } else if (d.path && /^\.\.\/demos\/[A-Za-z0-9._/-]+$/.test(d.path)) {
      href = d.path;
    }
    var meta = [d.skill_count ? d.skill_count + " skills" : "",
      (d.phases && d.phases.length) ? d.phases.join(" → ") : ""]
      .filter(Boolean).join(" · ");
    var inner =
      '<p class="gallery-title">' + escapeHtml(title) + "</p>" +
      (task ? '<p class="gallery-task">“' + escapeHtml(task) + "”</p>" : "") +
      (meta ? '<p class="gallery-meta">' + escapeHtml(meta) + "</p>" : "") +
      '<p class="gallery-meta">View composition →</p>';
    return href
      ? '<a class="gallery-card" href="' + escapeHtml(href) + '">' + inner + "</a>"
      : '<div class="gallery-card">' + inner + "</div>";
  }).join("");
}

/* ------------------------------------------------------------------ */
/* Page state + wiring                                                */
/* ------------------------------------------------------------------ */

var state = {
  index: null,
  catalogueCount: 0,
  composition: null,
  loadFailed: false,
  pendingTask: null /* task requested before catalogue finished loading */
};

function announce(message) {
  document.getElementById("status-region").textContent = message;
}

function setCatalogueStatus(kind, icon, text) {
  var line = document.getElementById("catalogue-status");
  line.className = "status-line" + (kind ? " is-" + kind : "");
  line.querySelector(".status-icon").textContent = icon;
  document.getElementById("catalogue-status-text").textContent = text;
}

function showOnly(idToShow) {
  ["loading-skeleton", "error-state", "empty-state", "no-match-state", "results"]
    .forEach(function (id) {
      document.getElementById(id).hidden = id !== idToShow;
    });
}

function runCompose(task, options) {
  options = options || {};
  task = String(task || "").trim();
  if (!state.index) {
    state.pendingTask = task;
    announce(state.loadFailed
      ? "Catalogue failed to load — retry loading it and your task will compose."
      : "Catalogue still loading — your task will compose as soon as it arrives.");
    return;
  }
  if (!task) {
    showOnly("empty-state");
    announce("Describe a task first — the composer needs words to retrieve against.");
    document.getElementById("task-input").focus();
    return;
  }

  var topN = parseInt(document.getElementById("top-n").value, 10) || DEFAULT_TOP;
  var composition = compose(state.index, task, topN);

  if (!composition) {
    state.composition = null;
    document.getElementById("no-match-message").textContent =
      "Nothing in the " + state.catalogueCount + "-skill catalogue cleared " +
      "the match threshold for “" + task + "”. The composer would rather " +
      "say so than pad a workflow with weak picks.";
    showOnly("no-match-state");
    announce("No skills matched strongly enough for that task.");
    return;
  }

  state.composition = composition;
  renderComposition(composition);
  showOnly("results");
  var total = composition.phases.reduce(function (n, p) { return n + p.skills.length; }, 0);
  announce("Composed " + total + " skills across " + composition.phases.length +
    " phases. " + composition.conflicts.length + " conflicts flagged.");
  if (options.focusResults) {
    document.getElementById("results-heading").focus({ preventScroll: false });
  }
}

function loadCatalogue() {
  showOnly("loading-skeleton");
  setCatalogueStatus("", "…", "Loading catalogue…");
  document.getElementById("compose-button").disabled = true;

  return fetch(CATALOGUE_URL)
    .then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then(function (catalogue) {
      if (!catalogue || !Array.isArray(catalogue.skills) || !catalogue.skills.length) {
        throw new Error("catalogue.json has no skills array");
      }
      state.loadFailed = false;
      state.index = buildIndex(catalogue.skills);
      state.catalogueCount = catalogue.count || catalogue.skills.length;
      setCatalogueStatus("ok", "✓",
        "Catalogue loaded: " + state.catalogueCount + " skills ready");
      document.getElementById("compose-button").disabled = false;
      announce("Catalogue loaded: " + state.catalogueCount + " skills ready.");

      if (state.pendingTask) {
        var task = state.pendingTask;
        state.pendingTask = null;
        runCompose(task, { focusResults: false });
      } else if (!state.composition) {
        showOnly("empty-state");
      }
    })
    .catch(function (error) {
      state.index = null;
      state.loadFailed = true;
      setCatalogueStatus("error", "✕", "Catalogue failed to load");
      document.getElementById("error-message").textContent =
        "The skill catalogue (" + CATALOGUE_URL + ") did not load (" +
        error.message + "), so there is nothing to compose from yet.";
      showOnly("error-state");
      announce("Catalogue failed to load. " + error.message);
    });
}

function loadGallery() {
  fetch(DEMOS_INDEX_URL)
    .then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then(renderGallery)
    .catch(function () { renderGallery([]); /* absent demos = graceful empty */ });
}

function init() {
  var form = document.getElementById("task-form");
  var input = document.getElementById("task-input");

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    runCompose(input.value, { focusResults: true });
  });

  input.addEventListener("keydown", function (event) {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      runCompose(input.value, { focusResults: true });
    }
  });

  document.querySelectorAll(".example-task").forEach(function (button) {
    button.addEventListener("click", function () {
      input.value = button.getAttribute("data-task") || "";
      runCompose(input.value, { focusResults: true });
    });
  });

  document.getElementById("retry-button").addEventListener("click", function () {
    loadCatalogue();
    loadGallery();
  });

  document.getElementById("download-skill").addEventListener("click", function () {
    if (state.composition) downloadText("SKILL.md", generateSkillMd(state.composition));
  });
  document.getElementById("download-plan").addEventListener("click", function () {
    if (state.composition) downloadText("plan.md", generatePlanMd(state.composition));
  });

  /* ?task= auto-compose (screenshots / demos / shareable links). */
  var params = new URLSearchParams(window.location.search);
  var taskParam = params.get("task");
  var topParam = params.get("top");
  if (topParam && document.querySelector('#top-n option[value="' + topParam + '"]')) {
    document.getElementById("top-n").value = topParam;
  }
  if (taskParam) {
    input.value = taskParam;
    state.pendingTask = taskParam;
  }

  loadCatalogue();
  loadGallery();
}

if (typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
}

/* Exported for contract tests / node-based verification; unused in browser. */
if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    PHASES: PHASES, PHASE_CUES: PHASE_CUES, tokenize: tokenize, stem: stem,
    buildIndex: buildIndex, retrieve: retrieve, assignPhase: assignPhase,
    findConflicts: findConflicts, compose: compose, slugify: slugify,
    generateSkillMd: generateSkillMd, generatePlanMd: generatePlanMd
  };
}
