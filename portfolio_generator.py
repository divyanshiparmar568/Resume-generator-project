"""
Portfolio Generator Module

Generates a modern, responsive, data-driven developer portfolio HTML
from structured JSON resume data returned by the Gemini AI extraction service.

Strict Constraints:
- No profile photos or image placeholders.
- Zero fake data, zero placeholder URLs, zero empty cards/sections.
- Dynamic section numbering (01, 02, 03...).
- Completely conditional navigation, social links, buttons, and sections.
- No em dashes anywhere in generated content.
"""

import html
import json
import re
from pathlib import Path
from urllib.parse import quote, urlparse

BASE_DIR = Path(__file__).resolve().parent


def load_resume(file_path="gemini_resume.json"):
    """Load the Gemini structured resume data from disk."""
    json_path = BASE_DIR / file_path
    if not json_path.exists():
        raise FileNotFoundError(f"'{file_path}' not found. Please run gemini_service.py first.")

    with json_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"'{file_path}' must contain a JSON object.")

    return data


def text(value):
    """Return escaped, stripped text or an empty string for missing values."""
    if value is None:
        return ""
    val_str = str(value).strip()
    # Replace any em dashes and en dashes with standard hyphens
    val_str = val_str.replace("—", "-").replace("–", "-")
    return html.escape(val_str, quote=True)


def raw_text(value):
    """Return stripped text for safe internal checks before HTML escaping."""
    if value is None:
        return ""
    val_str = str(value).strip()
    return val_str.replace("—", "-").replace("–", "-")


def items(values):
    """Return non-empty string values from an expected JSON list."""
    if not isinstance(values, list):
        return []
    return [raw_text(value) for value in values if raw_text(value)]


def records(values):
    """Return dictionary entries from an expected JSON list."""
    if not isinstance(values, list):
        return []
    return [value for value in values if isinstance(value, dict)]


def valid_url(value):
    """Accept only complete HTTP(S) links; return empty string for invalid links."""
    candidate = raw_text(value)
    if not candidate:
        return ""
    parsed = urlparse(candidate)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return html.escape(candidate, quote=True)
    if candidate.startswith("github.com/") or candidate.startswith("linkedin.com/"):
        full = f"https://{candidate}"
        return html.escape(full, quote=True)
    return ""


# SVG Icons Library (Clean, Accessible, Modern)
SOCIAL_ICONS = {
    "github": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path></svg>',
    "linkedin": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path><rect x="2" y="9" width="4" height="12"></rect><circle cx="4" cy="4" r="2"></circle></svg>',
    "twitter": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M23 3a10.9 10.9 0 0 1-3.14 1.53 4.48 4.48 0 0 0-7.86 3v1A10.66 10.66 0 0 1 3 4s-4 9 5 13a11.64 11.64 0 0 1-7 2c9 5 20 0 20-11.5a4.5 4.5 0 0 0-.08-.83A7.72 7.72 0 0 0 23 3z"></path></svg>',
    "instagram": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line></svg>',
    "behance": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h6a3 3 0 0 1 0 6H3V8z"></path><path d="M3 14h7a3 3 0 0 1 0 6H3v-6z"></path><line x1="15" y1="9" x2="21" y2="9"></line><path d="M21 13a3.5 3.5 0 0 0-7 0v2a3.5 3.5 0 0 0 7 0"></path></svg>',
    "dribbble": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><path d="M19.13 5.09C15.22 9.14 10 10.44 2.25 10.94"></path><path d="M21.75 12.84c-6.62-1.41-12.14 1-16.38 6.32"></path><path d="M8.56 2.75c4.37 6 6 9.42 8 17.72"></path></svg>',
    "youtube": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22.54 6.42a2.78 2.78 0 0 0-1.94-2C18.88 4 12 4 12 4s-6.88 0-8.6.46a2.78 2.78 0 0 0-1.94 2A29 29 0 0 0 1 11.75a29 29 0 0 0 .46 5.33A2.78 2.78 0 0 0 3.4 19c1.72.46 8.6.46 8.6.46s6.88 0 8.6-.46a2.78 2.78 0 0 0 1.94-2 29 29 0 0 0 .46-5.25 29 29 0 0 0-.46-5.33z"></path><polygon points="9.75 15.02 15.5 11.75 9.75 8.48 9.75 15.02"></polygon></svg>',
    "portfolio": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>',
}


