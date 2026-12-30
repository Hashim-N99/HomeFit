// =====================================
// HOMEFIT - DYNAMIC WORKOUT FORMS
// =====================================

document.addEventListener("DOMContentLoaded", function () {

    const workoutForm = document.getElementById(
        "workout-exercise-form"
    );

    const container = document.getElementById(
        "exercise-form-container"
    );

    const addButton = document.getElementById(
        "add-exercise"
    );

    const emptyForm = document.getElementById(
        "empty-exercise-form"
    );

    const totalForms = document.getElementById(
        "id_exercises-TOTAL_FORMS"
    );

    const maxForms = document.getElementById(
        "id_exercises-MAX_NUM_FORMS"
    );

    const initialForms = document.getElementById(
        "id_exercises-INITIAL_FORMS"
    );

    if (
        !workoutForm ||
        !container ||
        !addButton ||
        !emptyForm ||
        !totalForms ||
        !initialForms
    ) {
        return;
    }

    const maximumExercises = Number(
        maxForms?.value || 20
    );


    // =====================================
    // 1. GET ACTIVE EXERCISE FORMS
    // =====================================

    function getActiveForms() {

        return Array.from(
            container.querySelectorAll(".wk-exercise-form")
        ).filter(function (form) {

            const deleteField = form.querySelector(
                '[name$="-DELETE"]'
            );

            return !deleteField?.checked;

        });

    }


    // =====================================
    // 2. GET SELECTED EXERCISE FORMS
    // =====================================

    function getSelectedForms() {

        return getActiveForms().filter(function (form) {

            const exerciseField = form.querySelector(
                '[name$="-exercise"]'
            );

            return Boolean(exerciseField?.value);

        });

    }


    // =====================================
    // 3. UPDATE FORM NUMBERS
    // =====================================

    function updateFormNumbers() {

        getActiveForms().forEach(function (form, index) {

            const title = form.querySelector(
                ".exercise-form-title"
            );

            if (title) {

                title.textContent = `Exercise ${index + 1}`;

            }

        });

    }


    // =====================================
    // 4. UPDATE WORKOUT STATISTICS
    // =====================================

    function updateStatistics() {

        const activeForms = getSelectedForms();

        let sets = 0;
        let repetitions = 0;

        activeForms.forEach(function (form) {

            const setsField = form.querySelector(
                '[name$="-sets"]'
            );

            const repsField = form.querySelector(
                '[name$="-reps"]'
            );

            const setValue = Math.max(
                0,
                Number(setsField?.value) || 0
            );

            const repValue = Math.max(
                0,
                Number(repsField?.value) || 0
            );

            sets += setValue;

            repetitions += setValue * repValue;

        });

        document.getElementById(
            "exercise-count"
        ).textContent = activeForms.length;

        document.getElementById(
            "total-sets"
        ).textContent = sets;

        document.getElementById(
            "total-reps"
        ).textContent = repetitions;

        addButton.disabled = (
            getActiveForms().length >= maximumExercises
        );

    }


    // =====================================
    // 5. GET NEXT EXERCISE ORDER
    // =====================================

    function getNextOrder() {

        let highestOrder = 0;

        getActiveForms().forEach(function (form) {

            const orderField = form.querySelector(
                '[name$="-order"]'
            );

            const order = Number(orderField?.value) || 0;

            highestOrder = Math.max(
                highestOrder,
                order
            );

        });

        return highestOrder + 1;

    }


    // =====================================
    // 6. REINDEX UNSAVED FORMS
    // =====================================

    function reindexExtraForms() {

        const initialCount = Number(initialForms.value);

        const forms = Array.from(
            container.querySelectorAll(".wk-exercise-form")
        );

        let nextIndex = initialCount;

        forms.forEach(function (form) {

            const exerciseField = form.querySelector(
                '[name$="-exercise"]'
            );

            const match = exerciseField?.name.match(
                /^exercises-(\d+)-/
            );

            if (!match) {
                return;
            }

            const oldIndex = Number(match[1]);

            // Never change indexes of saved database records.
            if (oldIndex < initialCount) {
                return;
            }

            form.querySelectorAll(
                "[name], [id], [for]"
            ).forEach(function (element) {

                ["name", "id", "for"].forEach(function (attr) {

                    const value = element.getAttribute(attr);

                    if (value) {

                        element.setAttribute(
                            attr,
                            value.replace(
                                `exercises-${oldIndex}-`,
                                `exercises-${nextIndex}-`
                            )
                        );

                    }

                });

            });

            nextIndex++;

        });

        totalForms.value = nextIndex;

    }


    // =====================================
    // 7. ADD NEW EXERCISE
    // =====================================

    addButton.addEventListener("click", function () {

        if (getActiveForms().length >= maximumExercises) {
            return;
        }

        const formIndex = Number(totalForms.value);

        const nextOrder = getNextOrder();

        const newFormHTML = emptyForm.innerHTML.replace(
            /__prefix__/g,
            formIndex
        );

        container.insertAdjacentHTML(
            "beforeend",
            newFormHTML
        );

        totalForms.value = formIndex + 1;

        const newForm = container.lastElementChild;

        const orderField = newForm.querySelector(
            '[name$="-order"]'
        );

        if (orderField) {

            orderField.value = nextOrder;

        }

        updateFormNumbers();
        updateStatistics();

        newForm.querySelector(
            '[name$="-exercise"]'
        )?.focus();

    });


    // =====================================
    // 8. REMOVE EXERCISE
    // =====================================

    container.addEventListener("click", function (event) {

        const removeButton = event.target.closest(
            ".remove-exercise"
        );

        if (!removeButton) {
            return;
        }

        const form = removeButton.closest(
            ".wk-exercise-form"
        );

        const exerciseField = form.querySelector(
            '[name$="-exercise"]'
        );

        const match = exerciseField?.name.match(
            /^exercises-(\d+)-/
        );

        if (!match) {
            return;
        }

        const index = Number(match[1]);

        const initialCount = Number(initialForms.value);

        if (index < initialCount) {

            // Existing exercise:
            // Django deletes it when the form is saved.

            const deleteField = form.querySelector(
                '[name$="-DELETE"]'
            );

            if (deleteField) {

                deleteField.checked = true;

                form.hidden = true;

            }

        } else {

            // Unsaved exercise:
            // Remove the form and reindex the remaining forms.

            form.remove();

            reindexExtraForms();

        }

        updateFormNumbers();
        updateStatistics();

    });


    // =====================================
    // 9. LIVE INPUT UPDATES
    // =====================================

    container.addEventListener(
        "input",
        updateStatistics
    );

    container.addEventListener(
        "change",
        updateStatistics
    );


    // =====================================
    // 10. INITIAL PAGE SETUP
    // =====================================

    let highestSelectedOrder = 0;

    getSelectedForms().forEach(function (form) {

        const orderField = form.querySelector(
            '[name$="-order"]'
        );

        highestSelectedOrder = Math.max(
            highestSelectedOrder,
            Number(orderField?.value) || 0
        );

    });

    getActiveForms().forEach(function (form) {

        const deleteField = form.querySelector(
            '[name$="-DELETE"]'
        );

        if (deleteField?.checked) {
            form.hidden = true;
        }

    });

    // Set a sensible default order for blank extra forms.
    getActiveForms().forEach(function (form) {

        const exerciseField = form.querySelector(
            '[name$="-exercise"]'
        );

        const orderField = form.querySelector(
            '[name$="-order"]'
        );

        if (!exerciseField?.value && orderField) {

            highestSelectedOrder++;

            orderField.value = highestSelectedOrder;

        }

    });

    // Keep deleted existing forms hidden after validation errors.
    container.querySelectorAll(
        ".wk-exercise-form"
    ).forEach(function (form) {

        if (form.querySelector('[name$="-DELETE"]')?.checked) {

            form.hidden = true;

        }

    });

    updateFormNumbers();
    updateStatistics();


    // =====================================
    // 11. PREPARE FORM SUBMISSION
    // =====================================

    workoutForm.addEventListener("submit", function () {

        // Remove unused new forms before submitting.
        // Otherwise default values can make Django
        // treat an empty form as a changed form.

        getActiveForms().forEach(function (form) {

            const exerciseField = form.querySelector(
                '[name$="-exercise"]'
            );

            const match = exerciseField?.name.match(
                /^exercises-(\d+)-/
            );

            if (
                match &&
                Number(match[1]) >= Number(initialForms.value) &&
                !exerciseField.value
            ) {

                form.remove();

            }

        });

        reindexExtraForms();

    });

});