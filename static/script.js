// Global JavaScript functionality for the Career Recommender

document.addEventListener("DOMContentLoaded", () => {
  // Initialize all interactive components
  initializeNavigation()
  initializeAnimations()
  initializeLocalStorage()
  initializeFormValidation()
})

// Navigation functionality
function initializeNavigation() {
  // Mobile menu toggle (if needed in future)
  const navToggle = document.querySelector(".nav-toggle")
  const navMenu = document.querySelector(".nav-menu")

  if (navToggle && navMenu) {
    navToggle.addEventListener("click", () => {
      navMenu.classList.toggle("active")
    })
  }

  // Smooth scrolling for anchor links
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      e.preventDefault()
      const target = document.querySelector(this.getAttribute("href"))
      if (target) {
        target.scrollIntoView({
          behavior: "smooth",
          block: "start",
        })
      }
    })
  })
}

// Animation and visual effects
function initializeAnimations() {
  // Fade in elements on scroll
  const observerOptions = {
    threshold: 0.1,
    rootMargin: "0px 0px 50px 0px",
  }

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = "1"
        entry.target.style.transform = "translateY(0)"
      }
    })
  }, observerOptions)

  // Observe elements that should fade in
  document.querySelectorAll(".feature-card, .career-card, .analysis-card").forEach((el) => {
    el.style.opacity = "10"
    el.style.transform = "translateY(20px)"
    el.style.transition = "opacity 0.6s ease, transform 0.6s ease"
    observer.observe(el)
  })

  // Progress bar animations
  animateProgressBars()
}

function animateProgressBars() {
  const progressBars = document.querySelectorAll(".match-fill")
  progressBars.forEach((bar) => {
    const width = bar.style.width
    bar.style.width = "0%"
    setTimeout(() => {
      bar.style.width = width
    }, 500)
  })
}

// Local storage functionality
function initializeLocalStorage() {
  // Save form data as user types
  const formInputs = document.querySelectorAll("input, select, textarea")
  formInputs.forEach((input) => {
    // Load saved data
    const savedValue = localStorage.getItem(`form_${input.name}`)
    if (savedValue && input.type !== "submit") {
      input.value = savedValue
    }

    // Save data on change
    input.addEventListener("change", function () {
      if (this.type !== "submit") {
        localStorage.setItem(`form_${this.name}`, this.value)
      }
    })
  })

  // Clear form data when form is submitted successfully
  document.querySelectorAll("form").forEach((form) => {
    form.addEventListener("submit", function () {
      // Clear saved form data after successful submission
      setTimeout(() => {
        const inputs = this.querySelectorAll("input, select, textarea")
        inputs.forEach((input) => {
          localStorage.removeItem(`form_${input.name}`)
        })
      }, 1000)
    })
  })
}

// Form validation
function initializeFormValidation() {
  // Real-time validation for email fields
  document.querySelectorAll('input[type="email"]').forEach((input) => {
    input.addEventListener("blur", function () {
      validateEmail(this)
    })
  })

  // Real-time validation for required fields
  document.querySelectorAll("input[required], select[required], textarea[required]").forEach((input) => {
    input.addEventListener("blur", function () {
      validateRequired(this)
    })
  })

  // Form submission validation
  document.querySelectorAll("form").forEach((form) => {
    form.addEventListener("submit", function (e) {
      if (!validateForm(this)) {
        e.preventDefault()
        showValidationErrors()
      }
    })
  })
}

function validateEmail(input) {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  const isValid = emailRegex.test(input.value)

  if (!isValid && input.value) {
    input.style.borderColor = "#e74c3c"
    showFieldError(input, "Please enter a valid email address")
  } else {
    input.style.borderColor = "#ddd"
    hideFieldError(input)
  }

  return isValid
}

function validateRequired(input) {
  const isValid = input.value.trim() !== ""

  if (!isValid) {
    input.style.borderColor = "#e74c3c"
    showFieldError(input, "This field is required")
  } else {
    input.style.borderColor = "#ddd"
    hideFieldError(input)
  }

  return isValid
}

function validateForm(form) {
  let isValid = true

  // Validate all required fields
  form.querySelectorAll("input[required], select[required], textarea[required]").forEach((input) => {
    if (!validateRequired(input)) {
      isValid = false
    }
  })

  // Validate email fields
  form.querySelectorAll('input[type="email"]').forEach((input) => {
    if (input.value && !validateEmail(input)) {
      isValid = false
    }
  })

  return isValid
}

function showFieldError(input, message) {
  // Remove existing error message
  hideFieldError(input)

  // Create error message element
  const errorDiv = document.createElement("div")
  errorDiv.className = "field-error"
  errorDiv.style.color = "#e74c3c"
  errorDiv.style.fontSize = "0.9rem"
  errorDiv.style.marginTop = "0.25rem"
  errorDiv.textContent = message

  // Insert error message after input
  input.parentNode.insertBefore(errorDiv, input.nextSibling)
}

function hideFieldError(input) {
  const errorDiv = input.parentNode.querySelector(".field-error")
  if (errorDiv) {
    errorDiv.remove()
  }
}