def section_wrapper(section_id, num_str, title, content, extra_class=""):
    """Build a section container only when it contains non-empty content."""
    if not content:
        return ""

    class_name = f"section {extra_class}".strip()
    heading_id = f"{section_id}-heading"
    num_badge = f'<span class="section-num">{num_str} /</span> ' if num_str else ""

    return f'''<section class="{class_name}" id="{section_id}" aria-labelledby="{heading_id}">
    <div class="section-header">
        <h2 class="section-title" id="{heading_id}">{num_badge}{text(title)}</h2>
    </div>
    {content}
</section>'''


def social_links_to_html(contact):
    """Build social links list ONLY for links that actually exist in resume."""
    if not isinstance(contact, dict):
        return ""

    links = []
    platforms = [
        ("github", "GitHub", contact.get("github")),
        ("linkedin", "LinkedIn", contact.get("linkedin")),
        ("twitter", "Twitter", contact.get("twitter")),
        ("instagram", "Instagram", contact.get("instagram")),
        ("behance", "Behance", contact.get("behance")),
        ("dribbble", "Dribbble", contact.get("dribbble")),
        ("youtube", "YouTube", contact.get("youtube")),
        ("portfolio", "Website", contact.get("portfolio")),
    ]

    for key, label, raw_val in platforms:
        val = raw_text(raw_val)
        if not val:
            continue
        link_url = valid_url(val)
        if not link_url:
            if key == "github" and "/" not in val:
                link_url = f"https://github.com/{quote(val)}"
            elif key == "linkedin" and "/" not in val:
                link_url = f"https://linkedin.com/in/{quote(val)}"
            elif key == "twitter" and "/" not in val:
                link_url = f"https://twitter.com/{quote(val)}"
            else:
                continue

        icon_svg = SOCIAL_ICONS.get(key, SOCIAL_ICONS["portfolio"])
        links.append(
            f'<a class="social-link-item" href="{link_url}" target="_blank" rel="noopener noreferrer" aria-label="{label} Profile" title="{label}">'
            f'{icon_svg}'
            f'</a>'
        )

    if not links:
        return ""

    return f'''<div class="hero-social-wrap">
    <span class="hero-social-label">Find Me On</span>
    <div class="social-links-list">
        {"".join(links)}
    </div>
</div>'''


def hero_to_html(data, visible_sections):
    """Build the Hero section dynamically based on verified resume data."""
    name = raw_text(data.get("name")) or "Professional Portfolio"
    headline = raw_text(data.get("headline"))
    summary = raw_text(data.get("professional_summary"))
    contact = data.get("contact", {}) if isinstance(data.get("contact"), dict) else {}

    name_html = f'<h1 class="hero-name">{text(name)}</h1>'
    headline_html = f'<p class="hero-headline">{text(headline)}</p>' if headline else ""
    summary_html = f'<p class="hero-summary">{text(summary)}</p>' if summary else ""
    social_html = social_links_to_html(contact)

    buttons = []
    has_projects = bool(items(data.get("projects", [])) or records(data.get("projects", [])))

    if has_projects:
        proj_icon = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>'
        buttons.append(
            f'<a class="btn btn-primary" href="#projects">'
            f'{proj_icon}<span>View Projects</span></a>'
        )

    actions_html = f'<div class="hero-actions">{"".join(buttons)}</div>' if buttons else ""

    skills_list = items(data.get("skills", []))
    projects_list = records(data.get("projects", []))
    certs_list = items(data.get("certifications", []))
    edu_list = records(data.get("education", []))

    stat_boxes = []
    if projects_list:
        stat_boxes.append(f'<div class="stat-item"><div class="stat-num">{len(projects_list)}+</div><div class="stat-label">Projects Built</div></div>')
    if skills_list:
        stat_boxes.append(f'<div class="stat-item"><div class="stat-num">{len(skills_list)}+</div><div class="stat-label">Core Skills</div></div>')
    if certs_list:
        stat_boxes.append(f'<div class="stat-item"><div class="stat-num">{len(certs_list)}</div><div class="stat-label">Certifications</div></div>')
    elif edu_list:
        stat_boxes.append(f'<div class="stat-item"><div class="stat-num">{len(edu_list)}</div><div class="stat-label">Qualifications</div></div>')

    stats_grid_html = f'<div class="showcase-stats-grid">{"".join(stat_boxes)}</div>' if stat_boxes else ""

    top_pills = []
    for sk in skills_list[:5]:
        top_pills.append(f'<span class="showcase-pill">{text(sk)}</span>')
    pills_html = f'<div class="showcase-pills">{"".join(top_pills)}</div>' if top_pills else ""

    rail_items = []
    for sec_id, sec_data in visible_sections.items():
        rail_items.append(f'<a class="rail-item" href="#{sec_id}">{sec_data["num"]}</a>')
    vertical_rail_html = f'<div class="vertical-rail" aria-hidden="true">{"".join(rail_items)}</div>' if rail_items else ""

    return f'''<section class="hero-section" id="home" aria-labelledby="hero-name-heading">
    <div class="hero-grid">
        <div class="hero-content">
            <div class="hero-eyebrow">Hello, I'm</div>
            <div id="hero-name-heading">{name_html}</div>
            {headline_html}
            {summary_html}
            {social_html}
            {actions_html}
        </div>

        <div class="hero-visual">
            <div class="showcase-card">
                <div class="showcase-status">
                    <span class="status-dot"></span>
                    <span>Available for opportunities</span>
                </div>
                {stats_grid_html}
                {pills_html}
            </div>
            {vertical_rail_html}
        </div>
    </div>
</section>'''


