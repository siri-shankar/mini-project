// ======================================
// MEDIKIOSK PATIENT REGISTRATION
// FRONTEND + FLASK BACKEND INTEGRATION
// ======================================

const API_URL = "http://127.0.0.1:5000/api/patients";

// Get HTML elements
const registrationForm = document.getElementById("registrationForm");

const fullName = document.getElementById("fullName");
const dob = document.getElementById("dob");
const age = document.getElementById("age");
const mobile = document.getElementById("mobile");
const consent = document.getElementById("consent");

const successMessage = document.getElementById("successMessage");
const successText = document.getElementById("successText");

const submitButton = registrationForm.querySelector(
    'button[type="submit"]'
);


// ======================================
// 1. PREVENT FUTURE DATE OF BIRTH
// ======================================

const today = new Date();

const localToday = [
    today.getFullYear(),
    String(today.getMonth() + 1).padStart(2, "0"),
    String(today.getDate()).padStart(2, "0")
].join("-");

dob.max = localToday;


// ======================================
// 2. AUTOMATIC AGE CALCULATION
// ======================================

dob.addEventListener("change", function () {

    age.value = "";

    const birthDate = new Date(dob.value + "T00:00:00");

    if (!dob.value || dob.value > localToday) {

        document.getElementById("dobError").textContent =
            "Please select a valid date of birth.";

        return;
    }

    const currentDate = new Date();

    let calculatedAge =
        currentDate.getFullYear() - birthDate.getFullYear();

    const monthDifference =
        currentDate.getMonth() - birthDate.getMonth();

    if (
        monthDifference < 0 ||
        (
            monthDifference === 0 &&
            currentDate.getDate() < birthDate.getDate()
        )
    ) {
        calculatedAge--;
    }

    age.value = calculatedAge + " years";

    document.getElementById("dobError").textContent = "";

});


// ======================================
// 3. MOBILE NUMBER INPUT
// ======================================

mobile.addEventListener("input", function () {

    mobile.value = mobile.value.replace(/\D/g, "").slice(0, 10);

    document.getElementById("mobileError").textContent = "";

});


// ======================================
// 4. REGISTRATION FORM SUBMISSION
// ======================================

registrationForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    // Clear previous errors

    document.getElementById("nameError").textContent = "";
    document.getElementById("dobError").textContent = "";
    document.getElementById("mobileError").textContent = "";
    document.getElementById("consentError").textContent = "";

    let isValid = true;


    // Validate name

    const namePattern = /^[\p{L}][\p{L}\p{M} .'-]*$/u;

    if (
        fullName.value.trim().length < 2 ||
        !namePattern.test(fullName.value.trim())
    ) {

        document.getElementById("nameError").textContent =
            "Please enter a valid full name.";

        isValid = false;
    }


    // Validate date of birth

    if (!dob.value || dob.value > localToday) {

        document.getElementById("dobError").textContent =
            "Please select a valid date of birth.";

        isValid = false;
    }


    // Validate mobile number

    const mobilePattern = /^[6-9][0-9]{9}$/;

    if (!mobilePattern.test(mobile.value)) {

        document.getElementById("mobileError").textContent =
            "Enter a valid 10-digit Indian mobile number.";

        isValid = false;
    }


    // Validate required fields

    if (!registrationForm.checkValidity()) {

        registrationForm.reportValidity();

        isValid = false;
    }


    // Validate consent

    if (!consent.checked) {

        document.getElementById("consentError").textContent =
            "Please provide your consent before continuing.";

        isValid = false;
    }


    if (!isValid) {
        return;
    }


    // ======================================
    // 5. PREPARE PATIENT DATA
    // ======================================

     const birthParts = dob.value.split("-").map(Number);

       const birthYear = birthParts[0];
       const birthMonth = birthParts[1];
       const birthDay = birthParts[2];

       const currentDate = new Date();     

let calculatedAge =
    currentDate.getFullYear() - birthYear;

if (
    currentDate.getMonth() + 1 < birthMonth ||
    (
        currentDate.getMonth() + 1 === birthMonth &&
        currentDate.getDate() < birthDay
    )
) {
    calculatedAge--;
}
console.log("DOB value:", dob.value);
console.log("Age field:", age.value);
console.log("Calculated age:", calculatedAge);

const patientData = {

    name: fullName.value.trim(),

    dob: dob.value,

    gender: document.getElementById("gender").value,

    phone: mobile.value.trim(),

    email: document.getElementById("email").value.trim(),

    language: document.getElementById("language").value,

    address: document.getElementById("address").value.trim(),

    consent: document.getElementById("consent").checked

};

    // ======================================
    // 6. SEND DATA TO FLASK BACKEND
    // ======================================

    try {

        submitButton.disabled = true;
        submitButton.textContent = "Registering...";

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(patientData)

        });

        const result = await response.json();
        
        sessionStorage.setItem(
                 "patient_id",
                  result.patient_id
        );

        if (!response.ok) {
            throw new Error(
                result.error || "Patient registration failed."
            );
        }


        // ======================================
        // 7. SHOW SUCCESS MESSAGE
        // ======================================

        registrationForm.hidden = true;

        successMessage.hidden = false;

        successText.textContent =
            "Thank you, " + patientData.name +
            "! Your patient registration was successful. " +
            "Your Patient ID is " + result.patient_id + ".";

        console.log("Patient registered successfully!");
        console.log("Patient ID:", result.patient_id);

    }

    catch (error) {

        console.error("Registration error:", error);

        alert("Registration Error: " + error.message);

        submitButton.disabled = false;
        submitButton.textContent = "Create Patient Profile →";

    }

});


// ======================================
// 8. GO TO PATIENT DASHBOARD
// ======================================

document.getElementById("backButton").addEventListener("click", function () {

    window.location.href = "dashboard.html";

});


// ======================================
// END OF MEDIKIOSK REGISTRATION
// ======================================