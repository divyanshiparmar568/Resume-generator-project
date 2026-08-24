/**
 * AI Resume Portfolio Generator - Frontend Logic
 *
 * Handles:
 *   - Intro landing screen smooth transition
 *   - Mode switching (file upload <-> text editor)
 *   - File reading via FileReader API
 *   - Text validation
 *   - POST to /generate with resume text
 *   - Loading state with progressive messages & Google-colored dots
 *   - Portfolio rendering in iframe
 *   - Download HTML
 *   - Error display
 *   - Keyboard shortcuts (Ctrl+Enter)
 *   - Navbar scroll effects
 *   - Mobile menu toggle
 *   - Section reveal animations
 */

(function () {
    "use strict";

    // ── DOM References ─────────────────────────────────────────────
    const cineIntro          = document.getElementById("cine-intro");
    const tabUpload          = document.getElementById("tab-upload");
    const tabWrite           = document.getElementById("tab-write");
    const panelUpload        = document.getElementById("panel-upload");
    const panelWrite         = document.getElementById("panel-write");
    const uploadZone         = document.getElementById("upload-zone");
    const fileInput          = document.getElementById("file-input");
    const fileSelected       = document.getElementById("file-selected");
    const fileName           = document.getElementById("file-name");
    const filePreview        = document.getElementById("file-preview");
    const fileRemove         = document.getElementById("file-remove");
    const resumeEditor       = document.getElementById("resume-editor");
    const wordCount          = document.getElementById("word-count");
    const generateBtn        = document.getElementById("generate-btn");
    const errorMessage       = document.getElementById("error-message");
    const errorText          = document.getElementById("error-text");
    const loadingOverlay     = document.getElementById("loading-overlay");
    const loadingStatus      = document.getElementById("loading-status");
    const loadingBarFill     = document.getElementById("loading-bar-fill");
    const resultSection      = document.getElementById("result-section");
    const portfolioFrame     = document.getElementById("portfolio-frame");
    const btnViewPortfolio   = document.getElementById("btn-view-portfolio");
    const btnDownload        = document.getElementById("btn-download");
    const btnStartOver       = document.getElementById("btn-start-over");

    // Navbar elements
    const navbar             = document.getElementById("navbar");
    const navbarBrand        = document.getElementById("navbar-brand");
    const navbarToggle       = document.getElementById("navbar-toggle");
    const navbarLinks        = document.getElementById("navbar-links");
    const themeToggle        = document.getElementById("theme-toggle");

    // ── State ──────────────────────────────────────────────────────
    let currentMode = "upload";   // "upload" | "write"
    let uploadedText = "";        // Text from uploaded file
    let portfolioHTML = "";       // Generated portfolio HTML
    let introDismissed = false;

    // ── Typewriter Keyframe Builder for Hero Section ───────────────
    // Helper that turns a word list into dynamic CSS typing keyframes for Hero
    function buildTypewriterKeyframes(words) {
        const slot = 100 / words.length; // % of the timeline each word gets
        const stops = [];

        words.forEach((word, i) => {
            const start = i * slot;

            // Type the word in, one character per stop
            for (let c = 0; c <= word.length; c++) {
                const percent = start + (c / word.length) * (slot * 0.42);
                stops.push(`${percent.toFixed(2)}% { content: "${word.slice(0, c)}"; }`);
            }

            // Hold full word visible
            const holdPercent = start + (slot * 0.85);
            stops.push(`${holdPercent.toFixed(2)}% { content: "${word}"; }`);

            // Jump straight to blank before next word's slot begins
            stops.push(`${(start + slot - 0.01).toFixed(2)}% { content: ""; }`);
        });

        return `@keyframes typingHero {\n  ${stops.join("\n  ")}\n}`;
    }

    function initTypewriter() {
        const words = [
            "developer",
            "software engineer",
            "AI specialist",
            "full-stack creator",
            "data scientist",
            "cloud architect"
        ];
        const keyframeCSS = buildTypewriterKeyframes(words);
        const styleEl = document.createElement("style");
        styleEl.id = "typewriter-hero-keyframes";
        styleEl.textContent = keyframeCSS;
        document.head.appendChild(styleEl);
    }

    // ── Theme Switcher ─────────────────────────────────────────────
    function initTheme() {
        const currentTheme = document.documentElement.getAttribute("data-theme") || "light";
        updateThemeAria(currentTheme);

        if (themeToggle) {
            themeToggle.addEventListener("click", () => {
                const activeTheme = document.documentElement.getAttribute("data-theme") || "light";
                const newTheme = activeTheme === "dark" ? "light" : "dark";
                
                document.documentElement.setAttribute("data-theme", newTheme);
                try {
                    localStorage.setItem("theme", newTheme);
                } catch(e) {}

                updateThemeAria(newTheme);
            });
        }
    }

    function updateThemeAria(theme) {
        if (!themeToggle) return;
        const isDark = theme === "dark";
        themeToggle.setAttribute("aria-label", isDark ? "Switch to light theme" : "Switch to dark theme");
        themeToggle.setAttribute("title", isDark ? "Switch to light theme" : "Switch to dark theme");
    }

    // Initialize Theme and Typewriter
    initTheme();
    initTypewriter();

    // ── Cinematic Intro Sequence ──────────────────────────────────
    function exitCinematicIntro() {
        if (introDismissed || !cineIntro) return;
        introDismissed = true;

        cineIntro.classList.add("cine-exit");

        // Trigger staggered app-reveal animations
        document.body.classList.add("app-revealed");

        setTimeout(() => {
            cineIntro.hidden = true;
            cineIntro.setAttribute("aria-hidden", "true");
        }, 850);
    }

    // Auto-transition: finishes typing (~2.6s) + 1.0s pause -> immediately opens website
    if (cineIntro) {
        setTimeout(() => {
            exitCinematicIntro();
        }, 3600);
    }

    // ── Navbar Scroll Effect ───────────────────────────────────────
    if (navbar) {
        window.addEventListener("scroll", () => {
            const scrollY = window.scrollY;
            if (scrollY > 15) {
                navbar.classList.add("scrolled");
            } else {
                navbar.classList.remove("scrolled");
            }
        }, { passive: true });
    }

    // ── Mobile Menu Toggle ─────────────────────────────────────────
    if (navbarToggle && navbarLinks) {
        navbarToggle.addEventListener("click", () => {
            const isOpen = navbarLinks.classList.toggle("open");
            navbarToggle.setAttribute("aria-expanded", String(isOpen));
        });

        // Close menu when clicking a link
        navbarLinks.addEventListener("click", (e) => {
            if (e.target.tagName === "A") {
                navbarLinks.classList.remove("open");
                navbarToggle.setAttribute("aria-expanded", "false");
            }
        });

        // Close menu when clicking outside
        document.addEventListener("click", (e) => {
            if (!navbarToggle.contains(e.target) && !navbarLinks.contains(e.target)) {
                navbarLinks.classList.remove("open");
                navbarToggle.setAttribute("aria-expanded", "false");
            }
        });
    }

    // ── Section Reveal on Scroll ───────────────────────────────────
    const revealElements = document.querySelectorAll(".reveal");
    if (revealElements.length > 0 && "IntersectionObserver" in window) {
        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("revealed");
                    revealObserver.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.12,
            rootMargin: "0px 0px -40px 0px"
        });

        revealElements.forEach((el) => revealObserver.observe(el));
    }

    // ── Mode Switching ─────────────────────────────────────────────
    function setMode(mode) {
        currentMode = mode;
        hideError();

        tabUpload.classList.toggle("active", mode === "upload");
        tabWrite.classList.toggle("active", mode === "write");
        tabUpload.setAttribute("aria-selected", String(mode === "upload"));
        tabWrite.setAttribute("aria-selected", String(mode === "write"));

        panelUpload.classList.toggle("active", mode === "upload");
        panelWrite.classList.toggle("active", mode === "write");
        panelUpload.hidden = mode !== "upload";
        panelWrite.hidden  = mode !== "write";
    }

    tabUpload.addEventListener("click", () => setMode("upload"));
    tabWrite.addEventListener("click", () => setMode("write"));

    // ── File Upload ────────────────────────────────────────────────
    uploadZone.addEventListener("click", () => fileInput.click());

    // Drag and drop
    uploadZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadZone.classList.add("drag-over");
    });

    uploadZone.addEventListener("dragleave", () => {
        uploadZone.classList.remove("drag-over");
    });

    uploadZone.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadZone.classList.remove("drag-over");
        const file = e.dataTransfer.files[0];
        if (file) handleFile(file);
    });

    fileInput.addEventListener("change", () => {
        const file = fileInput.files[0];
        if (file) handleFile(file);
    });

    function handleFile(file) {
        hideError();

        if (!file) return;

        // Validate file type
        if (!file.name.toLowerCase().endsWith(".txt")) {
            showError("Please select a .txt file. PDF or DOCX can be exported as plain text.");
            return;
        }

        // Validate file size (max 2 MB)
        if (file.size > 2 * 1024 * 1024) {
            showError("File is too large. Please keep your resume under 2 MB.");
            return;
        }

        const reader = new FileReader();

        reader.onload = function (e) {
            uploadedText = e.target.result || "";

            if (!uploadedText.trim()) {
                showError("The selected file is empty. Please choose a file containing your resume details.");
                return;
            }

            // Sync to editor as well so user can switch tabs seamlessly
            if (!resumeEditor.value.trim()) {
                resumeEditor.value = uploadedText;
                updateWordCount();
            }

            // Show the file-selected state
            uploadZone.hidden = true;
            fileSelected.hidden = false;
            const words = uploadedText.trim().split(/\s+/).length;
            fileName.textContent = `✓ ${file.name} selected (${words} words)`;
            filePreview.textContent = truncatePreview(uploadedText, 3000);
            hideError();
        };

        reader.onerror = function () {
            showError("Failed to read the file. Please try again or paste your resume in the editor.");
        };

        reader.readAsText(file, "UTF-8");
    }

    // Remove file
    fileRemove.addEventListener("click", (e) => {
        e.stopPropagation();
        uploadedText = "";
        fileInput.value = "";
        uploadZone.hidden = false;
        fileSelected.hidden = true;
        hideError();
    });

    function truncatePreview(text, maxLen) {
        if (text.length <= maxLen) return text;
        return text.substring(0, maxLen) + "\n\n... (preview truncated for display)";
    }

    // ── Word Count ─────────────────────────────────────────────────
    resumeEditor.addEventListener("input", updateWordCount);

    function updateWordCount() {
        const text = resumeEditor.value.trim();
        const count = text ? text.split(/\s+/).length : 0;
        wordCount.textContent = count === 1 ? "1 word" : `${count} words`;
    }

    // ── Keyboard Shortcut ──────────────────────────────────────────
    resumeEditor.addEventListener("keydown", (e) => {
        if (e.ctrlKey && e.key === "Enter") {
            e.preventDefault();
            generatePortfolio();
        }
    });

    // ── Error Handling ─────────────────────────────────────────────
    function showError(message) {
        errorText.textContent = message;
        errorMessage.hidden = false;
        errorMessage.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    function hideError() {
        errorMessage.hidden = true;
        errorText.textContent = "";
    }

    // ── Generate Portfolio ─────────────────────────────────────────
    generateBtn.addEventListener("click", generatePortfolio);

    async function generatePortfolio() {
        hideError();

        // Get resume text based on current mode with smart fallback
        let resumeText = currentMode === "upload" ? uploadedText : resumeEditor.value;

        // Fallback: If in upload mode but uploadedText is empty, check editor or file input
        if ((!resumeText || !resumeText.trim()) && currentMode === "upload") {
            if (resumeEditor.value && resumeEditor.value.trim()) {
                resumeText = resumeEditor.value;
            }
        } else if ((!resumeText || !resumeText.trim()) && currentMode === "write") {
            if (uploadedText && uploadedText.trim()) {
                resumeText = uploadedText;
            }
        }

        // Validate
        if (!resumeText || !resumeText.trim()) {
            showError(
                currentMode === "upload"
                    ? "Please select a .txt resume file or switch to 'Write New TXT File'."
                    : "Please type or paste your resume before generating."
            );
            return;
        }

        if (resumeText.trim().length < 80) {
            showError("Your resume text is too short. Please provide details regarding your experience, skills, or projects.");
            return;
        }

        // Show loading
        showLoading();

        try {
            const response = await fetch("/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ resume_text: resumeText })
            });

            const result = await response.json();

            hideLoading();

            if (!result.success) {
                showError(result.error || "Something went wrong during portfolio generation. Please try again.");
                return;
            }

            // Success: show portfolio
            portfolioHTML = result.portfolio_html;
            showResult();

        } catch (err) {
            hideLoading();
            showError("Failed to connect to the server. Please verify the application is running.");
        }
    }

    // ── Loading States ─────────────────────────────────────────────
    const LOADING_STEPS = [
        { message: "Analyzing your resume",              progress: 15, delay: 0 },
        { message: "Structuring your information",       progress: 38, delay: 1800 },
        { message: "Creating your portfolio",            progress: 68, delay: 4500 },
        { message: "Adding the finishing touches",       progress: 88, delay: 7500 },
        { message: "Almost there",                       progress: 96, delay: 11000 },
    ];

    let loadingTimers = [];

    function showLoading() {
        generateBtn.disabled = true;
        loadingOverlay.hidden = false;
        loadingBarFill.style.width = "0%";
        loadingStatus.textContent = LOADING_STEPS[0].message;

        // Progressive loading messages with smooth fade transitions
        LOADING_STEPS.forEach((step) => {
            const timer = setTimeout(() => {
                loadingStatus.classList.add("fade-out");
                setTimeout(() => {
                    loadingStatus.textContent = step.message;
                    loadingStatus.classList.remove("fade-out");
                }, 200);
                loadingBarFill.style.width = step.progress + "%";
            }, step.delay);
            loadingTimers.push(timer);
        });
    }

    function hideLoading() {
        loadingBarFill.style.width = "100%";

        setTimeout(() => {
            loadingOverlay.hidden = true;
            generateBtn.disabled = false;
            loadingTimers.forEach(clearTimeout);
            loadingTimers = [];
        }, 350);
    }

    // ── Show Result ────────────────────────────────────────────────
    function showResult() {
        // Hide the generator card
        document.getElementById("generator-card").style.display = "none";

        // Hide informational sections
        const howItWorks = document.getElementById("how-it-works");
        const features = document.getElementById("features");
        const preview = document.getElementById("preview");
        if (howItWorks) howItWorks.style.display = "none";
        if (features) features.style.display = "none";
        if (preview) preview.style.display = "none";

        // Show result section
        resultSection.hidden = false;

        // Render portfolio in iframe
        renderPortfolioInFrame(portfolioHTML);

        // Scroll to result
        resultSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function renderPortfolioInFrame(html) {
        const doc = portfolioFrame.contentDocument || portfolioFrame.contentWindow.document;
        doc.open();
        doc.write(html);
        doc.close();
    }

    // ── View Portfolio (new tab) ───────────────────────────────────
    btnViewPortfolio.addEventListener("click", () => {
        if (!portfolioHTML) return;
        const blob = new Blob([portfolioHTML], { type: "text/html" });
        const url = URL.createObjectURL(blob);
        window.open(url, "_blank");
    });

    // ── Download HTML ──────────────────────────────────────────────
    btnDownload.addEventListener("click", () => {
        if (!portfolioHTML) return;
        const blob = new Blob([portfolioHTML], { type: "text/html" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "portfolio.html";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    });

    // ── Start Over ─────────────────────────────────────────────────
    btnStartOver.addEventListener("click", () => {
        portfolioHTML = "";
        uploadedText = "";
        fileInput.value = "";

        // Reset UI
        resultSection.hidden = true;
        document.getElementById("generator-card").style.display = "";

        // Restore informational sections
        const howItWorks = document.getElementById("how-it-works");
        const features = document.getElementById("features");
        const preview = document.getElementById("preview");
        if (howItWorks) howItWorks.style.display = "";
        if (features) features.style.display = "";
        if (preview) preview.style.display = "";

        uploadZone.hidden = false;
        fileSelected.hidden = true;
        resumeEditor.value = "";
        updateWordCount();
        hideError();

        // Scroll to top
        window.scrollTo({ top: 0, behavior: "smooth" });
    });

})();
