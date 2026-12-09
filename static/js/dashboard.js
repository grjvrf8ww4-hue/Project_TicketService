document.addEventListener("DOMContentLoaded", () => {
    const confirmationForms =
        document.querySelectorAll(
            "[data-confirm-message]",
        );

    confirmationForms.forEach((form) => {
        form.addEventListener("submit", (event) => {
            const message =
                form.dataset.confirmMessage
                || "Подтвердить действие?";

            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
});