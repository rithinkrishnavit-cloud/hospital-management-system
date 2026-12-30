// landingpage.js : Mobile menu toggle, sticky header shadow, active nav link
const header = document.getElementById("siteHeader");
const navToggle = document.getElementById("navToggle");
const navMenu = document.getElementById("navMenu");
const navLinks = document.querySelectorAll(".nav-links a");

// Mobile menu toggle
if (navToggle && navMenu) {
  navToggle.addEventListener("click", function () {
    const isOpen = navMenu.classList.toggle("open");
    navToggle.setAttribute("aria-expanded", String(isOpen));
  });

  // Close mobile menu when clicking a link
  navLinks.forEach(function (link) {
    link.addEventListener("click", function () {
      navMenu.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  // Close mobile menu when clicking outside header
  document.addEventListener("click", function (event) {
    if (!header.contains(event.target)) {
      navMenu.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    }
  });
}

// Header shadow on scroll
window.addEventListener("scroll", function () {
  if (header) {
    header.classList.toggle("scrolled", window.scrollY > 12);
  }
});

// Highlight active navigation link while scrolling
const sections = document.querySelectorAll("section[id]");

function updateActiveLink() {
  const scrollPos = window.scrollY + 120;

  sections.forEach(function (section) {
    const top = section.offsetTop;
    const bottom = top + section.offsetHeight;
    const id = section.getAttribute("id");
    const matchingLink = document.querySelector('.nav-links a[href="#' + id + '"]');

    if (matchingLink) {
      if (scrollPos >= top && scrollPos < bottom) {
        navLinks.forEach(function (l) {
          l.classList.remove("active");
        });
        matchingLink.classList.add("active");
      }
    }
  });
}

window.addEventListener("scroll", updateActiveLink);
updateActiveLink();
