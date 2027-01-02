---
layout: academic
title: Sitemap
permalink: /sitemap/
redirect_from:
  - /page-archive/
  - /collection-archive/
  - /categories/
  - /tags/
---
<div class="index-head"><h1>Sitemap</h1></div>

- [Home]({{ '/' | relative_url }})
- [Research]({{ '/research/' | relative_url }})
{% for group in site.data.research %}  - [{{ group.label }}]({{ '/research/' | relative_url }}#{{ group.id }})
{% endfor %}- [Bio]({{ '/bio/' | relative_url }})
- [Curriculum vitae]({{ '/cv/' | relative_url }})
- [Privacy]({{ '/privacy/' | relative_url }})
- [XML sitemap]({{ '/sitemap.xml' | relative_url }})

## Papers

{% for group in site.data.research %}{% for paper in group.papers %}{% if paper.slug %}- [{{ paper.title }}]({{ '/research/' | append: paper.slug | append: '/' | relative_url }})
{% endif %}{% endfor %}{% endfor %}
