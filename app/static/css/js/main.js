document.addEventListener("DOMContentLoaded", function () {

    const ingredientInputs =
        document.querySelectorAll(".ingredient-input");


    ingredientInputs.forEach(function (input) {

        const suggestionsBox =
            input.nextElementSibling;


        // Make sure the suggestion box exists
        if (!suggestionsBox) {
            return;
        }


        input.addEventListener("input", function () {

            const query =
                input.value.trim();


            // Clear suggestions
            if (query.length < 2) {

                suggestionsBox.innerHTML = "";
                suggestionsBox.style.display = "none";

                return;
            }


            // Ask Flask for matching ingredients
            fetch(
                `/ingredient-suggestions?q=${encodeURIComponent(query)}`
            )

                .then(function (response) {

                    if (!response.ok) {
                        throw new Error(
                            "Ingredient suggestion request failed."
                        );
                    }

                    return response.json();

                })

                .then(function (data) {

                    suggestionsBox.innerHTML = "";


                    if (
                        !Array.isArray(data)
                        ||
                        data.length === 0
                    ) {

                        suggestionsBox.style.display =
                            "none";

                        return;
                    }


                    // Create each suggestion
                    data.forEach(function (item) {

                        const suggestionItem =
                            document.createElement("div");


                        suggestionItem.classList.add(
                            "suggestion-item"
                        );


                        suggestionItem.textContent =
                            item;


                        // Select suggestion
                        suggestionItem.addEventListener(
                            "mousedown",
                            function (event) {

                                event.preventDefault();

                                input.value =
                                    item;

                                suggestionsBox.innerHTML =
                                    "";

                                suggestionsBox.style.display =
                                    "none";

                            }
                        );


                        suggestionsBox.appendChild(
                            suggestionItem
                        );

                    });


                    suggestionsBox.style.display =
                        "block";

                })

                .catch(function (error) {

                    console.error(
                        "Autocomplete error:",
                        error
                    );

                    suggestionsBox.innerHTML =
                        "";

                    suggestionsBox.style.display =
                        "none";

                });

        });


        // Close dropdown when clicking outside
        document.addEventListener(
            "click",
            function (event) {

                if (
                    event.target !== input
                    &&
                    !suggestionsBox.contains(
                        event.target
                    )
                ) {

                    suggestionsBox.innerHTML =
                        "";

                    suggestionsBox.style.display =
                        "none";

                }

            }
        );


        // Close dropdown with Escape
        input.addEventListener(
            "keydown",
            function (event) {

                if (event.key === "Escape") {

                    suggestionsBox.innerHTML =
                        "";

                    suggestionsBox.style.display =
                        "none";

                }

            }
        );

    });

});