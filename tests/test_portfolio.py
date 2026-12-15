from html.parser import HTMLParser
from pathlib import Path
import re
import struct
import unittest


SITE_DIR = Path(__file__).resolve().parents[1]
ROLE_TITLE = "Software Engineer"
HEADLINE = "Java | Spring Boot | PHP | React | PostgreSQL | MariaDB | Docker | Python | AWS | AI Engineering"
SITE_TAGLINE = "From real needs to reliable software"


class PortfolioParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.images = []
        self.links = []
        self.h1_depth = 0
        self.h1_text = []
        self.profile_headline_depth = 0
        self.profile_headline_text = []
        self.details_depth = 0
        self.credential_depth = 0
        self.visible_credentials = 0
        self.expanded_credentials = 0
        self.credential_dates = []
        self.technology_items = 0
        self.technology_icons = 0
        self.technology_icon_attrs = []
        self.course_thumbnails = []
        self.credential_thumbnail_counts = []
        self.current_credential_thumbnails = 0
        self.experience_details = 0
        self.experience_cards = []
        self.pdf_placeholder = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        element_id = attributes.get("id")
        if element_id:
            self.ids.add(element_id)

        if tag == "img":
            self.images.append(attributes)
            if "technology-icon" in attributes.get("class", "").split():
                self.technology_icons += 1
                self.technology_icon_attrs.append(attributes)
            if "course-thumbnail" in attributes.get("class", "").split():
                self.course_thumbnails.append(attributes)
                if self.credential_depth:
                    self.current_credential_thumbnails += 1
        if tag == "div" and "experience-details" in attributes.get("class", "").split():
            self.experience_details += 1
        if "experience-card" in attributes.get("class", "").split():
            self.experience_cards.append(attributes)
        if "profile-headline" in attributes.get("class", "").split():
            self.profile_headline_depth += 1
        if tag == "li" and "technology-item" in attributes.get("class", "").split():
            self.technology_items += 1
        if tag == "a":
            self.links.append(attributes.get("href", ""))
            if "Resume PDF" in attributes.get("aria-label", ""):
                self.pdf_placeholder = True
        if tag == "h1":
            self.h1_depth += 1
        if tag == "details":
            self.details_depth += 1
        if tag == "time" and self.credential_depth:
            self.credential_dates.append(attributes.get("datetime", ""))
        if tag == "article" and (
            "credential-item" in attributes.get("class", "").split()
            or "course-card" in attributes.get("class", "").split()
        ):
            self.credential_depth += 1
            self.current_credential_thumbnails = 0
            if self.details_depth:
                self.expanded_credentials += 1
            else:
                self.visible_credentials += 1

    def handle_endtag(self, tag):
        if tag == "h1" and self.h1_depth:
            self.h1_depth -= 1
        if tag == "p" and self.profile_headline_depth:
            self.profile_headline_depth -= 1
        if tag == "details" and self.details_depth:
            self.details_depth -= 1
        if tag == "article" and self.credential_depth:
            self.credential_thumbnail_counts.append(self.current_credential_thumbnails)
            self.credential_depth -= 1

    def handle_data(self, data):
        if self.h1_depth:
            self.h1_text.append(data)
        if self.profile_headline_depth:
            self.profile_headline_text.append(data)
        if "Resume PDF · add final file" in data:
            self.pdf_placeholder = True


class PortfolioRequirementsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (SITE_DIR / "index.html").read_text(encoding="utf-8")
        cls.css = (SITE_DIR / "css/styles.css").read_text(encoding="utf-8")
        cls.parser = PortfolioParser()
        cls.parser.feed(cls.html)

    def test_uses_approved_headline_without_seniority_label(self):
        for technology in HEADLINE.split(" | "):
            self.assertIn(technology, self.html)
        self.assertEqual("".join(self.parser.h1_text).strip(), ROLE_TITLE)

    def test_theme_picker_is_icon_only_and_available_before_stylesheet(self):
        trigger = self.html.index('id="theme-picker"')
        stylesheet = self.html.index('href="css/styles.css"')
        theme_script = self.html.index('src="js/theme.js"')
        self.assertLess(theme_script, stylesheet)
        picker = self.html[trigger:trigger + 1600]
        self.assertIn('<summary class="theme-picker-trigger"', picker)
        self.assertIn('aria-label="Theme: Automatic"', picker)
        self.assertIn('data-theme-choice="auto"', picker)
        self.assertIn('data-theme-choice="light"', picker)
        self.assertIn('data-theme-choice="dark"', picker)
        self.assertIn(">Automatic</span>", picker)
        self.assertIn(">Light</span>", picker)
        self.assertIn(">Dark</span>", picker)
        self.assertIn(':root[data-theme="dark"]', self.css)
        self.assertIn('color-scheme: dark;', self.css)

    def test_profile_options_match_social_surfaces_and_theme_button_is_at_header_edge(self):
        theme_picker = self.html.index('id="theme-picker"')
        contact = self.html.index('class="header-contact"')
        self.assertGreater(theme_picker, contact)
        actions = self.html.split('class="header-actions"', 1)[1].split("</div>", 1)[0]
        self.assertIn('class="header-contact"', actions)
        self.assertIn('id="theme-picker"', actions)
        self.assertRegex(
            self.css,
            r"\.header-actions\s*\{[^}]*display:\s*flex;[^}]*gap:\s*12px",
        )
        self.assertRegex(
            self.css,
            r"\.profile-facts li\s*\{[^}]*background:\s*var\(--social-surface\)",
        )
        self.assertIn("--portrait-surface: #eaf1f8;", self.css)

    def test_shiny_technology_tags_use_local_cc0_icon(self):
        shiny_tags = re.findall(
            r'<li><img class="project-tech-icon" '
            r'src="(assets/icons/technology/shiny[^"]*\.svg)" '
            r'alt="" aria-hidden="true" width="16" height="16"><span>Shiny</span></li>',
            self.html,
        )
        self.assertEqual(len(shiny_tags), 2)
        for relative_path in shiny_tags:
            self.assertTrue((SITE_DIR / relative_path).is_file(), relative_path)

    def test_back_to_top_control_is_right_aligned_and_appears_after_hero(self):
        self.assertRegex(
            self.html,
            r'<a\b[^>]*class="back-to-top"[^>]*href="#top"[^>]*hidden[^>]*>[\s\S]*?Back to top',
        )
        self.assertIn('src="js/back-to-top.js" defer', self.html)
        script = (SITE_DIR / "js/back-to-top.js").read_text(encoding="utf-8")
        self.assertIn('document.querySelector("#top")', script)
        self.assertIn('document.querySelector(".back-to-top")', script)
        self.assertIn("hero.getBoundingClientRect().bottom", script)
        self.assertRegex(
            self.css,
            r"\.back-to-top\s*\{[^}]*position:\s*fixed;[^}]*right:",
        )

    def test_experience_section_uses_approved_subtitle(self):
        experience = self.html.split('id="experience"', 1)[1].split("</section>", 1)[0]
        self.assertIn(
            "Designing and delivering software and digital products.",
            experience,
        )

    def test_has_profile_photo_and_resume_sections(self):
        self.assertTrue(
            any(
                image.get("src", "").endswith("assets/profile/retrtato-perfil-maior.png")
                and image.get("alt", "").strip()
                for image in self.parser.images
            )
        )
        self.assertTrue(
            {
                "main",
                "experience",
                "projects",
                "technologies",
                "education",
                "credentials",
                "contact",
            }.issubset(self.parser.ids)
        )

    def test_content_images_are_stored_under_assets(self):
        root_images = [
            path.name
            for path in SITE_DIR.iterdir()
            if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}
        ]
        self.assertEqual(root_images, [])

    def test_svg_assets_are_referenced_by_the_site(self):
        source_text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in SITE_DIR.rglob("*")
            if path.is_file() and path.suffix.lower() in {".html", ".css", ".js"}
        )
        unused_svgs = [
            path.relative_to(SITE_DIR).as_posix()
            for path in SITE_DIR.rglob("*.svg")
            if path.name != "favicon.svg"
            and path.relative_to(SITE_DIR).as_posix() not in source_text
        ]
        self.assertEqual(unused_svgs, [])

    def test_site_icons_are_kept_inside_assets(self):
        self.assertFalse((SITE_DIR / "technology").exists())
        root_svgs = [
            path.name
            for path in SITE_DIR.glob("*.svg")
            if path.name != "favicon.svg"
        ]
        self.assertEqual(root_svgs, [])

    def test_formal_education_includes_four_verified_programs(self):
        education = self.html.split('id="education"', 1)[1].split("</section>", 1)[0]
        entries = re.split(r"<li[^>]*>", education)[1:]
        self.assertEqual(len(entries), 4)
        expected = (
            ("Postgraduate in Java Applied Engineering", "Anhanguera", "In progress"),
            ("Professional Master’s in Professional and Technological Education", "Federal Institute of Espírito Santo (Ifes)", "2024"),
            ("MBA in Project Management", "Faculdade Pitágoras de Linhares", "2012"),
            ("Bachelor’s in Information Systems", "Faculdade Pitágoras de Linhares", "2006"),
        )
        for entry, (program, institution, date_text) in zip(entries, expected, strict=True):
            self.assertIn(program, entry)
            self.assertIn(institution, entry)
            self.assertIn(date_text, entry)

    def test_formal_education_uses_accessible_local_official_school_logos(self):
        education = self.html.split('id="education"', 1)[1].split("</section>", 1)[0]
        logo_tags = re.findall(r"<img\b[^>]*class=\"education-logo\"[^>]*>", education)
        self.assertEqual(len(logo_tags), 4)
        expected_assets = {
            "assets/organizations/ifesoficial_logo.jpeg",
            "assets/schools/anhanguera-logo.jpg",
            "assets/schools/pitagoras-logo.png",
        }
        actual_assets = [re.search(r'\bsrc="([^"]+)"', tag).group(1) for tag in logo_tags]
        self.assertEqual(
            set(actual_assets),
            expected_assets,
        )
        self.assertEqual(actual_assets.count("assets/schools/anhanguera-logo.jpg"), 1)
        self.assertEqual(actual_assets.count("assets/schools/pitagoras-logo.png"), 2)
        self.assertEqual(actual_assets.count("assets/organizations/ifesoficial_logo.jpeg"), 1)
        for tag in logo_tags:
            attributes = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', tag))
            self.assertEqual(attributes.get("alt"), "")
            self.assertEqual(attributes.get("aria-hidden"), "true")
            self.assertTrue((SITE_DIR / attributes["src"]).is_file())

    def test_ifes_professional_experience_uses_the_same_logo_as_masters_degree(self):
        experience = self.html.split('id="experience"', 1)[1].split("</section>", 1)[0]
        ifes_heading = next(
            (
                heading
                for heading in re.findall(
                    r'<h3 class="organization-heading">([\s\S]*?)</h3>',
                    experience,
                )
                if "IT Analyst · Instituto Federal do Espírito Santo (Ifes)" in heading
            ),
            None,
        )
        self.assertIsNotNone(ifes_heading)
        logo = re.search(r'<img\b[^>]*class="organization-logo"[^>]*>', ifes_heading)
        self.assertIsNotNone(logo)
        self.assertIn('src="assets/organizations/ifesoficial_logo.jpeg"', logo.group(0))

    def test_education_entries_use_the_shared_blur_reveal_with_generous_spacing(self):
        education = self.html.split('id="education"', 1)[1].split("</section>", 1)[0]
        entries = re.findall(r'<li class="reveal-on-scroll"[^>]*>', education)
        self.assertEqual(len(entries), 4)
        self.assertRegex(
            self.css,
            r"\.education-list li\s*\{[^}]*padding:\s*32px 0 40px",
        )

    def test_hivehue_experience_uses_local_company_logo(self):
        hive_experience = self.html.split('id="experience"', 1)[1].split('id="projects"', 1)[0]
        self.assertRegex(
            hive_experience,
            r'<h3 class="organization-heading"><img\b[^>]*src="assets/organizations/logo-hive\.jpeg"[^>]*alt=""[^>]*aria-hidden="true"[^>]*>HiveHue</h3>',
        )
        self.assertTrue((SITE_DIR / "assets/organizations/logo-hive.jpeg").is_file())

    def test_profile_has_wide_container_and_dock_target(self):
        self.assertIn('class="profile-dock"', self.html)
        self.assertRegex(self.css, r"\.portfolio-layout\s*\{[^}]*width:\s*min\(1440px")
        self.assertIn("--max-width: 1280px", self.css)

    def test_profile_identity_moves_without_hiding_hero_copy(self):
        profile = self.html.split('id="profile-identity"', 1)[1].split("</article>", 1)[0]
        hero = self.html.split('class="hero ', 1)[1].split("</section>", 1)[0]
        self.assertIn('id="profile-identity"', hero)
        self.assertIn('class="hero-composition"', hero)
        self.assertIn('class="profile-stage"', hero)
        self.assertIn('class="hero-copy"', hero)
        self.assertIn('class="profile-name"', profile)
        self.assertIn('class="profile-facts"', profile)
        self.assertNotIn("<h1", profile)
        self.assertNotIn("hero-summary", profile)
        self.assertIn('class="profile-subtitle">Building software and delivering IT solutions.</p>', hero)
        self.assertIn("10+ years in software and IT", hero)
        self.assertIn("local and remote teams", hero)
        self.assertLess(hero.index('class="profile-subtitle"'), hero.index('class="hero-summary"'))
        self.assertLess(hero.index('class="hero-summary"'), hero.index('class="hero-highlights"'))
        self.assertRegex(self.css, r"\.profile-subtitle\s*\{[^}]*font-size:[^}]*line-height:")
        social_links = profile.split('class="social-links"', 1)[1].split("</ul>", 1)[0]
        for label in ("@adrjr", "@adrj", "Email", "@adalto_jr"):
            self.assertIn(f">{label}</span>", social_links)
        self.assertIn("Adalto dos Reis Junior", profile)
        self.assertIn("Linhares / ES, Brazil", profile)
        self.assertNotIn(SITE_TAGLINE, hero)
        self.assertEqual(self.html.count('id="profile-identity"'), 1)
        self.assertEqual("".join(self.parser.h1_text).strip(), ROLE_TITLE)

    def test_profile_has_hero_grid_and_desktop_dock_rules(self):
        self.assertRegex(
            self.css,
            r"\.hero-composition\s*\{[^}]*display:\s*grid",
        )
        self.assertRegex(
            self.css,
            r"\.profile-stage:empty\s*\+\s*\.hero-copy\s*\{[^}]*grid-column:\s*1\s*/\s*-1",
        )
        self.assertIn('data-profile-state="docked"', self.css)
        self.assertRegex(self.css, r"\.profile-facts\s*\{[^}]*flex-direction:\s*column")

    def test_profile_docks_when_experience_enters_and_returns_to_hero(self):
        script_path = SITE_DIR / "js/profile-transition.js"
        self.assertIn('src="js/profile-transition.js"', self.html)
        self.assertTrue(script_path.is_file())
        script = script_path.read_text(encoding="utf-8")
        self.assertIn('id="profile-dock"', self.html)
        self.assertIn("initializeProfileDock", script)
        self.assertIn("rootMargin", script)
        self.assertIn("0.4", script)
        self.assertIn("profileState", script)
        self.assertIn("profile-transitioning", script)
        self.assertIn('window.addEventListener("scroll", scheduleUpdate', script)
        self.assertEqual(self.html.count('id="profile-identity"'), 1)
        self.assertIn("IntersectionObserver", script)
        self.assertIn("is-visible", script)
        self.assertRegex(self.css, r"@media\s*\(prefers-reduced-motion:\s*reduce\)")

    def test_hero_summary_and_highlights_share_color_and_summary_max_width(self):
        summary = self.css.split(".hero-summary {", 1)[1].split("}", 1)[0]
        highlights = self.css.split(".hero-highlights {", 1)[1].split("}", 1)[0]
        self.assertIn("max-width: 750px", summary)
        self.assertIn("color: var(--ink-muted)", summary)
        self.assertIn("color: var(--ink-muted)", highlights)

    def test_profile_photo_uses_full_hero_photo_in_polaroid(self):
        image = next(
            image for image in self.parser.images
            if image.get("src") == "assets/profile/retrtato-perfil-maior.png"
        )
        self.assertTrue(image.get("alt", "").strip())
        self.assertEqual(image.get("width"), "1122")
        self.assertEqual(image.get("height"), "1402")
        image_path = SITE_DIR / image["src"]
        self.assertTrue(image_path.is_file())
        image_data = image_path.read_bytes()
        self.assertEqual(image_data[:8], b"\x89PNG\r\n\x1a\n")
        width, height = struct.unpack(">II", image_data[16:24])
        self.assertEqual((width, height), (1122, 1402))
        self.assertIn("polaroid", self.css.lower())
        self.assertIn("object-fit: contain", self.css)
        self.assertIn("Adalto dos Reis Junior", self.html)

    def test_profile_photo_is_tilted_in_the_hero(self):
        portrait = next(image for image in self.parser.images if image.get("src") == "assets/profile/retrtato-perfil-maior.png")
        self.assertEqual(portrait.get("data-docked-src"), "assets/profile/foto-profile-crop.png")
        self.assertRegex(self.css, r"\.profile-stage\s+\.profile-portrait\s*\{[^}]*transform:\s*rotate\(")
        transition = (SITE_DIR / "js/profile-transition.js").read_text(encoding="utf-8")
        self.assertIn('profile?.querySelector(".profile-portrait > img")', transition)
        self.assertIn("dock ? dockedPortraitSrc : heroPortraitSrc", transition)

    def test_location_is_in_polaroid_and_profile_facts_only_show_when_docked(self):
        profile = self.html.split('id="profile-identity"', 1)[1].split("</article>", 1)[0]
        facts = profile.split('class="profile-facts"', 1)[1].split("</ul>", 1)[0]
        self.assertIn("Linhares / ES, Brazil", profile)
        self.assertIn('data-tooltip="Based in Brazil"', profile)
        self.assertIn("🇧🇷", profile)
        self.assertIn(">Language</span>", facts)
        self.assertIn('data-tooltip="Portuguese (🇧🇷) and English (🇺🇸)"', facts)
        self.assertIn("Portuguese", facts)
        self.assertIn("English", facts)
        self.assertIn('src="assets/icons/remote.svg"', facts)
        self.assertIn('src="assets/icons/language.svg"', facts)
        self.assertIn("Open to remote roles", facts)
        self.assertNotIn("Based in the United States", facts)
        self.assertRegex(self.css, r"\.profile-facts\s*\{[^}]*display:\s*none")
        self.assertRegex(self.css, r"\.portfolio-layout\[data-profile-state=\"docked\"\]\s+\.profile-facts\s*\{[^}]*display:\s*flex")
        self.assertLess(profile.index('class="social-links"'), profile.index('class="profile-facts"'))
        self.assertLess(facts.index(">Resume</span>"), facts.index("Open to remote roles"))
        self.assertLess(facts.index("Open to remote roles"), facts.index(">Language</span>"))
        self.assertRegex(facts, r'<a\b[^>]*>[\s\S]*?src="assets/icons/resume\.svg"')
        self.assertRegex(self.css, r"\.profile-card\s*\{[^}]*gap:\s*8px")
        self.assertRegex(self.css, r"\.profile-stage\s+\.profile-card\s*>\s*\.social-links\s*\{[^}]*flex-direction:\s*row")
        self.assertRegex(self.css, r"\.portfolio-layout\[data-profile-state=\"docked\"\]\s+\.profile-card\s+>\s*\.social-links\s*\{[^}]*flex-direction:\s*column")
        self.assertRegex(
            self.css,
            r"\.portfolio-layout\[data-profile-state=\"docked\"\]\s+\.profile-name\s*\{[^}]*font-size:\s*16px",
        )
        self.assertRegex(
            self.css,
            r"\.portfolio-layout\[data-profile-state=\"docked\"\]\s+\.profile-location\s*\{[^}]*font-size:\s*12px",
        )
        self.assertRegex(
            self.css,
            r"\.portfolio-layout\[data-profile-state=\"docked\"\]\s+\.profile-card\s+>\s*\.social-links\s*\{[^}]*margin:\s*20px\s+0\s+0",
        )
        self.assertRegex(
            profile,
            r'<a\b[^>]*href="https://github\.com/adrj"[^>]*aria-label="GitHub @adrj"><img\b[^>]*src="assets/icons/social-github\.svg"',
        )
        self.assertIn("<title>GitHub</title>", (SITE_DIR / "assets/icons/social-github.svg").read_text(encoding="utf-8"))

    def test_resume_link_uses_concise_label_and_approved_local_pdf(self):
        self.assertRegex(
            self.html,
            r'<a\b[^>]*href="assets/documents/Adalto-dos-Reis-Junior-Java-Backend-Engineer\.pdf"[^>]*download\b[^>]*>[\s\S]*?Resume</span></a>',
        )
        self.assertTrue((SITE_DIR / "assets/documents/Adalto-dos-Reis-Junior-Java-Backend-Engineer.pdf").is_file())

    def test_hero_actions_are_centered_and_use_direct_experience_copy(self):
        self.assertRegex(self.css, r"\.hero-actions\s*\{[^}]*justify-content:\s*center")
        self.assertIn(">View experience <span aria-hidden=\"true\">↓</span>", self.html)
        self.assertIn(">Contact me <span aria-hidden=\"true\">↗</span>", self.html)

    def test_social_contact_icons_include_x_and_have_accessible_names(self):
        profile = self.html.split('id="profile-identity"', 1)[1].split("</article>", 1)[0]
        for href, accessible_name in (
            ("https://www.linkedin.com/in/adrjr/", "LinkedIn @adrjr"),
            ("https://github.com/adrj", "GitHub @adrj"),
            ("mailto:adalto.junior@gmail.com", "Email"),
            ("https://x.com/adalto_jr", "X @adalto_jr"),
        ):
            self.assertIn(f'href="{href}"', profile)
            self.assertRegex(
                profile,
                rf'<a\b[^>]*aria-label="{accessible_name}"[^>]*>[\s\S]*?<img\b[^>]*class="social-icon"',
            )
        social_icons = re.findall(r'<img\b[^>]*class="social-icon"[^>]*>', profile)
        self.assertEqual(len(social_icons), 4)
        for icon_tag in social_icons:
            attributes = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', icon_tag))
            self.assertTrue(attributes.get("src", "").startswith("assets/icons/social-"))
            self.assertEqual(attributes.get("alt"), "")
            self.assertEqual(attributes.get("aria-hidden"), "true")
            self.assertTrue((SITE_DIR / attributes["src"]).is_file())
        self.assertNotIn("instagram.com", profile.lower())

    def test_hero_holds_title_and_profile_before_delivery_section(self):
        hero = self.html.split('class="hero ', 1)[1].split("</section>", 1)[0]
        self.assertIn('id="profile-stage"', hero)
        self.assertNotIn(SITE_TAGLINE, hero)
        self.assertIn('class="hero-highlights"', hero)
        self.assertRegex(hero, rf"<h1\b[^>]*>{re.escape(ROLE_TITLE)}</h1>")
        self.assertIn('class="profile-subtitle">Building software and delivering IT solutions.</p>', hero)
        self.assertNotIn('class="intro-band"', self.html)
        self.assertIn("from requirements through delivery", self.html)
        self.assertIn("more than fivefold", self.html)
        self.assertIn(
            "I’ve contributed to a range of projects, collaborating with and managing local and remote teams.",
            self.html,
        )
        self.assertIn("BRL 150,000 in non-repayable public funding", self.html)
        self.assertNotIn("more than 40 subprojects", hero)
        self.assertLess(self.html.index('class="hero '), self.html.index('id="why-teams-hire-me"'))
        mobile_rules = self.css.split("@media (max-width: 800px)", 1)[1].split("@media", 1)[0]
        self.assertRegex(mobile_rules, r"\.portfolio-content\s+\.hero\s*\{[^}]*min-height:\s*calc\(100svh\s*-\s*70px\)")

    def test_profile_portrait_has_no_internal_sidebar_scroll(self):
        self.assertNotRegex(self.css, r"\.profile-sidebar\s*\{[^}]*position:\s*sticky")
        self.assertRegex(self.css, r"\.profile-card\s+\.profile-portrait\s*\{[^}]*width:\s*min\(100%,\s*246px\)")

    def test_profile_photo_has_no_clipped_offset_decoration(self):
        self.assertRegex(
            self.css,
            r"\.profile-stage\s+\.profile-portrait::before\s*\{[^}]*display:\s*none",
        )

    def test_mobile_profile_photo_is_compact_and_stack_separators_stay_attached(self):
        mobile_rules = self.css.split("@media (max-width: 600px)", 1)[1].split("@media", 1)[0]
        self.assertRegex(self.css, r"\.profile-card\s*\{[^}]*flex-direction:\s*column")
        self.assertRegex(self.css, r"\.profile-facts\s*\{[^}]*flex-direction:\s*column")
        self.assertRegex(self.css, r"\.profile-name\s*\{[^}]*font-size:\s*18px")
        self.assertRegex(mobile_rules, r"\.profile-name\s*\{[^}]*font-size:\s*14px")
        self.assertIn(".profile-stage { max-width: 220px; }", mobile_rules)
        self.assertNotIn("profile-headline", self.html)

    def test_mobile_navigation_uses_accessible_dropdown_menu(self):
        js = (SITE_DIR / "js/profile-transition.js").read_text(encoding="utf-8")
        self.assertIn('id="mobile-menu-toggle"', self.html)
        self.assertIn('aria-controls="primary-navigation"', self.html)
        self.assertIn('id="primary-navigation"', self.html)
        self.assertIn('aria-expanded="false"', self.html)
        self.assertIn("mobile-menu-toggle", js)
        self.assertIn("Escape", js)
        self.assertRegex(
            self.css,
            r"@media\s*\(max-width:\s*800px\)[\s\S]*?\.site-header nav\[data-open=\"true\"\]",
        )
        self.assertIn("--type-nav: 14px", self.css)

    def test_course_gallery_has_six_static_recent_cards_and_complete_metadata(self):
        recent_thumbnails = self.parser.course_thumbnails[:6]
        self.assertEqual(len(recent_thumbnails), 6)
        self.assertEqual(len({image.get("src") for image in recent_thumbnails}), 6)
        expected_assets = {
            "assets/certificates/full/ipv6-implantacao-rede-40h.png",
            "assets/certificates/full/blockchain-hyperledger-fabric-40h.png",
            "assets/certificates/full/e01-graylog-rnp-40h.png",
            "assets/certificates/full/n02-big-data-essentials-20h.png",
            "assets/certificates/full/n01-rancher-kubernetes-40h.png",
            "assets/certificates/full/e02-elastic-stack-4linux-40h.png",
        }
        self.assertEqual({image.get("src") for image in recent_thumbnails}, expected_assets)
        credentials = self.html.split('id="credentials"', 1)[1]
        recent_courses = credentials.split('<details class="older-credentials"', 1)[0]
        cards = recent_courses.split('class="course-card"')[1:]
        self.assertEqual(len(cards), 6)
        for card in cards:
            for field in ("<h3", "course-provider", "<time", "course-workload"):
                self.assertIn(field, card)
            self.assertNotRegex(card.split("</article>", 1)[0], r"<(?:a|button)\b")
        elastic = next(card for card in cards if "Elastic Stack" in card)
        self.assertIn("verification was inconclusive", elastic)
        self.assertIn("IPv6 Network Deployment", cards[0])
        self.assertIn("Corporate Blockchains — Hyperledger Fabric", cards[2])
        self.assertIn("Elastic Stack", cards[5])
        self.assertNotIn("Alura", recent_courses)
        older_courses = self.html.split(
            '<details class="older-credentials"', 1
        )[1].split("</details>", 1)[0]
        self.assertIn("Tailwind CSS: Styling Pages with Utility Classes", older_courses)
        self.assertIn("HTML and CSS: Development Environments, File Structure, and Tags", older_courses)

    def test_course_artwork_preserves_full_certificate_ratio_and_containment(self):
        self.assertRegex(self.css, r"\.course-art[^{}]*\{[^}]*aspect-ratio:\s*1\.42")
        self.assertRegex(self.css, r"\.course-art\s+img[^{}]*\{[^}]*object-fit:\s*contain")

    def test_course_artwork_uses_intentional_soft_backdrop(self):
        art_rule = self.css.split(".course-art {", 1)[1].split("}", 1)[0]
        self.assertIn("background: var(--accent-soft)", art_rule)

    def test_intro_section_uses_approved_title_and_rewritten_copy(self):
        self.assertNotIn('class="intro-band"', self.html)
        self.assertNotIn("How I contribute", self.html)
        self.assertNotIn("I contribute alongside the team", self.html)
        self.assertNotIn("In SIGEPS, applications in the first postgraduate admissions processes", self.html)
        self.assertIn("more than fivefold", self.html)
        self.assertIn('class="profile-subtitle">Building software and delivering IT solutions.</p>', self.html)

    def test_hiring_rationale_follows_intro_without_project_attribution(self):
        hero_position = self.html.index('class="hero ')
        rationale_position = self.html.index('id="why-teams-hire-me"')
        experience_position = self.html.index('id="experience"')
        hero_end = self.html.index("</section>", hero_position)
        rationale = self.html[rationale_position:hero_end]
        self.assertLess(hero_position, rationale_position)
        self.assertLess(rationale_position, hero_end)
        self.assertLess(hero_end, experience_position)
        self.assertIn("Why teams hire me", rationale)
        self.assertIn("How I work", rationale)
        for theme in (
            "remote team collaboration",
            "ownership through delivery",
            "problem-solving",
            "broad experience across disciplines",
            "more than 10 years",
            "shared context",
            "communicating asynchronously across remote teams",
            "requirements through implementation and delivery",
            "fit the problem",
        ):
            self.assertIn(theme, rationale.lower())
        self.assertNotRegex(rationale, r"\b(?:Ifes|SIGEPS|HiveHue|Genesis)\b")
        self.assertNotRegex(rationale.lower(), r"\b(?:senior|leadership)\b")

    def test_projects_use_full_surface_buttons_and_native_dialogs(self):
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        self.assertNotIn("project-timeline", projects)
        self.assertEqual(projects.count('class="project-card reveal-on-scroll"'), 6)
        self.assertEqual(projects.count("<dialog"), 6)
        for project_id in ("hivehue", "genesis", "sigeps", "acau", "genesis-rio-doce", "conecta-linhares"):
            self.assertIn(f'data-project="{project_id}"', projects)
        self.assertNotIn("institutional-systems", projects)
        self.assertIn('aria-labelledby=', projects)
        self.assertIn('aria-label="Close project details"', projects)
        self.assertIn("View details", projects)
        for repository in (
            "https://github.com/Hive-Hue",
            "https://github.com/adrj/genesis",
        ):
            self.assertNotIn(repository, projects)
        self.assertIn("https://linhares.ifes.edu.br/selecao/", projects)
        self.assertIn("https://acau.com.br/rastreabilidade/associados", projects)

    def test_project_cards_use_blur_thumbnails_and_accessible_technology_icons(self):
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        cards = re.findall(
            r'<article class="project-card reveal-on-scroll"[^>]*>([\s\S]*?)</article>',
            projects,
        )
        self.assertEqual(len(cards), 6)
        self.assertRegex(
            self.css,
            r"\.project-thumbnail\s*\{[^}]*float:\s*right[^}]*width:\s*min\(42%,\s*148px\)[^}]*height:\s*84px",
        )
        for card in cards:
            thumbnail = re.search(
                r'<img\b(?=[^>]*class="project-thumbnail")(?=[^>]*src="([^"]+)")(?=[^>]*alt="([^"]+)")[^>]*>',
                card,
            )
            self.assertIsNotNone(thumbnail)
            self.assertTrue(thumbnail.group(2).strip())
            self.assertTrue((SITE_DIR / thumbnail.group(1)).is_file())
        conecta = cards[0]
        self.assertIn('src="assets/icons/technologies/developer-icons/wordpress.svg"', conecta)
        self.assertIn('src="assets/icons/technologies/developer-icons/mariadb.svg"', conecta)
        self.assertRegex(conecta, r'<span>WordPress</span>')
        self.assertRegex(conecta, r'<span>MariaDB</span>')
        self.assertIn("developing features to meet evolving requirements", conecta)
        self.assertIn("Genesis Platform / Project Prototipe 4.0", self.html)
        self.assertIn("<h3>Selection Platform - SIGEPS</h3>", projects)
        dialogs = re.findall(r'<dialog class="project-dialog"[^>]*>([\s\S]*?)</dialog>', projects)
        sigeps_card = next(card for card in cards if "Selection Platform - SIGEPS" in card)
        sigeps_dialog = next(dialog for dialog in dialogs if 'id="dialog-sigeps-title"' in dialog)
        for badge, icon in (
            ("HTML5", "assets/icons/technology/html5.svg"),
            ("CSS3", "assets/icons/technology/css3.svg"),
            ("JavaScript", "assets/icons/technology/javascript.svg"),
        ):
            self.assertIn(f"<span>{badge}</span>", sigeps_card)
            self.assertIn(f"<span>{badge}</span>", sigeps_dialog)
            self.assertIn(f'src="{icon}"', sigeps_card)
            self.assertIn(f'src="{icon}"', sigeps_dialog)
        for badge in ("Thymeleaf", "Web applications", "Process automation"):
            self.assertNotIn(f"<span>{badge}</span>", sigeps_card)
            self.assertNotIn(f"<span>{badge}</span>", sigeps_dialog)
        genesis_card = next(card for card in cards if "Genesis Platform / Project Prototipe 4.0" in card)
        genesis_dialog = next(dialog for dialog in dialogs if 'id="dialog-genesis-title"' in dialog)
        for genesis in (genesis_card, genesis_dialog):
            self.assertIn("<span>Thymeleaf</span>", genesis)
            self.assertIn('src="assets/icons/technology/thymeleaf-icon.svg"', genesis)
        self.assertIn("MVP HiveHue", self.html)
        self.assertIn(
            "to organize and present data on innovation-funding initiatives",
            projects,
        )
        self.assertNotIn("program website", projects)
        self.assertIn("cocoa producers", projects)
        self.assertIn("approved cocoa lots", projects)
        self.assertIn("inspection reports", projects)
        self.assertIn("Selected products and platforms built to solve practical challenges.", projects)
        technology_dialogs = [dialog for dialog in dialogs if "<h3>Technologies</h3>" in dialog]
        self.assertEqual(len(technology_dialogs), 6)
        for dialog in technology_dialogs:
            self.assertIn('class="project-tech-icon"', dialog)

    def test_acau_project_identifies_frontend_stack_in_card_and_details(self):
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        cards = re.findall(
            r'<article class="project-card reveal-on-scroll"[^>]*>([\s\S]*?)</article>',
            projects,
        )
        acau_card = next(card for card in cards if "ACAU Traceability Platform" in card)
        dialogs = re.findall(r'<dialog class="project-dialog"[^>]*>([\s\S]*?)</dialog>', projects)
        acau_dialog = next(dialog for dialog in dialogs if 'id="dialog-acau-title"' in dialog)
        for container in (acau_card, acau_dialog):
            for label, icon in (
                ("HTML5", "assets/icons/technology/html5.svg"),
                ("CSS3", "assets/icons/technology/css3.svg"),
                ("JavaScript", "assets/icons/technology/javascript.svg"),
                ("Leaflet · map", "assets/icons/technology/map-navigation.svg"),
                ("Pannellum · 360° tour", "assets/icons/technology/panorama-viewer.svg"),
            ):
                self.assertIn(f"<span>{label}</span>", container)
                self.assertIn(f'src="{icon}"', container)
                self.assertTrue((SITE_DIR / icon).is_file())

    def test_project_thumbnails_wrap_card_copy_and_expand_on_demand_in_dialogs(self):
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        cards = re.findall(
            r'<article class="project-card reveal-on-scroll"[^>]*>([\s\S]*?)</article>',
            projects,
        )
        self.assertEqual(len(cards), 6)
        for card in cards:
            summary = re.search(
                r'<div class="project-summary">([\s\S]*?)</div>',
                card,
            )
            self.assertIsNotNone(summary)
            self.assertRegex(summary.group(1), r'<p>[\s\S]*?class="project-thumbnail"[\s\S]*?</p>')
            self.assertLess(
                card.index('class="project-summary"'),
                card.index('class="inline-tags"'),
            )

        dialogs = re.findall(
            r'<dialog class="project-dialog"[^>]*>([\s\S]*?)</dialog>',
            projects,
        )
        self.assertEqual(len(dialogs), 6)
        for dialog in dialogs:
            self.assertRegex(
                dialog,
                r'<p>[^<]+</p>\s*<figure class="project-dialog-figure"><button[^>]*class="project-image-toggle"[^>]*aria-pressed="false"><img[^>]*class="project-dialog-thumbnail"[^>]*></button><figcaption>[^<]+</figcaption></figure>\s*<h3>',
            )
        self.assertRegex(
            self.css,
            r"\.project-thumbnail\s*\{[^}]*float:\s*right",
        )
        self.assertRegex(
            self.css,
            r"\.project-image-toggle\[aria-pressed=\"true\"\]\s+\.project-dialog-thumbnail\s*\{[^}]*width:\s*min\(100%,\s*560px\)",
        )

    def test_hero_is_concise_and_keeps_working_principles_once(self):
        profile = self.html.split('class="hero-copy"', 1)[1].split("</div>", 1)[0]
        self.assertIn("10+ years in software and IT", self.html)
        for highlight in (
            "nationwide innovation challenges",
            "from requirements through delivery",
            "BRL 150,000",
        ):
            self.assertIn(highlight, self.html)
        self.assertEqual(self.html.count(">Why teams hire me</h2>"), 1)
        self.assertIn('class="hiring-subtitle">How I work</p>', self.html)
        self.assertIn("Broad experience across disciplines", self.html)
        self.assertNotIn("more than 40 subprojects", profile)

    def test_profile_enters_sidebar_only_on_desktop(self):
        script = (SITE_DIR / "js/profile-transition.js").read_text(encoding="utf-8")
        self.assertIn("width: min(1440px, calc(100% - 48px))", self.css)
        self.assertRegex(
            self.css,
            r"@media\s*\(min-width:\s*801px\)[\s\S]*?\.portfolio-layout\[data-profile-state=\"docked\"\]",
        )
        self.assertRegex(
            self.css,
            r"@media\s*\(min-width:\s*801px\)[\s\S]*?\.profile-dock\s*\{[^}]*position:\s*sticky",
        )

    def test_social_links_show_handles_and_projects_are_chronological(self):
        profile = self.html.split('id="profile-identity"', 1)[1].split("</article>", 1)[0]
        for handle in ("@adrjr", "@adrj", "@adalto_jr"):
            self.assertIn(handle, profile)
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        project_ids = re.findall(r'data-project="([^"]+)"', projects)
        self.assertEqual(
            project_ids,
            ["conecta-linhares", "genesis-rio-doce", "hivehue", "genesis", "acau", "sigeps"],
        )
        self.assertNotIn("institutional-systems", project_ids)
        self.assertEqual(projects.count('class="project-card reveal-on-scroll"'), 6)
        for period in (
            "2026 — Present",
            "2025 — 2026",
            "May 2024 — Present",
            "Dec 2021 — Oct 2023",
            "2019 — 2021",
            "2017 — 2024",
        ):
            self.assertIn(period, projects)
        self.assertIn("https://www.genesisriodoce.com.br/", projects)
        self.assertIn("https://dashboard.genesisriodoce.com.br/", projects)
        self.assertIn("https://conectalinhares.ibrachics.org.br/", projects)
        self.assertIn("https://linhares.ifes.edu.br/selecao/", projects)

    def test_project_dialog_script_uses_native_modal_and_keyboard_activation(self):
        script = (SITE_DIR / "js/profile-transition.js").read_text(encoding="utf-8")
        self.assertIn("showModal()", script)
        self.assertIn("keydown", script)
        self.assertIn('event.key !== "Enter" && event.key !== " "', script)
        self.assertIn("dialog.close()", script)
        self.assertIn("prefers-reduced-motion", self.css)

    def test_typography_has_compact_readable_tokens(self):
        for token in ("--type-body:", "--type-supporting:", "--type-label:", "--type-section:", "--type-display:"):
            self.assertIn(token, self.css)
        self.assertIn("font-size: var(--type-body)", self.css)
        self.assertIn("font-size: var(--type-supporting)", self.css)
        self.assertNotRegex(self.css, r"font-size:\s*(?:10|11)px")
        self.assertRegex(self.css, r"body\s*\{[^}]*line-height:\s*1\.55")

    def test_typography_matches_aditya_font_families_and_responsive_scale(self):
        self.assertIn("family=Plus+Jakarta+Sans", self.html)
        self.assertIn("family=Space+Grotesk", self.html)
        self.assertIn('font-family: "Plus Jakarta Sans"', self.css)
        self.assertRegex(self.css, r"h1,\s*h2,\s*h3\s*\{[^}]*font-family:\s*\"Space Grotesk\"")
        for token in (
            "--type-body: 18px",
            "--type-supporting: 18px",
            "--type-meta: 14px",
            "--type-label: 13px",
            "--type-button: 12px",
            "--type-nav: 14px",
            "--type-section: 36px",
            "--type-display: 36px",
            "--type-card-title: 24px",
        ):
            self.assertIn(token, self.css)
        self.assertRegex(
            self.css,
            r"\.site-header nav a\s*\{[^}]*font-size:\s*var\(--type-nav\)",
        )
        self.assertRegex(self.css, r"\.header-contact\s*\{[^}]*font-size:\s*var\(--type-button\)")
        tablet_rules = self.css.split("@media (max-width: 1100px)", 1)[1].split("@media", 1)[0]
        profile_responsive_rules = self.css.split("@media (max-width: 800px)", 1)[1].split("@media", 1)[0]
        mobile_rules = self.css.split("@media (max-width: 600px)", 1)[1].split("@media", 1)[0]
        self.assertIn("--type-section: 30px", tablet_rules)
        for token in ("--type-body: 16px", "--type-meta: 12px", "--type-section: 24px", "--type-display: 24px"):
            self.assertIn(token, mobile_rules)
        self.assertRegex(
            profile_responsive_rules,
            r"\.hero-copy\s+\.profile-title\s*\{[^}]*font-size:\s*var\(--type-display\)",
        )

    def test_hero_portrait_uses_approved_desktop_and_responsive_sizes(self):
        self.assertRegex(
            self.css,
            r"\.profile-card\s+\.profile-portrait\s*\{[^}]*width:\s*min\(100%,\s*246px\)",
        )
        tablet_rules = self.css.split("@media (max-width: 800px)", 1)[1].split("@media", 1)[0]
        self.assertRegex(
            self.css,
            r"@media \(min-width:\s*601px\) and \(max-width:\s*800px\)[\s\S]*?\.profile-portrait\s*\{[^}]*width:\s*min\(100%,\s*252px\)",
        )

    def test_education_is_presented_as_a_responsive_timeline(self):
        education = self.html.split('id="education"', 1)[1].split("</section>", 1)[0]
        self.assertIn('class="education-list"', education)
        self.assertEqual(len(re.findall(r"<li[^>]*>", education)), 4)
        self.assertIn(".education-list::before", self.css)
        self.assertIn(".education-list li::before", self.css)
        mobile_rules = self.css.split("@media (max-width: 600px)", 1)[1].split("@media", 1)[0]
        self.assertIn(".education-list::before", mobile_rules)

    def test_communication_languages_section_is_removed(self):
        self.assertNotIn('id="languages"', self.html)
        self.assertNotRegex(self.html, r">Communication</p>\s*<h2[^>]*>Languages</h2>")

    def test_experience_timeline_contains_roles_and_selected_outcomes(self):
        experience = self.html.split('id="experience"', 1)[1].split('id="projects"', 1)[0]
        self.assertNotIn("SIGEPS", experience)
        self.assertNotIn("Genesis / Prototipe", experience)
        self.assertIn("coordinated the IT department", experience)
        self.assertIn("nationwide innovation challenges", experience)
        self.assertNotIn('class="inline-tags"', experience)
        self.assertEqual(experience.count('class="timeline-item'), 3)
        projects = self.html.split('id="projects"', 1)[1].split('id="technologies"', 1)[0]
        self.assertIn('class="inline-tags"', projects)
        self.assertIn('data-project="genesis"', projects)
        self.assertIn('data-project="sigeps"', projects)
        self.assertNotIn("10+ years", experience)

    def test_page_backgrounds_are_more_uniform_and_keep_current_palette(self):
        self.assertIn("--navy: #142b4b", self.css)
        self.assertIn("--paper: #ffffff", self.css)
        tinted_rules = self.css.split(".section-tinted {", 1)[1].split("}", 1)[0]
        self.assertNotIn("background: var(--surface)", tinted_rules)

    def test_older_courses_use_course_cards_inside_native_disclosure(self):
        self.assertRegex(self.html, r"<details\b[^>]*>[\s\S]*?<summary\b")
        older = self.html.split("<details", 1)[-1]
        self.assertRegex(older, r'class="course-card"')
        self.assertNotIn("credential-item", older)

    def test_course_grid_breakpoints_and_mobile_prevent_horizontal_overflow(self):
        self.assertRegex(self.css, r"\.course-grid[^{}]*\{[^}]*grid-template-columns:\s*repeat\(3")
        self.assertIn("@media (max-width: 1100px)", self.css)
        medium_rules = self.css.split("@media (max-width: 1100px)", 1)[1].split("@media", 1)[0]
        narrow_rules = self.css.split("@media (max-width: 400px)", 1)[1].split("@media", 1)[0]
        self.assertRegex(medium_rules, r"\.course-grid[^{}]*\{[^}]*grid-template-columns:\s*repeat\(2")
        self.assertRegex(narrow_rules, r"\.course-grid[^{}]*\{[^}]*grid-template-columns:\s*1fr")
        self.assertRegex(narrow_rules, r"(?:overflow-wrap|overflow-x|word-break)")
        self.assertIn("overflow-x: clip", narrow_rules)
        self.assertRegex(narrow_rules, r"html\s*\{[^}]*overflow-x:\s*clip")

    def test_approved_headline_occurs_once_and_source_paths_are_not_referenced(self):
        self.assertEqual(self.html.count("<h1 "), 1)
        for technology in HEADLINE.split(" | "):
            self.assertIn(technology, self.html)
        self.assertEqual("".join(self.parser.h1_text).strip(), ROLE_TITLE)
        self.assertEqual(self.html.count(SITE_TAGLINE), 0)
        self.assertNotRegex(self.html + self.css, r"(?:original|source)[-_ ](?:certificates|images)")

    def test_technology_carousel_preserves_names_and_has_accessible_controls(self):
        technology_section = self.html.split('id="technologies"', 1)[1].split("</section>", 1)[0]
        technology_names = re.findall(
            r'<li class="technology-item"[^>]*>[\s\S]*?<span class="technology-name">([^<]+)</span>',
            technology_section,
        )
        self.assertEqual(len(technology_names), 42)
        self.assertEqual(technology_names, [
            "OpenCode", "ChatGPT", "Claude", "GitHub Copilot",
            "AI Agents", "Agent Skills", "MCPs",
            "Java", "PHP", "Python", "JavaScript",
            "Spring Boot", "Hibernate / JPA", "Swagger", "Flyway",
            "PostgreSQL", "MariaDB", "MySQL", "MongoDB", "Typesense", "Redis",
            "React", "Tailwind CSS", "Bootstrap", "WordPress", "HTML", "CSS",
            "AWS S3 / SQS", "MinIO", "Linux", "Docker", "pfSense", "Proxmox",
            "Kubernetes / Rancher",
            "JUnit", "Mockito", "Elastic Stack", "Postman", "Playwright", "Git", "Maven", "Graylog",
        ])
        self.assertTrue(
            {
                "H2", "HTTP", "Google Chart Tools", "TOTVS Logix",
                "AI Engineering", "Informix", "Vue.js", "Spring Security",
                "SQL", "Jasmine", "JDBC", "REST APIs",
            }.isdisjoint(technology_names),
        )
        for technology, icon in (
            ("AI Agents", "assets/icons/technology/ai-agents.svg"),
            ("Agent Skills", "assets/icons/technology/agent-skills.svg"),
            ("MCPs", "assets/icons/technology/mcps.svg"),
            ("ChatGPT", "assets/icons/technology/chatgpt.svg"),
            ("Claude", "assets/icons/technology/claude-ai.svg"),
            ("GitHub Copilot", "assets/icons/technology/copilotgithub-light.svg"),
            ("Swagger", "assets/icons/technology/swagger.svg"),
            ("Typesense", "assets/icons/technology/typesense.svg"),
            ("MySQL", "assets/icons/technologies/developer-icons/mysql.svg"),
            ("MongoDB", "assets/icons/technologies/developer-icons/mongodb.svg"),
            ("Elastic Stack", "assets/icons/technology/elastic.svg"),
            ("Postman", "assets/icons/technologies/developer-icons/postman.svg"),
            ("Playwright", "assets/icons/technology/playwright.svg"),
            ("Proxmox", "assets/icons/technology/proxmox.svg"),
            ("Graylog", "assets/icons/technologies/graylog.svg"),
            ("Redis", "assets/icons/technologies/developer-icons/redis.svg"),
        ):
            item = next(
                li for li in re.findall(r'<li class="technology-item"[^>]*>[\s\S]*?</li>', technology_section)
                if f'<span class="technology-name">{technology}</span>' in li
            )
            self.assertIn(f'src="{icon}"', item)
        for technology in ("JUnit", "Mockito"):
            item = next(
                li for li in re.findall(r'<li class="technology-item"[^>]*>[\s\S]*?</li>', technology_section)
                if f'<span class="technology-name">{technology}</span>' in li
            )
            self.assertIn('src="assets/icons/technologies/developer-icons/java.svg"', item)
        group_cards = re.findall(
            r'<article class="technology-group"[^>]*>([\s\S]*?)</article>',
            technology_section,
        )
        self.assertEqual(len(group_cards), 6)
        self.assertEqual(
            [re.search(r"<h3[^>]*>([^<]+)</h3>", card).group(1) for card in group_cards],
            [
                "AI Craft &amp; Coding Tools",
                "Programming Languages &amp; Backend Technologies",
                "Databases &amp; Caching",
                "Frontend Technologies",
                "DevOps &amp; Cloud",
                "Testing &amp; Tools",
            ],
        )
        self.assertTrue(all("technology-item" in card for card in group_cards))
        self.assertTrue(all(len(re.findall(r'<li class="technology-item"', card)) >= 2 for card in group_cards))
        self.assertIn("data-technology-carousel", technology_section)
        self.assertIn("data-carousel-sequence", technology_section)
        for control in ("previous", "next", "toggle"):
            self.assertRegex(
                technology_section,
                rf'<button\b[^>]*data-carousel-control="{control}"[^>]*aria-label=',
            )
        self.assertIn('class="technology-track"', technology_section)
        self.assertIn("Requirements discovery", technology_section)
        self.assertIn("Technical coordination", technology_section)
        self.assertIn('src="assets/icons/technology/linux.svg"', technology_section)
        self.assertEqual(technology_section.count('src="assets/icons/technology/linux.svg"'), 1)
        self.assertIn('src="js/technology-carousel.js"', self.html)
        carousel_script = (SITE_DIR / "js/technology-carousel.js").read_text(encoding="utf-8")
        self.assertIn("cloneNode(true)", carousel_script)
        self.assertIn("aria-hidden", carousel_script)
        self.assertIn("requestAnimationFrame(animate)", carousel_script)
        self.assertIn("start();", carousel_script)
        self.assertIn("const pixelsPerMillisecond = 0.08;", carousel_script)
        self.assertTrue(carousel_script.rstrip().endswith("refresh();\n})();"))
        self.assertLess(
            carousel_script.index('carousel.classList.add("is-enhanced")'),
            carousel_script.index("loopWidth = list.getBoundingClientRect().width"),
        )
        self.assertIn("height: 350px", self.css)
        self.assertRegex(self.css, r"\.technology-icon\s*\{[^}]*width:\s*24px[^}]*height:\s*24px")
        self.assertNotIn('"pointerenter"', carousel_script)
        self.assertIn('"focusin"', carousel_script)

    def test_developer_icons_are_local_categorized_and_attributed(self):
        catalog_dir = SITE_DIR / "assets/icons/technologies/developer-icons"
        icon_files = list(catalog_dir.glob("*.svg"))
        self.assertGreaterEqual(len(icon_files), 18)
        self.assertTrue((catalog_dir / "README.md").is_file())
        license_text = (catalog_dir / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn("xandemon", license_text.lower())
        for icon_name in ("java.svg", "php.svg", "python.svg", "spring.svg", "mariadb.svg"):
            self.assertTrue((catalog_dir / icon_name).is_file(), icon_name)
        for icon in self.parser.technology_icon_attrs:
            self.assertEqual(icon.get("alt"), "")
            self.assertEqual(icon.get("aria-hidden"), "true")
            icon_path = SITE_DIR / icon["src"]
            self.assertTrue(
                icon["src"].startswith("assets/icons/technologies/")
                or icon["src"].startswith("assets/icons/technology/"),
            )
            self.assertTrue(icon_path.is_file(), f"Missing technology icon: {icon_path}")

    def test_all_course_cards_use_complete_local_certificate_images(self):
        self.assertEqual(len(self.parser.course_thumbnails), 40)
        self.assertEqual(
            self.parser.credential_thumbnail_counts,
            [1] * len(self.parser.credential_thumbnail_counts),
        )
        for thumbnail in self.parser.course_thumbnails:
            self.assertEqual(thumbnail.get("alt"), "")
            self.assertEqual(thumbnail.get("aria-hidden"), "true")
            self.assertTrue(thumbnail["src"].startswith("assets/certificates/full/"))
            thumbnail_path = SITE_DIR / thumbnail["src"]
            self.assertTrue(thumbnail_path.is_file(), f"Missing full course certificate image: {thumbnail_path}")
            contents = thumbnail_path.read_bytes()
            self.assertEqual(contents[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", contents[16:24])
            self.assertGreaterEqual(width / height, 1.40)
            self.assertLessEqual(width / height, 1.43)

    def test_experience_details_are_visible_as_bullets_and_reveal_with_blur(self):
        career = self.html.split('id="experience"', 1)[1].split('id="projects"', 1)[0]
        bullet_lists = re.findall(
            r'<ul class="experience-bullets"[^>]*>([\s\S]*?)</ul>',
            career,
        )
        self.assertEqual(len(bullet_lists), 3)
        self.assertTrue(all(len(re.findall(r"<li>", bullets)) >= 3 for bullets in bullet_lists))
        self.assertIn("For several years, I coordinated the IT department", career)
        self.assertIn("investments exceeding BRL 500,000", career)
        self.assertIn("pfSense", career)
        self.assertIn("Proxmox", career)
        self.assertIn("Windows Server", career)
        self.assertIn("Active Directory", career)
        self.assertIn("WSUS", career)
        self.assertIn("Nginx", career)
        self.assertIn("ISPConfig", career)
        self.assertIn("Fail2ban", career)
        self.assertIn("database services", career)
        self.assertIn("VPN", career)
        self.assertIn("Graylog", career)
        ifes = career.split("IT Analyst · Instituto Federal do Espírito Santo (Ifes)", 1)[1]
        ifes_bullets = re.findall(r"<li>([\s\S]*?)</li>", ifes.split("</ul>", 1)[0])
        self.assertIn("database services", ifes_bullets[-1])
        self.assertIn("Graylog", ifes_bullets[-1])
        self.assertNotIn('class="experience-details"', career)
        self.assertNotIn(".experience-card:hover .experience-details", self.css)
        self.assertRegex(self.css, r"\.experience-bullets\s*\{[^}]*display:\s*grid;[^}]*gap:")
        self.assertRegex(
            self.css,
            r"\.reveal-motion-ready\s+\.reveal-on-scroll:not\(\.is-visible\)\s*\{[^}]*filter:\s*blur\(",
        )
        reveal_script = (SITE_DIR / "js/profile-transition.js").read_text(encoding="utf-8")
        self.assertIn('--reveal-delay', reveal_script)
        self.assertIn("activeObserver.unobserve(entry.target)", reveal_script)
        self.assertIn("prefers-reduced-motion", self.css)
        self.assertTrue(self.parser.experience_cards)
        self.assertTrue(all(card.get("tabindex") == "0" for card in self.parser.experience_cards))
        self.assertRegex(self.css, r"\.experience-card:focus-visible\s*\{[^}]*outline:")

    def test_credentials_show_six_then_expand_accessibly(self):
        self.assertEqual(self.parser.visible_credentials, 6)
        self.assertGreater(self.parser.expanded_credentials, 0)
        credentials = self.html.split('id="credentials"', 1)[1]
        for credential_group in (
            credentials.split("<details", 1)[0],
            credentials.split("<details", 1)[1].split("</details>", 1)[0],
        ):
            dates = re.findall(r'<time datetime="([^"]+)"', credential_group)
            self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertIn("<details", self.html)
        self.assertIn("<summary", self.html)

    def test_contact_accessibility_and_no_pdf_placeholder(self):
        self.assertIn("mailto:adalto.junior@gmail.com", self.parser.links)
        self.assertIn("<h2 id=\"contact-title\">Let’s build software that solves real problems.</h2>", self.html)
        self.assertIn('href="#main"', self.html)
        self.assertFalse(self.parser.pdf_placeholder)
        self.assertIn("assets/documents/Adalto-dos-Reis-Junior-Java-Backend-Engineer.pdf", self.html)
        self.assertIn("@media", self.css)
        self.assertIn("prefers-reduced-motion", self.css)


if __name__ == "__main__":
    unittest.main()