def skills_to_html(skills):
    """Build skills tags."""
    tags = [f'<div class="skill-tag">{text(s)}</div>' for s in items(skills)]
    if not tags:
        return ""
    return f'<div class="skills-grid">{"".join(tags)}</div>'


def projects_to_html(projects):
    """Build project cards with conditional GitHub and Live Demo buttons."""
    cards = []
    for proj in records(projects):
        title = raw_text(proj.get("title"))
        description = raw_text(proj.get("description"))
        technologies = items(proj.get("technologies", []))
        github_link = valid_url(proj.get("github"))
        demo_link = valid_url(proj.get("demo"))

        if not any((title, description, technologies, github_link, demo_link)):
            continue

        title_html = f'<h3 class="project-title">{text(title)}</h3>' if title else ""
        desc_html = f'<p class="project-description">{text(description)}</p>' if description else ""

        tech_pills = [f'<span class="project-tech-pill">{text(t)}</span>' for t in technologies]
        tech_html = f'<div class="project-tech-list">{"".join(tech_pills)}</div>' if tech_pills else ""

        action_buttons = []
        if github_link:
            gh_icon = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path></svg>'
            action_buttons.append(
                f'<a class="btn-project" href="{github_link}" target="_blank" rel="noopener noreferrer">{gh_icon}<span>View Code</span></a>'
            )
        if demo_link:
            demo_icon = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>'
            action_buttons.append(
                f'<a class="btn-project" href="{demo_link}" target="_blank" rel="noopener noreferrer">{demo_icon}<span>Live Demo</span></a>'
            )

        actions_html = f'<div class="project-actions">{"".join(action_buttons)}</div>' if action_buttons else ""

        cards.append(
            f'<article class="project-card">'
            f'<div>{title_html}{desc_html}{tech_html}</div>'
            f'{actions_html}'
            f'</article>'
        )

    return f'<div class="projects-grid">{"".join(cards)}</div>' if cards else ""


def experience_to_html(experience):
    """Build experience timeline handling missing fields cleanly."""
    items_list = []
    for entry in records(experience):
        role = raw_text(entry.get("role"))
        company = raw_text(entry.get("company"))
        duration = raw_text(entry.get("duration"))
        description = raw_text(entry.get("description"))

        if not any((role, company, duration, description)):
            continue

        role_html = f'<h3 class="timeline-role">{text(role)}</h3>' if role else ""
        comp_html = f'<div class="timeline-company">{text(company)}</div>' if company else ""
        dur_html = f'<div class="timeline-meta">{text(duration)}</div>' if duration else ""
        desc_html = f'<p class="timeline-copy">{text(description)}</p>' if description else ""

        items_list.append(
            f'<article class="timeline-item">'
            f'<div class="timeline-marker" aria-hidden="true"></div>'
            f'<div class="timeline-card">{role_html}{comp_html}{dur_html}{desc_html}</div>'
            f'</article>'
        )

    return f'<div class="timeline">{"".join(items_list)}</div>' if items_list else ""


