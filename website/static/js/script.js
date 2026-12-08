// OFFWEGO LOCATION DROPDOWN

const locationButton = document.getElementById("locationButton");
const locationList = document.getElementById("locationList");
const locationText = document.getElementById("locationText");
const startInput = document.getElementById("start");

// Open and close dropdown
locationButton.addEventListener("click", () => {
    locationList.classList.toggle("show");
});

// Select a location
const locationOptions = locationList.querySelectorAll("div");

locationOptions.forEach(option => {
    option.addEventListener("click", () => {
        const selected = option.dataset.value;

        locationText.textContent = selected;
        startInput.value = selected;

        locationList.classList.remove("show");
    });
});

// Close dropdown when clicking outside
document.addEventListener("click", event => {
    if (!event.target.closest(".custom-location")) {
        locationList.classList.remove("show");
    }
});
// OFFWEGO PLANNER: STEP NAVIGATION

const nextButton = document.querySelector(".planner-next");
const firstStep = document.querySelector(".planner-step");
const secondStep = document.getElementById("plannerStepTwo");

nextButton.addEventListener("click", () => {

    const location = document.getElementById("start").value;
    const budget = document.getElementById("budget").value;

    document.getElementById("locationError").textContent =
        location ? "" : "Please select your starting location.";

    document.getElementById("budgetError").textContent =
        budget ? "" : "Please choose your budget.";

    if (!location || !budget) {
        return;
    }

    firstStep.style.display = "none";
    secondStep.style.display = "block";

    document.querySelector(".active-step").classList.remove("active-step");
    document.querySelectorAll(".planner-progress span")[2]
        .classList.add("active-step");
});
// GROUP SIZE SELECTION

const groupCards = document.querySelectorAll(".group-card");

groupCards.forEach(card => {
    card.addEventListener("click", () => {

        groupCards.forEach(item => {
            item.classList.remove("selected");
        });

        card.classList.add("selected");

        const selectedPeople = card.dataset.people;
        console.log("Selected group size:", selectedPeople);
    });
});
// MOVE FROM STAGE 2 TO STAGE 3

const nextButtonTwo = document.querySelector(".planner-next-two");
const thirdStep = document.getElementById("plannerStepThree");

nextButtonTwo.addEventListener("click", () => {

    const selectedGroup = document.querySelector(".group-card.selected");

    document.getElementById("groupError").textContent =
        selectedGroup ? "" : "Please select your group size.";

    if (!selectedGroup) {
        return;
    }

    secondStep.style.display = "none";
    thirdStep.style.display = "block";
});
// AVAILABLE TIME SELECTION

const timeCards = document.querySelectorAll(".time-card");

timeCards.forEach(card => {
    card.addEventListener("click", () => {
        timeCards.forEach(item => {
            item.classList.remove("selected");
        });

        card.classList.add("selected");

        console.log("Selected time:", card.dataset.time);
    });
});
// MOOD MULTIPLE SELECTION

const moodCards = document.querySelectorAll(".mood-card");

moodCards.forEach(card => {
    card.addEventListener("click", () => {
        card.classList.toggle("selected");

        console.log(
            "Selected moods:",
            Array.from(document.querySelectorAll(".mood-card.selected"))
                .map(item => item.dataset.mood)
        );
    });
});
// TRANSPORT SELECTION

const transportCards = document.querySelectorAll(".transport-card");

transportCards.forEach(card => {
    card.addEventListener("click", () => {
        transportCards.forEach(item => {
            item.classList.remove("selected");
        });

        card.classList.add("selected");

        console.log("Selected transport:", card.dataset.transport);
    });
});
// OFFWEGO FORM VALIDATION

const generateButton = document.querySelector(".generate-itinerary");

generateButton.addEventListener("click", () => {

    const selectedTime = document.querySelector(".time-card.selected");
    const selectedMoods = document.querySelectorAll(".mood-card.selected");
    const selectedTransport = document.querySelector(".transport-card.selected");

    document.getElementById("timeError").textContent =
        selectedTime ? "" : "Please choose your available time.";

    document.getElementById("moodError").textContent =
        selectedMoods.length ? "" : "Please choose at least one mood.";

    document.getElementById("transportError").textContent =
        selectedTransport ? "" : "Please select your transport.";

    if (!selectedTime || !selectedMoods.length || !selectedTransport) {
        return;
    }

    console.log("All preferences selected!");
});
// OFFWEGO - GENERATE BUTTON READY STATE

const offwegoGenerateButton = document.querySelector(".generate-itinerary");

function updateGenerateButtonState() {

    const hasTime = document.querySelector(".time-card.selected");
    const hasMood = document.querySelector(".mood-card.selected");
    const hasTransport = document.querySelector(".transport-card.selected");

    if (hasTime && hasMood && hasTransport) {
        offwegoGenerateButton.classList.add("ready");
    } else {
        offwegoGenerateButton.classList.remove("ready");
    }
}

document.addEventListener("click", event => {
    if (event.target.closest(".time-card, .mood-card, .transport-card")) {
        updateGenerateButtonState();
    }
});

updateGenerateButtonState();
