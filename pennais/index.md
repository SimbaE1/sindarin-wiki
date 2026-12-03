---
layout: default
title: Pennais
permalink: /pennais/
---
{% assign arts = site.pages | where: "layout", "article" | sort: "title" %}

# Pennais <small>— All articles</small>

| Sindarin | English | Pennas |
|---|---|---|
{% for a in arts %}| [{{ a.title }}]({{ a.url | relative_url }}) | {{ a.english }} | {% if a.level == "beleg" %}veleg (advanced){% else %}dithen (simple){% endif %} |
{% endfor %}
