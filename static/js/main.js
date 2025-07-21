document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById("newsletter-form");
    if (!form) return;

    const emailInput = form.querySelector('input[name="email"]');
    const messageEl = document.getElementById("newsletter-message");

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        const email = emailInput?.value.trim();
        const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;

        if (!email) {
            messageEl.textContent = "Please enter an email address.";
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
                messageEl.textContent = "Thanks for subscribing!";
                emailInput.value = "";
            } else {
                messageEl.textContent = result.error || "Something went wrong.";
            }
        } catch (err) {
            messageEl.textContent = "Network error. Please try again.";
            console.error(err);
        }
    });
});