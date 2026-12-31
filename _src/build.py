#!/usr/bin/env python3
"""Builds the site from content.json and template.html.

    python3 _src/build.py           write the pages
    python3 _src/build.py --check   fail if the published pages are out of date

Edit content.json, run this, then commit. Do not edit the generated pages
(index.html, engineering/, ai-training/, research/, llms.txt, sitemap.xml).
tailwind.css only holds the Tailwind classes already in use, so a new class
needs a rule added there.
"""
import copy
import html
import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SITE = "https://saadkhalid-git.github.io/"
LINKEDIN = "https://www.linkedin.com/in/saadkhalidgill/"
EMAIL = "tosaadkhalid@gmail.com"

C = json.loads((SRC / "content.json").read_text())
SCHEMA = json.loads((SRC / "schema.json").read_text())
TEMPLATE = (SRC / "template.html").read_text()
TRACKS = C["tracks"]

ARROW = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 5l7 7-7 7"/></svg>'
OUT = ARROW.replace("M5 12h14M13 5l7 7-7 7", "M7 17L17 7M9 7h8v8")


def e(text):
    return html.escape(text, quote=False)


def pick(field, track):
    """Track-specific wording if there is some, otherwise the default."""
    return field.get(track, field["default"])


def on(items, track):
    return [i for i in items if track in i["tracks"]]


# ---------- pieces ----------

def section(id_, eyebrow, heading, body, intro="", aliases=()):
    spans = "".join(f'<span id="{a}"></span>' for a in aliases)
    intro = f'<p class="mt-5 text-lg" style="color: var(--muted);">{e(intro)}</p>' if intro else ""
    return f'''    <section id="{id_}" class="relative py-16">
      {spans}
      <div class="mx-auto max-w-7xl px-6 lg:px-10">
        <div class="reveal max-w-3xl">
          <div class="eyebrow mb-5">{e(eyebrow)}</div>
          <h2 class="font-display text-4xl sm:text-5xl font-semibold tracking-tight leading-[1.1]">{heading}</h2>
          {intro}
        </div>
{body}
      </div>
    </section>
'''


def accent(text):
    return f'<span class="accent-text">{e(text)}</span>'


def tags(names, first_accent=False):
    return "".join(
        f'<span class="tag{" tag-accent" if first_accent and i == 0 else ""}">{e(n)}</span>'
        for i, n in enumerate(names))


def timeline_item(title, meta, text, below, current=False, small=False):
    dot = ("box-shadow: 0 0 0 4px color-mix(in oklab, var(--accent) 25%, transparent);"
           if current else "opacity: 0.6;")
    size = "text-lg" if small else "text-xl"
    return f'''          <div class="reveal relative">
            <div class="absolute -left-10 top-2 h-6 w-6 rounded-full flex items-center justify-center" style="background: var(--bg); border: 1px solid var(--border-strong);">
              <span class="h-2 w-2 rounded-full" style="background: var(--accent); {dot}"></span>
            </div>
            <div class="glass rounded-2xl p-6">
              <div class="flex flex-wrap items-baseline justify-between gap-2">
                <h3 class="font-display {size} font-semibold">{title}</h3>
                <span class="text-xs font-mono" style="color: var(--muted);">{e(meta)}</span>
              </div>
              <p class="mt-2" style="color: var(--muted);">{e(text)}</p>
              <div class="mt-3 flex flex-wrap gap-1.5">{below}</div>
            </div>
          </div>
'''


def job(j, track=None):
    title = f'{e(j["role"])} · {e(j["company"])}'
    if j.get("note"):
        title += f' <span style="color: var(--accent);">{e(j["note"])}</span>'
    if track:
        below = tags(pick(j["tags"], track), first_accent=j.get("current", False))
    else:
        below = "".join(
            f'<a class="tag tag-accent track-label" href="/{t}/">{e(TRACKS[t]["name"])}</a>' for t in j["tracks"]
        ) + tags(pick(j["tags"], None))
    return timeline_item(title, f'{j["dates"]} · {j["place"]}', pick(j["text"], track), below,
                         j.get("current", False), j.get("small", False))


