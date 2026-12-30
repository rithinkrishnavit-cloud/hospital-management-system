// landingpage.js : Mobile menu, sticky header, active link, and Login/Register modals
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

  navLinks.forEach(function (link) {
    link.addEventListener("click", function () {
      navMenu.classList.remove("open");
      navToggle.setAttribute("aria-expanded", "false");
    });
  });

  document.addEventListener("click", function (event) {
    if (header && !header.contains(event.target)) {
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

    if (matchingLink && scrollPos >= top && scrollPos < bottom) {
      navLinks.forEach(function (l) {
        l.classList.remove("active");
      });
      matchingLink.classList.add("active");
    }
  });
}

window.addEventListener("scroll", updateActiveLink);
updateActiveLink();

// ================= LOGIN & REGISTER MODALS =================
const modals = document.querySelectorAll(".modal-backdrop");
const loginAlert = document.getElementById("loginAlert");
const registerAlert = document.getElementById("registerAlert");

function showAlert(el, message, type) {
  if (!el) return;
  el.textContent = message;
  el.classList.toggle("success", type === "success");
  el.hidden = false;
}

function clearAlert(el) {
  if (!el) return;
  el.textContent = "";
  el.classList.remove("success");
  el.hidden = true;
}

function closeAllModals() {
  modals.forEach(function (modal) {
    modal.hidden = true;
  });
  document.body.classList.remove("modal-open");
}

function openModal(modalId) {
  closeAllModals();
  if (navMenu && navToggle) {
    navMenu.classList.remove("open");
    navToggle.setAttribute("aria-expanded", "false");
  }
  const modal = document.getElementById(modalId);
  if (!modal) return;
  modal.hidden = false;
  document.body.classList.add("modal-open");
  const firstInput = modal.querySelector("input:not([type='hidden'])");
  if (firstInput) {
    firstInput.focus();
  }
}

document.querySelectorAll("[data-open-modal]").forEach(function (trigger) {
  trigger.addEventListener("click", function (event) {
    event.preventDefault();
    clearAlert(loginAlert);
    clearAlert(registerAlert);
    openModal(trigger.getAttribute("data-open-modal"));
  });
});

document.querySelectorAll("[data-switch-modal]").forEach(function (btn) {
  btn.addEventListener("click", function () {
    clearAlert(loginAlert);
    clearAlert(registerAlert);
    openModal(btn.getAttribute("data-switch-modal"));
  });
});

document.querySelectorAll("[data-close-modal]").forEach(function (btn) {
  btn.addEventListener("click", closeAllModals);
});

modals.forEach(function (modal) {
  modal.addEventListener("click", function (event) {
    if (event.target === modal) {
      closeAllModals();
    }
  });
});

document.addEventListener("keydown", function (event) {
  if (event.key === "Escape") {
    closeAllModals();
  }
});

// AJAX Login Form Submit
const loginForm = document.getElementById("loginModalForm");
if (loginForm) {
  loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearAlert(loginAlert);
    const submitBtn = loginForm.querySelector(".modal-submit");
    if (submitBtn) submitBtn.disabled = true;

    try {
      const response = await fetch(loginForm.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
        body: new FormData(loginForm),
      });
      const data = await response.json();

      if (data.success && data.redirect_url) {
        window.location.href = data.redirect_url;
      } else {
        showAlert(loginAlert, data.error || "Invalid email or password.", "error");
      }
    } catch (err) {
      showAlert(loginAlert, "Something went wrong. Please try again.", "error");
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });
}

// AJAX Register Form Submit
const registerForm = document.getElementById("registerModalForm");
if (registerForm) {
  registerForm.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearAlert(registerAlert);
    const submitBtn = registerForm.querySelector(".modal-submit");
    if (submitBtn) submitBtn.disabled = true;

    try {
      const response = await fetch(registerForm.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
        body: new FormData(registerForm),
      });
      const data = await response.json();

      if (data.success) {
        registerForm.reset();
        openModal("loginModal");
        showAlert(
          loginAlert,
          data.message || "Registration successful! Please log in.",
          "success"
        );
      } else {
        showAlert(
          registerAlert,
          data.error || "Unable to create account. Please check your details.",
          "error"
        );
      }
    } catch (err) {
      showAlert(registerAlert, "Something went wrong. Please try again.", "error");
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });
}
