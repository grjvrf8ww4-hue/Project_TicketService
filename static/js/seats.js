document.addEventListener("DOMContentLoaded", () => {
    const seats =
        document.querySelectorAll("[data-seat]");

    const emptyBlock =
        document.querySelector("[data-seat-empty]");

    const informationBlock =
        document.querySelector(
            "[data-seat-information]",
        );

    const rowOutput =
        document.querySelector("[data-selected-row]");

    const numberOutput =
        document.querySelector(
            "[data-selected-number]",
        );

    const categoryOutput =
        document.querySelector(
            "[data-selected-category]",
        );

    const priceOutput =
        document.querySelector(
            "[data-selected-price]",
        );

    const checkoutLink =
        document.querySelector(
            "[data-checkout-link]",
        );

    let selectedSeat = null;

    seats.forEach((seat) => {
        seat.addEventListener("click", () => {
            if (selectedSeat) {
                selectedSeat.classList.remove(
                    "selected",
                );
            }

            selectedSeat = seat;

            seat.classList.add("selected");

            const seatId =
                seat.dataset.seatId;

            const row =
                seat.dataset.row;

            const number =
                seat.dataset.number;

            const category =
                seat.dataset.category;

            const price =
                Number(
                    seat.dataset.price,
                ).toLocaleString("ru-RU");

            rowOutput.textContent = row;
            numberOutput.textContent = number;
            categoryOutput.textContent = category;
            priceOutput.textContent = price;

            emptyBlock.hidden = true;
            informationBlock.hidden = false;

            checkoutLink.href =
                `${window.NIGHTPASS_CHECKOUT_URL}` +
                `?seat=${encodeURIComponent(seatId)}`;
        });
    });
});