document.addEventListener('DOMContentLoaded', function () {
    const forms = document.querySelectorAll(".newsletter-form");
    forms.forEach(form => {
        const emailInput = form.querySelector('input[name="email"]');
        const messageEl = form.querySelector(".newsletter-message") || form.nextElementSibling;

        form.addEventListener("submit", async function (e) {
            e.preventDefault();

            const email = emailInput?.value.trim();
            const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;

            if (!email) {
                if (messageEl) messageEl.textContent = "Please enter an email address.";
                return;
            }

            try {
                const response = await fetch("/api/newsletter", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        email,
                        timezone
                    })
                });

                const result = await response.json();

                if (response.ok) {
                    if (messageEl) messageEl.textContent = "Thanks for subscribing!";
                    emailInput.value = "";
                } else {
                    if (messageEl) messageEl.textContent = result.error || "Something went wrong.";
                }
            } catch (err) {
                if (messageEl) messageEl.textContent = "Network error. Please try again.";
                console.error(err);
            }
        });
    });
});