def education_to_html(education):
    """Build education grid."""
    cards = []
    for entry in records(education):
        degree = raw_text(entry.get("degree"))
        institution = raw_text(entry.get("institution"))
        duration = raw_text(entry.get("duration"))

        if not any((degree, institution, duration)):
            continue

        deg_html = f'<h3 class="education-degree">{text(degree)}</h3>' if degree else ""
        inst_html = f'<div class="education-institution">{text(institution)}</div>' if institution else ""
        dur_html = f'<div class="education-duration">{text(duration)}</div>' if duration else ""

        cards.append(
            f'<article class="education-card">{deg_html}{inst_html}{dur_html}</article>'
        )

    return f'<div class="education-grid">{"".join(cards)}</div>' if cards else ""


def certifications_to_html(certifications):
    """Build certifications highlight blocks."""
    cards = []
    cert_icon = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"></path></svg>'

    for cert in items(certifications):
        cards.append(
            f'<div class="highlight-card">'
            f'<div class="highlight-icon">{cert_icon}</div>'
            f'<div class="highlight-text">{text(cert)}</div>'
            f'</div>'
        )

    return f'<div class="highlights-grid">{"".join(cards)}</div>' if cards else ""


def achievements_to_html(achievements):
    """Build achievements highlight blocks."""
    cards = []
    trophy_icon = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"></path><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"></path><path d="M4 22h16"></path><path d="M10 14.66V17c0 .55-.45 1-1 1H8v2h8v-2h-1c-.55 0-1-.45-1-1v-2.34c2.81-.87 4.82-3.4 4.82-6.66V4H5.18v4c0 3.26 2.01 5.79 4.82 6.66z"></path></svg>'

    for ach in items(achievements):
        cards.append(
            f'<div class="highlight-card">'
            f'<div class="highlight-icon">{trophy_icon}</div>'
            f'<div class="highlight-text">{text(ach)}</div>'
            f'</div>'
        )

    return f'<div class="highlights-grid">{"".join(cards)}</div>' if cards else ""


def contact_to_html(contact):
    """Build contact cards grid only for fields that actually exist."""
    if not isinstance(contact, dict):
        return ""

    email = raw_text(contact.get("email"))
    phone = raw_text(contact.get("phone"))
    location = raw_text(contact.get("location"))

    cards = []

    if email:
        escaped_email = text(email)
        mail_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>'
        cards.append(
            f'<a class="contact-card" href="mailto:{escaped_email}">'
            f'<div class="contact-icon-box">{mail_icon}</div>'
            f'<div class="contact-details"><span class="contact-label">Email</span><span class="contact-val">{escaped_email}</span></div>'
            f'</a>'
        )

    if phone:
        escaped_phone = text(phone)
        phone_uri = html.escape(quote(phone, safe="+()- "), quote=True)
        phone_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
        cards.append(
            f'<a class="contact-card" href="tel:{phone_uri}">'
            f'<div class="contact-icon-box">{phone_icon}</div>'
            f'<div class="contact-details"><span class="contact-label">Phone</span><span class="contact-val">{escaped_phone}</span></div>'
            f'</a>'
        )

    if location:
        loc_icon = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>'
        cards.append(
            f'<div class="contact-card">'
            f'<div class="contact-icon-box">{loc_icon}</div>'
            f'<div class="contact-details"><span class="contact-label">Location</span><span class="contact-val">{text(location)}</span></div>'
            f'</div>'
        )

    return f'<div class="contact-grid">{"".join(cards)}</div>' if cards else ""


def navigation_to_html(visible_sections):
    """Build clean navigation links for all non-empty sections."""
    nav_links = [
        '<a class="nav-link is-active" href="#home">Home</a>'
    ]

    for sec_id, sec_data in visible_sections.items():
        nav_links.append(
            f'<a class="nav-link" href="#{sec_id}">{sec_data["label"]}</a>'
        )

    return "".join(nav_links)


