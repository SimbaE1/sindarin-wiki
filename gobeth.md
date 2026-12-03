---
layout: default
title: Gobeth
permalink: /gobeth/
---

# Gobeth <small>— Word list</small>

Every word used in Parf Ist, with its source. Words tagged <span class="tag tag-C">C</span> were coined or given a new meaning **in this wiki** and are the first candidates for replacement. Sources: [Eldamo](https://eldamo.org) and the neologism creators it credits.

<p class="legend"><span class="tag tag-A">A</span> attested (Tolkien) · <span class="tag tag-E">E</span> early Tolkien, adapted · <span class="tag tag-N">N</span> community neologism · <span class="tag tag-C">C</span> coined here · <span class="tag tag-q">?</span> uncertain meaning</p>

<table>
<thead><tr><th>Sindarin</th><th>English</th><th>Source</th><th>Note</th><th>Used in</th></tr></thead>
<tbody>
{% for w in site.data.gobeth %}<tr><td lang="sjn"><em>{{ w.sindarin }}</em></td><td>{{ w.english }}</td><td><span class="tag tag-{{ w.tag | replace: '?', 'q' }}">{{ w.tag }}</span></td><td>{{ w.note }}</td><td>{% for p in w.pages %}<a href="{{ '/pennais/' | append: p | append: '/' | relative_url }}">{{ p }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td></tr>
{% endfor %}
</tbody>
</table>
