(() => {
    "use strict";

    /* ----------------------------------------------------------------------
       1. Responsive Popover Navigation (no hard-coded breakpoint)
       ---------------------------------------------------------------------- */
    const header = document.getElementById("site-header");
    const inner = header?.querySelector(".header-inner");
    const menu = document.getElementById("site-menu");

    if (header && inner && menu) {
        let lastHeaderWidth = 0;

        const isMenuOpen = () => {
            try {
                return menu.matches(":popover-open");
            } catch {
                return false;
            }
        };

        const syncNavLayout = (force = false) => {
            const headerWidth = header.getBoundingClientRect().width;
            const currentlyWide = header.classList.contains("is-wide");

            // While collapsed, only re-measure when the header grows to avoid thrash
            if (!force && !currentlyWide && headerWidth <= lastHeaderWidth) {
                return;
            }
            lastHeaderWidth = headerWidth;

            const wasOpen = isMenuOpen();
            header.classList.add("is-measuring");

            // Temporarily switch to inline to measure natural row width
            header.classList.add("is-wide");
            menu.removeAttribute("popover");

            const fitsInline = inner.scrollWidth <= inner.clientWidth + 1;

            if (fitsInline) {
                header.classList.add("is-wide");
                menu.removeAttribute("popover");
            } else {
                header.classList.remove("is-wide");
                menu.setAttribute("popover", "auto");
                if (wasOpen && typeof menu.showPopover === "function") {
                    try {
                        menu.showPopover();
                    } catch {
                        // Ignore if popover cannot be reopened during rapid resize
                    }
                }
            }

            requestAnimationFrame(() => {
                header.classList.remove("is-measuring");
            });
        };

        syncNavLayout(true);

        if ("ResizeObserver" in window) {
            const ro = new ResizeObserver(() => syncNavLayout(false));
            ro.observe(header);
            ro.observe(menu);
        } else {
            window.addEventListener("resize", () => syncNavLayout(false), { passive: true });
        }

        if (document.fonts && document.fonts.ready) {
            document.fonts.ready.then(() => syncNavLayout(true));
        }

        // Close mobile popover cleanly when an anchor link inside it is clicked
        menu.addEventListener("click", (event) => {
            const link = event.target.closest("a");
            if (link && !header.classList.contains("is-wide") && isMenuOpen()) {
                if (typeof menu.hidePopover === "function") {
                    menu.hidePopover();
                }
            }
        });
    }

    /* ----------------------------------------------------------------------
       2. Sticky Header Scroll-State Fallback
       ---------------------------------------------------------------------- */
    const stickyWrap = document.querySelector(".sticky-header-wrap");
    if (stickyWrap && !CSS.supports("container-type", "scroll-state")) {
        const sentinel = document.createElement("div");
        sentinel.setAttribute("aria-hidden", "true");
        sentinel.style.cssText = "position:absolute;top:0;left:0;width:1px;height:1px;pointer-events:none;";
        stickyWrap.parentElement?.insertBefore(sentinel, stickyWrap);

        const stickyObserver = new IntersectionObserver(
            ([entry]) => {
                stickyWrap.classList.toggle("is-stuck", !entry.isIntersecting);
            },
            { threshold: 0 }
        );
        stickyObserver.observe(sentinel);
    }

    /* ----------------------------------------------------------------------
       3. Services Category Filtering & Quick-Book Preselection
       ---------------------------------------------------------------------- */
    const filterButtons = document.querySelectorAll(".filter-btn[data-filter]");
    const serviceCards = document.querySelectorAll(".service-card[data-category]");

    if (filterButtons.length && serviceCards.length) {
        filterButtons.forEach((btn) => {
            btn.addEventListener("click", () => {
                const selected = btn.dataset.filter;

                filterButtons.forEach((b) => {
                    const active = b === btn;
                    b.classList.toggle("is-active", active);
                    b.setAttribute("aria-pressed", String(active));
                });

                serviceCards.forEach((card) => {
                    const matches = selected === "all" || card.dataset.category === selected;
                    card.hidden = !matches;
                });
            });
        });
    }

    const serviceSelect = document.getElementById("contact-service");
    document.querySelectorAll("[data-select-service]").forEach((link) => {
        link.addEventListener("click", () => {
            if (!serviceSelect) return;
            const value = link.dataset.selectService;
            serviceSelect.value = value;
            serviceSelect.setAttribute("aria-invalid", "false");
        });
    });

    /* ----------------------------------------------------------------------
       4. FAQ Accordion Expand/Collapse All (with Invoker Commands fallback)
       ---------------------------------------------------------------------- */
    const toggleAllAccordion = (accordion, button) => {
        const expand = button.getAttribute("aria-expanded") !== "true";
        for (const details of accordion.querySelectorAll(":scope > details")) {
            details.open = expand;
        }
        button.setAttribute("aria-expanded", String(expand));
    };

    const syncAccordionButton = (accordion) => {
        const button = document.querySelector(`[commandfor="${CSS.escape(accordion.id)}"][command="--toggle-all"]`);
        if (!button) return;
        const items = accordion.querySelectorAll(":scope > details");
        const allOpen = items.length > 0 && Array.prototype.every.call(items, (d) => d.open);
        button.setAttribute("aria-expanded", String(allOpen));
    };

    document.addEventListener(
        "command",
        (event) => {
            if (event.command !== "--toggle-all") return;
            toggleAllAccordion(event.target, event.source);
        },
        { capture: true }
    );

    if (!Object.hasOwn(HTMLButtonElement.prototype, "commandForElement")) {
        document.querySelectorAll('button[command="--toggle-all"][commandfor]').forEach((button) => {
            button.addEventListener("click", () => {
                const target = document.getElementById(button.getAttribute("commandfor"));
                if (target) toggleAllAccordion(target, button);
            });
        });
    }

    document.addEventListener(
        "toggle",
        (event) => {
            if (!event.target.matches(".accordion > details")) return;
            syncAccordionButton(event.target.parentElement);
        },
        { capture: true }
    );

    /* ----------------------------------------------------------------------
       5. Scroll-Entry Reveal Fallback (when native view() is unavailable)
       ---------------------------------------------------------------------- */
    const supportsScrollTimeline = CSS.supports("(animation-timeline: view()) and (animation-range: entry)");
    const allowsMotion = window.matchMedia("(prefers-reduced-motion: no-preference)").matches;

    if (!supportsScrollTimeline && allowsMotion && "IntersectionObserver" in window) {
        const revealEls = document.querySelectorAll(".reveal");
        const revealObserver = new IntersectionObserver(
            (entries, observer) => {
                for (const entry of entries) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        observer.unobserve(entry.target);
                    }
                }
            },
            { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
        );

        revealEls.forEach((el) => {
            const rect = el.getBoundingClientRect();
            if (rect.top < window.innerHeight * 0.92) {
                el.classList.add("is-visible");
            } else {
                el.classList.add("will-reveal");
                revealObserver.observe(el);
            }
        });
    }

    /* ----------------------------------------------------------------------
       6. Contact Form Client-Side Preview Validation & Feedback
       ---------------------------------------------------------------------- */
    const form = document.getElementById("contact-form");
    const statusBox = document.getElementById("form-status");

    if (form && statusBox) {
        const fields = form.querySelectorAll("input, select, textarea");

        fields.forEach((field) => {
            field.addEventListener("input", () => {
                if (field.checkValidity()) {
                    field.removeAttribute("aria-invalid");
                }
            });
        });

        form.addEventListener("submit", (event) => {
            event.preventDefault();
            let firstInvalid = null;

            fields.forEach((field) => {
                const valid = field.checkValidity();
                if (!valid) {
                    field.setAttribute("aria-invalid", "true");
                    if (!firstInvalid) firstInvalid = field;
                } else {
                    field.removeAttribute("aria-invalid");
                }
            });

            if (firstInvalid) {
                statusBox.className = "form-status is-error";
                statusBox.textContent = "⚠ Please complete all required fields with a valid email address.";
                statusBox.hidden = false;
                firstInvalid.focus();
                return;
            }

            const serviceName = serviceSelect?.value || "your selected service";
            statusBox.className = "form-status is-success";
            statusBox.textContent = `✓ Thanks! Your preview request for ${serviceName} looks ready. Connect this form to a Django view to save or email submissions.`;
            statusBox.hidden = false;
            form.reset();
        });
    }

    /* ----------------------------------------------------------------------
       7. Password Show/Hide Toggle (register & login forms)
       ---------------------------------------------------------------------- */
    document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
        const targetId = btn.dataset.togglePassword;
        const input = document.getElementById(targetId);
        if (!input) return;

        btn.addEventListener("click", () => {
            const showing = input.type === "text";
            input.type = showing ? "password" : "text";
            btn.setAttribute("aria-pressed", String(!showing));
            btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
            btn.textContent = showing ? "Show" : "Hide";
        });
    });

    /* ----------------------------------------------------------------------
       8. Live Estimated Price Preview on Place Order Form
       ---------------------------------------------------------------------- */
    const orderForm = document.getElementById("place-order-form");
    if (orderForm) {
        const select = orderForm.querySelector('select[name="service_name"]');
        const nameOut = document.getElementById("summary-service-name");
        const priceOut = document.getElementById("summary-service-price");
        let prices = {};

        try {
            prices = JSON.parse(orderForm.dataset.servicePrices || "{}");
        } catch {
            prices = {};
        }

        const updateSummary = () => {
            if (!select || !nameOut || !priceOut) return;
            const chosen = select.value;
            if (chosen && prices[chosen]) {
                nameOut.textContent = chosen;
                priceOut.textContent = `₹${prices[chosen]}`;
            } else {
                nameOut.textContent = "Select a service";
                priceOut.textContent = "—";
            }
        };

        select?.addEventListener("change", updateSummary);
        updateSummary();
    }
})();
