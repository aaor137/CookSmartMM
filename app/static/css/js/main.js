// document.addEventListener("DOMContentLoaded", function () {
//     let currentSlide = 0;

//     const slides = document.querySelectorAll(".csm-slide");
//     const dots = document.querySelectorAll(".csm-dot");
//     const nextBtn = document.querySelector(".csm-next");
//     const prevBtn = document.querySelector(".csm-prev");

//     if (slides.length === 0) {
//         return;
//     }

//     function showSlide(index) {
//         slides.forEach(function (slide) {
//             slide.classList.remove("csm-active");
//         });

//         dots.forEach(function (dot) {
//             dot.classList.remove("csm-dot-active");
//         });

//         slides[index].classList.add("csm-active");

//         if (dots[index]) {
//             dots[index].classList.add("csm-dot-active");
//         }
//     }

//     function nextSlide() {
//         currentSlide = currentSlide + 1;

//         if (currentSlide >= slides.length) {
//             currentSlide = 0;
//         }

//         showSlide(currentSlide);
//     }

//     function prevSlide() {
//         currentSlide = currentSlide - 1;

//         if (currentSlide < 0) {
//             currentSlide = slides.length - 1;
//         }

//         showSlide(currentSlide);
//     }

//     if (nextBtn) {
//         nextBtn.addEventListener("click", function () {
//             nextSlide();
//         });
//     }

//     if (prevBtn) {
//         prevBtn.addEventListener("click", function () {
//             prevSlide();
//         });
//     }

//     dots.forEach(function (dot, index) {
//         dot.addEventListener("click", function () {
//             currentSlide = index;
//             showSlide(currentSlide);
//         });
//     });

//     setInterval(function () {
//         nextSlide();
//     }, 4000);
// });




document.addEventListener("DOMContentLoaded", function () {
    const ingredientInputs = document.querySelectorAll(".ingredient-input");

    ingredientInputs.forEach(function (input) {
        const suggestionsBox = input.nextElementSibling;

        input.addEventListener("input", function () {
            const query = input.value.trim();

            if (query.length === 0) {
                suggestionsBox.innerHTML = "";
                suggestionsBox.style.display = "none";
                return;
            }

            fetch(`/ingredient-suggestions?q=${query}`)
                .then(response => response.json())
                .then(data => {
                    suggestionsBox.innerHTML = "";

                    if (data.length === 0) {
                        suggestionsBox.style.display = "none";
                        return;
                    }

                    data.forEach(function (item) {
                        const suggestionItem = document.createElement("div");
                        suggestionItem.classList.add("suggestion-item");
                        suggestionItem.textContent = item;

                        suggestionItem.addEventListener("click", function () {
                            input.value = item;
                            suggestionsBox.innerHTML = "";
                            suggestionsBox.style.display = "none";
                        });

                        suggestionsBox.appendChild(suggestionItem);
                    });

                    suggestionsBox.style.display = "block";
                });
        });

        document.addEventListener("click", function (event) {
            if (!input.contains(event.target) && !suggestionsBox.contains(event.target)) {
                suggestionsBox.innerHTML = "";
                suggestionsBox.style.display = "none";
            }
        });
    });
});