def timeline(items):
    return f'        <div class="mt-12 timeline pl-10 space-y-7 max-w-4xl">\n{"".join(items)}        </div>'


def featured(p, track):
    steps = "<br />".join(e(s).replace("→", '<span class="arrow">→</span>') for s in p["steps"])
    return f'''          <div class="reveal featured-card glass glow-border rounded-2xl p-7">
            <div class="flex items-start justify-between gap-3 mb-4">
              <div>
                <div class="font-mono text-[11px] mb-2" style="color: var(--muted);">{e(p["org"])}</div>
                <h3 class="font-display text-2xl font-semibold leading-tight">{e(p["name"])}</h3>
              </div>
              <span class="private-badge">Private</span>
            </div>
            <p class="text-sm leading-relaxed" style="color: var(--muted);">{e(pick(p["text"], track))}</p>
            <div class="ascii-pipeline mt-5">{steps}</div>
            <div class="mt-5 flex flex-wrap gap-1.5">{tags(pick(p["tags"], track), True)}</div>
            <div class="mt-5 pt-5 text-xs font-mono flex items-center justify-between" style="border-top: 1px solid var(--border); color: var(--muted);">
              <span>Private research code</span>
              <a href="mailto:{EMAIL}?subject={p["ask"]}" class="inline-flex items-center gap-1 hover:opacity-80" style="color: var(--accent);">Ask for a walkthrough {ARROW}</a>
            </div>
          </div>
'''


def small_project(p, track=None):
    inner = f'''<div class="flex items-start justify-between gap-2">
                <h3 class="font-display font-semibold">{e(p["name"])}</h3>
                {f'<span style="color: var(--accent);">{OUT}</span>' if p.get("url") else ""}
              </div>
              <p class="mt-2 text-sm" style="color: var(--muted);">{e(pick(p["text"], track))}</p>
              <div class="mt-3 flex flex-wrap gap-1">{tags(pick(p["tags"], track))}</div>'''
    if p.get("url"):
        return f'            <a href="{p["url"]}" target="_blank" rel="noopener" class="glass glow-border rounded-xl p-5">{inner}</a>\n'
    return f'            <div class="glass rounded-xl p-5">{inner}</div>\n'


def small_grid(projects, track=None):
    return ('        <div class="reveal mt-6 grid md:grid-cols-2 xl:grid-cols-3 gap-4">\n'
            + "".join(small_project(p, track) for p in projects) + "        </div>")


def track_cards(names):
    cols = "lg:grid-cols-3" if len(names) == 3 else "lg:grid-cols-2"
    cards = "".join(f'''          <a href="/{t}/" class="reveal track-card glass glow-border rounded-2xl p-7">
            <h3 class="font-display text-2xl font-semibold leading-tight">{e(TRACKS[t]["name"])}</h3>
            <p class="mt-2" style="color: var(--ink-soft);">{e(TRACKS[t]["card"])}</p>
            <p class="mt-3 text-sm" style="color: var(--muted);">{e(TRACKS[t]["at"])}</p>
            <span class="go inline-flex items-center gap-2">See {e(TRACKS[t]["name"])} {ARROW}</span>
          </a>
''' for t in names)
    return f'        <div class="mt-10 grid {cols} gap-6">\n{cards}        </div>'


def education_cards(items):
    return "".join(f'''          <div class="reveal glass rounded-2xl p-6">
            <div class="text-xs font-mono uppercase tracking-[0.18em]" style="color: var(--accent);">{e(i["level"])} · {e(i["dates"])}</div>
            <div class="mt-3 font-display text-lg font-semibold">{e(i["school"])}</div>
            <div class="text-sm mt-1" style="color: var(--muted);">{e(i["detail"])}</div>
            <div class="mt-4 text-sm" style="color: var(--ink-soft);">{e(i["subject"])}</div>
          </div>
''' for i in items)


def certificate_cards(items):
    return "".join(f'''          <div class="reveal glass rounded-2xl p-5">
            <div class="text-xs font-mono uppercase tracking-[0.18em]" style="color: var(--accent);">{e(i["topic"])}</div>
            <div class="mt-2 font-display font-semibold">{e(i["name"])}</div>
            <div class="mt-1 text-sm" style="color: var(--muted);">{e(i["by"])}</div>
          </div>
''' for i in items)


