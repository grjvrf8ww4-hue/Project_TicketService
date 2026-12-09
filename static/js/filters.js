document.addEventListener("DOMContentLoaded", () => {
    const filterForm =
        document.querySelector(".filter-panel");

    if (!filterForm) {
        return;
    }

    const category =
        filterForm.querySelector(
            "select[name='category']",
        );

    if (category) {
        category.addEventListener(
            "change",
            () => {
                filterForm.submit();
            },
        );
    }
});