document.addEventListener("DOMContentLoaded", () => {
    const menuButton =
        document.querySelector("[data-menu-button]");

    const menu =
        document.querySelector("[data-menu]");

    if (menuButton && menu) {
        menuButton.addEventListener("click", () => {
            menu.classList.toggle("open");

            document.body.classList.toggle(
                "menu-open",
            );
        });
    }

    const messageCloseButtons =
        document.querySelectorAll(
            "[data-message-close]",
        );

    messageCloseButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const message =
                button.closest(".message");

            if (message) {
                message.remove();
            }
        });
    });

    window.setTimeout(() => {
        document
            .querySelectorAll(".message")
            .forEach((message) => {
                message.remove();
            });
    }, 6000);
});