def certificates(items):
    return section("certifications", "Certificates", f'Courses in {accent("retrieval and graphs")}.',
                   f'        <div class="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-5">\n{certificate_cards(items)}        </div>')


def button(href, label, primary=False, external=False):
    look = 'style="background: var(--ink); color: var(--bg);"' if primary else ""
    ext = 'target="_blank" rel="noopener"' if external else ""
    return (f'<a href="{href}" {ext} class="inline-flex items-center gap-2 rounded-xl {"" if primary else "glass "}px-5 py-3 text-sm font-semibold" {look}>'
            f'{e(label)} {OUT if external else ARROW}</a>')


def headline(lines):
    return (f'<h1 class="font-display font-semibold text-5xl sm:text-6xl xl:text-7xl leading-[1.02] tracking-tight">'
            f'{e(lines[0])}<br /><span class="accent-grad">{e(lines[1])}</span></h1>')


# ---------- pages ----------

def home():
    hero = f'''    <section class="relative flex items-center pt-32 pb-12">
      <div class="hero-glow"></div>
      <div class="mx-auto max-w-7xl px-6 lg:px-10 w-full">
        <div class="grid lg:grid-cols-12 gap-12 items-center">
          <div class="lg:col-span-7">
            <div class="pill mb-8"><span class="dot"></span><span style="color: var(--ink-soft);">Greater Paris</span></div>
            {headline(["Senior AI Software Engineer.", "Agents that ship."])}
            <p class="mt-8 max-w-xl text-lg leading-relaxed" style="color: var(--muted);">I'm <span style="color: var(--ink);">Saad Khalid</span>. I build LLM agents, tooling and evals, and the full-stack products around them. Previously on <span style="color: var(--ink);">Fin</span>, Intercom's AI agent. Now researching knowledge graphs at <span style="color: var(--ink);">SnT Luxembourg</span> and evaluating frontier models with <span style="color: var(--ink);">Mercor</span>.</p>
            <div class="mt-10 flex flex-wrap items-center gap-3">
              {button("#tracks", "See my work", primary=True)}
              {button(LINKEDIN, "Connect on LinkedIn", external=True)}
            </div>
          </div>
          <div class="lg:col-span-5">
            <div class="relative max-w-sm mx-auto">
              <div class="absolute -inset-6 rounded-[28px]" style="background: radial-gradient(60% 60% at 50% 40%, var(--glow-1), transparent 70%); filter: blur(8px);"></div>
              <div class="relative portrait">
                <div class="ring"></div>
                <img src="/me.jpg" alt="Portrait of Saad Khalid" width="701" height="1000" fetchpriority="high" decoding="async" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
'''
    tracks = section("tracks", "My work", f'Three kinds of {accent("work")}.', track_cards(list(TRACKS)),
                     "Pick one to see only the experience and projects behind it, or scroll on for everything.",
                     aliases=("projects", "skills"))
    honors = '''        <div class="reveal mt-8"><span class="honors">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
          <span><span style="color: var(--accent);">Star Performer of the Year</span> · Stella Technology, 2023</span>
        </span></div>
'''
    experience = section("experience", "All experience", f'Seven years across {accent("four countries")}.',
                         honors + timeline([job(j) for j in C["jobs"]]))
    more = section("more", "More on GitHub", f'Smaller {accent("machine learning")} projects.',
                   small_grid([p for p in C["projects"] if not p["tracks"]]))
    ink = lambda t: f'<span style="color: var(--ink);">{e(t)}</span>'
    about = f'''    <section id="about" class="relative py-16">
      <div class="mx-auto max-w-7xl px-6 lg:px-10">
        <div class="grid lg:grid-cols-12 gap-12">
          <div class="lg:col-span-5 reveal">
            <div class="eyebrow mb-5">About</div>
            <h2 class="font-display text-4xl sm:text-5xl font-semibold leading-[1.1] tracking-tight">Product engineering meets {accent("AI research")}.</h2>
          </div>
          <div class="lg:col-span-7 reveal space-y-5 text-lg leading-relaxed" style="color: var(--muted);">
            <p>I build AI systems that have to work inside real customer environments. At Intercom that meant {ink("Fin")}, where the model has to solve a customer's problem, not just sound like it does.</p>
            <p>I came to AI from full-stack engineering, including a lot of {ink("legacy migrations")}: Ember 1.13 to 2.0 at Inbox Health, PHP to a modern JavaScript stack at MicroAgility, and Protractor to Cypress at Cloudtek. That's why I care about the unglamorous half of AI work: pipelines, data checks, evals and monitoring.</p>
          </div>
        </div>
      </div>
    </section>
'''
    education = section("education", "Education", f'Trained in {accent("computer science")}, finished in {accent("AI systems")}.',
                        f'        <div class="mt-10 grid md:grid-cols-3 gap-5">\n{education_cards(C["education"])}        </div>')
    faq = section("faq", "Quick answers", f'What people usually {accent("ask first")}.',
                  '        <div class="mt-10 space-y-6 max-w-4xl">\n' + "".join(f'''          <div class="reveal glass rounded-2xl p-6">
            <h3 class="font-display text-lg font-semibold">{e(q)}</h3>
            <p class="mt-2" style="color: var(--muted);">{e(a)}</p>
          </div>
''' for q, a in C["faq"]) + "        </div>")
    return hero + tracks + experience + more + about + education + certificates(C["certificates"]) + faq


