document.addEventListener("DOMContentLoaded", () => {
    const paymentInputs =
        document.querySelectorAll(
            "input[name='payment_method']",
        );

    paymentInputs.forEach((input) => {
        input.addEventListener("change", () => {
            document
                .querySelectorAll(
                    ".payment-option",
                )
                .forEach((option) => {
                    option.classList.remove(
                        "selected",
                    );
                });

            input
                .closest(".payment-option")
                ?.classList.add("selected");
        });
    });
});