function showValidationErrors() {
  // Scroll to first error
  const firstError = document.querySelector(
    'input[style*="border-color: rgb(231, 76, 60)"], select[style*="border-color: rgb(231, 76, 60)"], textarea[style*="border-color: rgb(231, 76, 60)"]',
  )
  if (firstError) {
    firstError.scrollIntoView({ behavior: "smooth", block: "center" })
    firstError.focus()
  }
}

// Utility functions
function showNotification(message, type = "info") {
  // Create notification element
  const notification = document.createElement("div")
  notification.className = `notification notification-${type}`
  notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        color: white;
        font-weight: 600;
        z-index: 10000;
        transform: translateX(100%);
        transition: transform 0.3s ease;
    `

  // Set background color based on type
  const colors = {
    success: "#28a745",
    error: "#dc3545",
    warning: "#ffc107",
    info: "#17a2b8",
  }
  notification.style.backgroundColor = colors[type] || colors.info

  notification.textContent = message
  document.body.appendChild(notification)

  // Animate in
  setTimeout(() => {
    notification.style.transform = "translateX(0)"
  }, 100)

  // Auto remove after 5 seconds
  setTimeout(() => {
    notification.style.transform = "translateX(100%)"
    setTimeout(() => {
      if (notification.parentNode) {
        notification.parentNode.removeChild(notification)
      }
    }, 300)
  }, 5000)
}

function debounce(func, wait) {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

// Export functions for use in other scripts
window.CareerRecommender = {
  showNotification,
  debounce,
  validateEmail,
  validateRequired,
  validateForm,
}

// Skills form specific functionality
if (document.getElementById("skillsForm")) {
  // Add skill level descriptions on hover
  document.querySelectorAll("select").forEach((select) => {
    select.addEventListener("change", function () {
      const selectedOption = this.options[this.selectedIndex]
      const description = selectedOption.text

      // Update visual feedback based on skill level
      const level = Number.parseInt(this.value)
      const skillItem = this.closest(".skill-item")

      if (skillItem) {
        skillItem.className = `skill-item level-${level}`
      }
    })
  })

  // Progress tracking
  const skillSelects = document.querySelectorAll("#skillsForm select")
  const progressBar = document.createElement("div")
  progressBar.className = "progress-bar"
  progressBar.innerHTML = `
        <div class="progress-fill" style="width: 0%; height: 4px; background: #28a745; transition: width 0.3s ease;"></div>
        <div class="progress-text" style="text-align: center; margin-top: 0.5rem; font-size: 0.9rem; color: #666;">0 of ${skillSelects.length} skills completed</div>
    `

  const form = document.getElementById("skillsForm")
  if (form) {
    form.insertBefore(progressBar, form.firstChild)

    function updateProgress() {
      const completed = Array.from(skillSelects).filter((select) => select.value !== "").length
      const percentage = (completed / skillSelects.length) * 100

      progressBar.querySelector(".progress-fill").style.width = `${percentage}%`
      progressBar.querySelector(".progress-text").textContent =
        `${completed} of ${skillSelects.length} skills completed`
    }

    skillSelects.forEach((select) => {
      select.addEventListener("change", updateProgress)
    })

    // Initial progress update
    updateProgress()
  }
}

// Results page functionality
if (document.querySelector(".results-container")) {
  // Animate recommendation cards on load
  setTimeout(() => {
    document.querySelectorAll(".recommendation-card").forEach((card, index) => {
      setTimeout(() => {
        card.style.opacity = "1"
        card.style.transform = "translateY(0)"
      }, index * 200)
    })
  }, 500)
}

// Roadmap page functionality
if (document.querySelector(".roadmap-container")) {
  // Progress tracking for weekly tasks
  const checkboxes = document.querySelectorAll('input[type="checkbox"]')

  function updateWeekProgress() {
    document.querySelectorAll(".week-card").forEach((weekCard) => {
      const weekCheckboxes = weekCard.querySelectorAll('input[type="checkbox"]')
      const completed = Array.from(weekCheckboxes).filter((cb) => cb.checked).length
      const total = weekCheckboxes.length
      const percentage = total > 0 ? (completed / total) * 100 : 0

      // Update week card visual progress
      let progressBar = weekCard.querySelector(".week-progress")
      if (!progressBar) {
        progressBar = document.createElement("div")
        progressBar.className = "week-progress"
        progressBar.style.cssText = `
                    height: 4px;
                    background: #e9ecef;
                    border-radius: 2px;
                    margin-top: 0.5rem;
                    overflow: hidden;
                `
        progressBar.innerHTML =
          '<div class="week-progress-fill" style="height: 100%; background: #28a745; width: 0%; transition: width 0.3s ease;"></div>'
        weekCard.querySelector(".week-header").appendChild(progressBar)
      }

      progressBar.querySelector(".week-progress-fill").style.width = `${percentage}%`
    })
  }

  checkboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", updateWeekProgress)
  })

  // Initial progress update
  updateWeekProgress()
}