def track_page(t):
    T = TRACKS[t]
    hero = f'''    <section class="relative pt-32 pb-12">
      <div class="hero-glow"></div>
      <div class="relative mx-auto max-w-7xl px-6 lg:px-10 w-full">
        <div class="flex items-center gap-3 mb-8">
          <img src="/me.jpg" alt="Portrait of Saad Khalid" width="48" height="48" class="h-12 w-12 shrink-0 rounded-full object-cover object-top" />
          <div>
            <div class="font-display font-semibold">Saad Khalid</div>
            <div class="text-sm" style="color: var(--muted);">{e(T["name"])} · Greater Paris</div>
          </div>
        </div>
        {headline(T["headline"])}
        <p class="mt-8 max-w-2xl text-lg leading-relaxed" style="color: var(--muted);">{e(T["summary"])}</p>
        <div class="mt-10 flex flex-wrap items-center gap-3">
          {button(LINKEDIN, "Connect on LinkedIn", primary=True, external=True)}
          {button("/#experience", "See all experience")}
        </div>
      </div>
    </section>
'''
    items = [job(j, t) for j in on(C["jobs"], t)]
    items += [timeline_item(f'{e(i["level"])} · {e(i["school"])}', i["dates"], i["subject"], "") for i in on(C["education"], t)]
    label = "Experience and study" if on(C["education"], t) else "Experience"
    experience = section("experience", label, f'Where I did {accent("this work")}.', timeline(items))

    projects = on(C["projects"], t)
    big = [p for p in projects if p.get("featured")]
    rest = [p for p in projects if not p.get("featured")]
    cols = "lg:grid-cols-2 " if len(big) > 1 else ""
    body = f'        <div class="mt-10 grid {cols}gap-6">\n{"".join(featured(p, t) for p in big)}        </div>\n'
    if rest:
        body += small_grid(rest, t)
    shown = section("projects", "Projects" if len(projects) > 1 else "Project", f'Selected {accent("work")}.', body)

    looks = ["cloud-core", "cloud-working", "cloud-mono"]
    groups = "".join(f'''          <div class="reveal">
            <h3 class="text-xs font-mono uppercase tracking-[0.18em] mb-4" style="color: var(--accent);">{e(name)}</h3>
            <div class="{look} flex flex-wrap">{"".join(f'<span class="chip">{e(s)}</span>' for s in names)}</div>
          </div>
''' for look, (name, names) in zip(looks, C["skills"][t].items()))
    skills = section("skills", "Skills", f'What I {accent("reach for")}.',
                     f'        <div class="mt-10 space-y-10 max-w-5xl">\n{groups}        </div>')
    certs = on(C["certificates"], t)
    others = section("more", "Keep looking", f'My other {accent("work")}.', track_cards([x for x in TRACKS if x != t]))
    return hero + experience + shown + skills + (certificates(certs) if certs else "") + others


