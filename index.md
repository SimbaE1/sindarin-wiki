---
layout: default
title: Annon
---
{% assign arts = site.pages | where: "layout", "article" | sort: "order" %}

# Mae govannen na Barf Ist!
<p class="english-title">Welcome to Parf Ist, a small encyclopedia written in Neo-Sindarin.</p>

**Parf Ist** i barf ist mi Lam Edhellen. Hí, {{ arts.size }} pennais sí. I phennais os Amar: Anor, nen, gelaidh, levain, gonodoed a laew naid egil.

Pi istog Sindarin, nesto i phennais!

{% assign doy = site.time | date: "%j" | plus: 0 %}{% assign idx = doy | modulo: arts.size %}{% assign f = arts[idx] %}
<div class="featured" markdown="0">
  <p class="featured-label">Pennas i aur <small>(Article of the day)</small> · Mi Parf Ist, {{ arts.size }} pennais.</p>
  <p><span class="featured-icon">{{ f.icon }}</span> <a href="{{ f.url | relative_url }}"><strong>{{ f.title }}</strong></a> <small>({{ f.english }})</small></p>
</div>

<div class="notice" markdown="1">
**About this project.** Parf Ist is a fan project: an encyclopedia about the real world, written in [Neo-Sindarin](https://eldamo.org/content/language-pages/lang-ns.html), the reconstructed form of J.R.R. Tolkien's Elvish language. The text was drafted by Claude (an AI) following a [house style guide]({{ '/paethas/' | relative_url }}), and **has not yet been checked by a fluent Sindarin writer**. Every article has an English translation and a list of its words, marked by source. See [Os i Pharf]({{ '/os-i-pharf/' | relative_url }}).
</div>

<details class="en" markdown="1">
<summary markdown="span">English translation of the welcome text</summary>

**Parf Ist** ("Book of Knowledge") is the book of knowledge in the Elvish tongue. Now there are {{ arts.size }} articles here. The articles are about the world: the Sun, water, trees, animals, computers and many other things.

If you know Sindarin, heal the articles!
</details>

## Pennais <small>— Articles</small>

{% for c in site.categories_order %}
### {{ c[0] }} <small>— {{ c[1] }}</small>
<div class="grid">
{% for a in arts %}{% if a.category == c[0] %}
<a class="card" href="{{ a.url | relative_url }}"><span class="ic">{{ a.icon }}</span><strong>{{ a.title }}</strong><span>{{ a.english }}</span><br><span class="lvl">{% if a.level == "beleg" %}veleg · advanced{% else %}dithen · simple{% endif %}</span></a>
{% endif %}{% endfor %}
</div>
{% endfor %}
