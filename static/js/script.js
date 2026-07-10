/**
 * SmartQueue — script.js
 * Vanilla JS only. No frameworks, no build step.
 * Handles: mobile nav toggle, sticky navbar shadow, smooth scroll,
 * active nav-link highlighting, button ripple effect, scroll-reveal
 * animations, scroll-to-top button, and footer year.
 */

document.addEventListener("DOMContentLoaded", () => {
  initFooterYear();
  initNavbarScrollState();
  initMobileNav();
  initSmoothScroll();
  initActiveNavLink();
  initRippleButtons();
  initScrollReveal();
  initScrollTopButton();
});

/* -------------------------------------------------------------------- */
/* Footer year                                                          */
/* -------------------------------------------------------------------- */
function initFooterYear() {
  const yearEl = document.getElementById("currentYear");
  if (yearEl) yearEl.textContent = new Date().getFullYear();
}

/* -------------------------------------------------------------------- */
/* Sticky navbar — adds shadow/background once the page is scrolled     */
/* -------------------------------------------------------------------- */
function initNavbarScrollState() {
  const navbar = document.getElementById("navbar");
  if (!navbar) return;

  const toggleScrolled = () => {
    navbar.classList.toggle("is-scrolled", window.scrollY > 8);
  };

  toggleScrolled();
  window.addEventListener("scroll", toggleScrolled, { passive: true });
}

/* -------------------------------------------------------------------- */
/* Mobile hamburger menu                                                */
/* -------------------------------------------------------------------- */
function initMobileNav() {
  const hamburger = document.getElementById("hamburger");
  const navLinks = document.getElementById("navLinks");
  if (!hamburger || !navLinks) return;

  const closeMenu = () => {
    hamburger.setAttribute("aria-expanded", "false");
    navLinks.classList.remove("is-open");
    document.body.classList.remove("nav-open-lock");
  };

  const openMenu = () => {
    hamburger.setAttribute("aria-expanded", "true");
    navLinks.classList.add("is-open");
    document.body.classList.add("nav-open-lock");
  };

  hamburger.addEventListener("click", () => {
    const isOpen = hamburger.getAttribute("aria-expanded") === "true";
    isOpen ? closeMenu() : openMenu();
  });

  // Close the menu after tapping a link (mobile UX expectation)
  navLinks.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", closeMenu);
  });

  // Close on Escape
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeMenu();
  });

  // Close if the viewport is resized back to desktop
  window.addEventListener("resize", () => {
    if (window.innerWidth > 780) closeMenu();
  });
}

/* -------------------------------------------------------------------- */
/* Smooth scrolling for in-page anchor links (e.g. "#features")         */
/* -------------------------------------------------------------------- */
function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", (e) => {
      const targetId = anchor.getAttribute("href");
      if (!targetId || targetId === "#") return;

      const target = document.querySelector(targetId);
      if (!target) return;

      e.preventDefault();
      const navbarHeight = document.getElementById("navbar")?.offsetHeight || 0;
      const targetY =
        target.getBoundingClientRect().top + window.scrollY - navbarHeight - 12;

      window.scrollTo({ top: targetY, behavior: "smooth" });
    });
  });
}

/* -------------------------------------------------------------------- */
/* Highlight the nav link matching the current page/section             */
/* -------------------------------------------------------------------- */
function initActiveNavLink() {
  const links = document.querySelectorAll(".nav-link");
  if (!links.length) return;

  const currentPath = window.location.pathname.replace(/\/$/, "") || "/";

  links.forEach((link) => {
    let linkPath;
    try {
      linkPath = new URL(link.href, window.location.origin).pathname.replace(/\/$/, "") || "/";
    } catch {
      return;
    }
    if (linkPath === currentPath) {
      link.classList.add("active");
      link.setAttribute("aria-current", "page");
    }
  });

  // Fallback: if on the homepage with in-page sections, highlight by scroll position
  const sections = document.querySelectorAll("main section[id]");
  if (!sections.length) return;

  const onScrollHighlight = () => {
    const navbarHeight = document.getElementById("navbar")?.offsetHeight || 0;
    let currentId = null;

    sections.forEach((section) => {
      const top = section.getBoundingClientRect().top - navbarHeight - 40;
      if (top <= 0) currentId = section.id;
    });

    links.forEach((link) => {
      const navTarget = link.dataset.nav;
      if (!navTarget) return;
      if (currentId && link.getAttribute("href")?.includes(`#${currentId}`)) {
        link.classList.add("active");
      }
    });
  };

  window.addEventListener("scroll", onScrollHighlight, { passive: true });
}

/* -------------------------------------------------------------------- */
/* Button ripple effect                                                 */
/* -------------------------------------------------------------------- */
function initRippleButtons() {
  document.querySelectorAll(".btn").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      const existingRipple = btn.querySelector(".ripple");
      if (existingRipple) existingRipple.remove();

      const rect = btn.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const ripple = document.createElement("span");

      ripple.className = "ripple";
      ripple.style.width = ripple.style.height = `${size}px`;
      ripple.style.left = `${e.clientX - rect.left - size / 2}px`;
      ripple.style.top = `${e.clientY - rect.top - size / 2}px`;

      btn.appendChild(ripple);
      ripple.addEventListener("animationend", () => ripple.remove());
    });
  });
}

/* -------------------------------------------------------------------- */
/* Scroll-reveal — fades/slides elements in as they enter the viewport  */
/* -------------------------------------------------------------------- */
function initScrollReveal() {
  const revealEls = document.querySelectorAll(".reveal");
  if (!revealEls.length) return;

  if (!("IntersectionObserver" in window)) {
    revealEls.forEach((el) => el.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const delay = el.dataset.revealDelay || 0;
        setTimeout(() => el.classList.add("is-visible"), Number(delay));
        observer.unobserve(el);
      });
    },
    { threshold: 0.15, rootMargin: "0px 0px -40px 0px" }
  );

  revealEls.forEach((el) => observer.observe(el));
}

/* -------------------------------------------------------------------- */
/* Scroll-to-top button                                                 */
/* -------------------------------------------------------------------- */
function initScrollTopButton() {
  const btn = document.getElementById("scrollTopBtn");
  if (!btn) return;

  const toggleVisibility = () => {
    btn.classList.toggle("is-visible", window.scrollY > 480);
  };

  toggleVisibility();
  window.addEventListener("scroll", toggleVisibility, { passive: true });

  btn.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
}