def nav(current, cls):
    links = [(f"/{t}/", T["name"], t == current) for t, T in TRACKS.items()]
    links += [("/#experience", "All experience", False), ("#connect", "Connect", False)]
    return "".join(
        f'          <li><a class="{cls}" href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if here else ""}>{e(name)}</a></li>\n'
        for href, name, here in links)


def schema(t, meta, url):
    graph = copy.deepcopy(SCHEMA)
    if t:
        person, website = graph["@graph"][0], graph["@graph"][1]
        graph["@graph"] = [person, website, {
            "@type": "WebPage", "@id": url + "#page", "url": url, "name": meta["title"],
            "description": meta["description"], "isPartOf": {"@id": website["@id"]}, "about": {"@id": person["@id"]},
        }, {
            "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Saad Khalid", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": meta["name"], "item": url}],
        }]
    else:
        graph["@graph"][3]["mainEntity"] = [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in C["faq"]]
    return json.dumps(graph, indent=2, ensure_ascii=False).replace("</", "<\\/")


def page(t=None):
    meta = TRACKS[t] if t else C["home"]
    url = SITE + (f"{t}/" if t else "")
    values = {
        "title": html.escape(meta["title"]), "description": html.escape(meta["description"]), "url": url,
        "schema": schema(t, meta, url), "nav": nav(t, "nav-link"), "nav_mobile": nav(t, "nav-link block"),
        "content": track_page(t) if t else home(),
    }
    out = TEMPLATE
    for key, value in values.items():
        out = out.replace("{{" + key + "}}", value)
    note = "<!-- Generated by _src/build.py. Edit _src/content.json instead. -->\n"
    return out.replace("<!DOCTYPE html>\n", "<!DOCTYPE html>\n" + note, 1)


def llms():
    lines = [f'# {C["home"]["title"]}', "", f'> {C["home"]["description"]}', "", "## Identity", "",
             "- **Based in:** Greater Paris, France", f"- **LinkedIn:** {LINKEDIN}", f"- **Email:** {EMAIL}",
             "- **GitHub:** https://github.com/saadkhalid-git", f"- **Website:** {SITE}", "", "## Kinds of work", ""]
    lines += [f'- [{T["name"]}]({SITE}{t}/): {T["card"]} {T["at"]}.' for t, T in TRACKS.items()]
    lines += ["", "## Experience", ""]
    for j in C["jobs"]:
        lines.append(f'- **{j["role"]}, {j["company"]}** ({j["dates"]}, {j["place"]}): {j["text"]["default"]}')
    lines += ["", "**Honors:** Star Performer of the Year, Stella Technology (2023).", "", "## Projects", ""]
    lines += [f'- **{p["name"]}:** {p["text"]["default"]}' + (f' {p["url"]}' if p.get("url") else "") for p in C["projects"]]
    lines += ["", "## Education", ""]
    lines += [f'- **{i["school"]}:** {i["level"]}, {i["subject"]} ({i["dates"]})' for i in C["education"]]
    lines += ["", "## Certificates", ""]
    lines += [f'- {i["name"]}, {i["by"]}' for i in C["certificates"]]
    lines += ["", "## Citation", "", f"Please cite {SITE}", ""]
    return "\n".join(lines)


def sitemap():
    urls = "".join(f'''  <url>
    <loc>{SITE}{path}</loc>
    <lastmod>{C["updated"]}</lastmod>
  </url>
''' for path in [""] + [f"{t}/" for t in TRACKS])
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def main():
    files = {"index.html": page(), "llms.txt": llms(), "sitemap.xml": sitemap()}
    files.update({f"{t}/index.html": page(t) for t in TRACKS})
    if "--check" in sys.argv:
        stale = [n for n, text in files.items() if not (ROOT / n).exists() or (ROOT / n).read_text() != text]
        if stale:
            sys.exit("Out of date, run python3 _src/build.py: " + ", ".join(stale))
        print("All pages are up to date.")
        return
    for name, text in files.items():
        (ROOT / name).parent.mkdir(exist_ok=True)
        (ROOT / name).write_text(text)
        print("wrote", name)


if __name__ == "__main__":
    main()