def render_portfolio(data):
    """
    Accept a parsed resume dictionary and return a complete, self-contained HTML string.
    Dynamically constructs only the sections present in the resume.
    """
    if not isinstance(data, dict):
        data = {}

    name = raw_text(data.get("name"))
    summary = raw_text(data.get("professional_summary"))
    contact = data.get("contact", {}) if isinstance(data.get("contact"), dict) else {}

    # 1. Determine raw section contents
    about_raw = f'<div class="about-card"><p class="about-prose">{text(summary)}</p></div>' if summary else ""
    skills_raw = skills_to_html(data.get("skills", []))
    projects_raw = projects_to_html(data.get("projects", []))
    experience_raw = experience_to_html(data.get("experience", []))
    education_raw = education_to_html(data.get("education", []))
    certifications_raw = certifications_to_html(data.get("certifications", []))
    achievements_raw = achievements_to_html(data.get("achievements", []))
    languages_raw = skills_to_html(data.get("languages", []))
    interests_raw = skills_to_html(data.get("interests", []))
    contact_raw = contact_to_html(contact)

    # 2. Candidate section definitions in presentation order
    candidate_sections = [
        ("about", "About", about_raw),
        ("skills", "Skills", skills_raw),
        ("projects", "Projects", projects_raw),
        ("experience", "Experience", experience_raw),
        ("education", "Education", education_raw),
        ("certifications", "Certifications", certifications_raw),
        ("achievements", "Achievements", achievements_raw),
        ("languages", "Languages", languages_raw),
        ("interests", "Interests", interests_raw),
        ("contact", "Contact", contact_raw),
    ]

    # 3. Assign dynamic sequential 2-digit numbers ONLY to non-empty sections
    visible_sections = {}
    section_counter = 1

    for sec_id, label, content in candidate_sections:
        if content:
            num_str = f"{section_counter:02d}"
            section_counter += 1
            visible_sections[sec_id] = {
                "num": num_str,
                "label": label,
                "html": section_wrapper(sec_id, num_str, label, content),
            }

    # 4. Build Hero
    hero_html = hero_to_html(data, visible_sections)

    # 5. Load portfolio template
    template_path = BASE_DIR / "templates" / "template.html"
    if not template_path.exists():
        raise FileNotFoundError(f"Portfolio HTML template not found at '{template_path}'.")

    with template_path.open("r", encoding="utf-8") as file:
        template_content = file.read()

    # 6. Inline CSS for fully self-contained HTML export
    css_candidates = [
        BASE_DIR / "static" / "css" / "portfolio.css",
        BASE_DIR / "static" / "css" / "style.css",
    ]

    css_content = ""
    for css_cand in css_candidates:
        if css_cand.exists():
            with css_cand.open("r", encoding="utf-8") as file:
                css_content = file.read()
            break

    if css_content:
        template_content = template_content.replace(
            '<link rel="stylesheet" href="style.css">',
            f"<style>\n{css_content}\n</style>"
        )

    # 7. Prepare replacements
    brand_name = text(name) or "Portfolio"
    page_title = f"{text(name)} | Developer Portfolio" if name else "Developer Portfolio"

    replacements = {
        "page_title": page_title,
        "brand": brand_name,
        "nav_links": navigation_to_html(visible_sections),
        "hero": hero_html,
        "about": visible_sections.get("about", {}).get("html", ""),
        "skills": visible_sections.get("skills", {}).get("html", ""),
        "projects": visible_sections.get("projects", {}).get("html", ""),
        "experience": visible_sections.get("experience", {}).get("html", ""),
        "education": visible_sections.get("education", {}).get("html", ""),
        "certifications": visible_sections.get("certifications", {}).get("html", ""),
        "achievements": visible_sections.get("achievements", {}).get("html", ""),
        "languages": visible_sections.get("languages", {}).get("html", ""),
        "interests": visible_sections.get("interests", {}).get("html", ""),
        "contact": visible_sections.get("contact", {}).get("html", ""),
        "footer_name": brand_name,
    }

    rendered = template_content
    for key, value in replacements.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)

    # Clean any unreplaced placeholders
    rendered = re.sub(r"\{\{[a-zA-Z0-9_]+\}\}", "", rendered)

    return rendered


def main():
    """CLI entry point to generate portfolio.html from gemini_resume.json."""
    resume_data = load_resume("gemini_resume.json")
    rendered_html = render_portfolio(resume_data)

    output_path = BASE_DIR / "portfolio.html"
    with output_path.open("w", encoding="utf-8") as file:
        file.write(rendered_html)

    print("\nPortfolio HTML generated successfully!")
    print(f"Created '{output_path.name}'")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Error in portfolio generator: {error}")
        raise SystemExit(1)
