const printButton = document.getElementById("printButton");

const markReviewedButton =
    document.getElementById("markReviewedButton");

const reviewStatus = document.getElementById("reviewStatus");

const reviewMessage = document.getElementById("reviewMessage");

// Print medical summary
if (printButton) {
    printButton.addEventListener("click", function () {
        window.print();
    });
}

// ======================================
 // DOCTOR REVIEW - DATABASE INTEGRATION
 // ======================================

if (
    markReviewedButton &&
    reviewStatus &&
    reviewMessage &&
    doctorNotes
) {

    const patientId = sessionStorage.getItem("patient_id");

    // Validate patient ID
    if (!patientId || !/^[1-9]\d*$/.test(patientId)) {

        reviewMessage.textContent =
            "Valid Patient ID not found.";

    } else {

        // Retrieve previously saved review
        async function loadDoctorReview() {

            try {

                const response = await fetch(
                    `/api/patients/${patientId}/review`
                );

                const result = await response.json();

                if (!response.ok) {
                    throw new Error(
                        result.error || "Unable to load review."
                    );
                }

                doctorNotes.value = result.doctor_notes || "";

                if (result.review_status === "Reviewed") {

                    reviewStatus.textContent = "Reviewed (Demo)";
                    reviewStatus.style.background = "#dcfce7";
                    reviewStatus.style.color = "#15803d";

                    markReviewedButton.textContent = "Update Review";

                } else {

                    reviewStatus.textContent = "Pending Review";
                    markReviewedButton.textContent =
                        "Mark as Reviewed (Demo)";
                }

            } catch (error) {

                console.error("Review Loading Error:", error);

                reviewMessage.textContent =
                    "Unable to load saved doctor review.";
            }
        }

        // Save doctor review
        markReviewedButton.addEventListener(
            "click",
            async function () {

                const confirmed = confirm(
                    "Do you want to save this doctor review?"
                );

                if (!confirmed) return;

                try {

                    markReviewedButton.disabled = true;
                    markReviewedButton.textContent = "Saving...";

                    const response = await fetch(
                        `/api/patients/${patientId}/review`,
                        {
                            method: "POST",
                            headers: {
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({
                                doctor_notes: doctorNotes.value
                            })
                        }
                    );

                    const result = await response.json();

                    if (!response.ok) {
                        throw new Error(
                            result.error || "Review saving failed."
                        );
                    }

                    reviewStatus.textContent = "Reviewed (Demo)";

                    reviewStatus.style.background = "#dcfce7";
                    reviewStatus.style.color = "#15803d";

                    reviewMessage.textContent =
                        "Doctor review saved successfully.";

                    markReviewedButton.textContent = "Update Review";

                } catch (error) {

                    console.error("Doctor Review Error:", error);

                    reviewMessage.textContent =
                        "Unable to save review: " + error.message;

                    markReviewedButton.textContent =
                        "Mark as Reviewed (Demo)";

                } finally {

                    markReviewedButton.disabled = false;

                }
            }
        );

        // Load review when page opens
        loadDoctorReview();
    }
}
const generateSummaryButton =
    document.getElementById("generateSummaryButton");

const aiSummaryText =
    document.getElementById("aiSummaryText");

if (generateSummaryButton && aiSummaryText) {

    generateSummaryButton.addEventListener("click", async function () {

        const patientId = sessionStorage.getItem("patient_id");

        if (!patientId || !/^[1-9]\d*$/.test(patientId)) {
             alert("Valid Patient ID not found. Please register or select a patient first.");
          return;
        }

        try {

            generateSummaryButton.disabled = true;
            generateSummaryButton.textContent = "Generating...";

            aiSummaryText.textContent = "Generating AI summary. Please wait...";

            const response = await fetch(
                 `/api/patients/${patientId}/generate-summary`,
                 {
                    method: "POST",
                    headers: {
                       "Content-Type": "application/json"
                    }
                }
            );
            const result = await response.json();

           
            if (!response.ok) {
                throw new Error(result.error || "Summary generation failed.");
            }

            aiSummaryText.textContent = result.summary;

            generateSummaryButton.textContent = "Summary Generated";

        } catch (error) {

            console.error("AI Summary Error:", error);

            aiSummaryText.textContent =
                "Unable to generate summary: " + error.message;

            generateSummaryButton.textContent = "Generate AI Summary";

        } finally {

            generateSummaryButton.disabled = false;

        }

    });

}

// =====================================
// LOAD REAL PATIENT INFORMATION
// =====================================

async function loadPatientDetails() {

    const patientId = sessionStorage.getItem("patient_id");

    if (!patientId || !/^[1-9]\d*$/.test(patientId)) {
        alert("Patient ID not found. Please register a patient first.");
        return;
    }

    try {

        const response = await fetch(
            `/api/patients/${patientId}`
        );

        const patient = await response.json();

        if (!response.ok) {
            throw new Error(patient.error || "Unable to load patient.");
        }

        document.getElementById("patientName").textContent =
            patient.name || "Not available";

        document.getElementById("patientId").textContent =
            "Patient ID: " + patient.id;

        document.getElementById("patientAge").textContent =
            "Age: " + (patient.age ?? "Not available");

        document.getElementById("patientGender").textContent =
            "Gender: " + (patient.gender || "Not available");

        document.getElementById("patientLanguage").textContent =
            "Language: " + (patient.language || "Not available");

        document.getElementById("patientStatus").textContent =
            "Registered Patient";

    } catch (error) {

        console.error("Patient Details Error:", error);

        document.getElementById("patientName").textContent =
            "Unable to load patient details";

        document.getElementById("patientStatus").textContent =
            "Loading Failed";
    }
}

// Load patient details when page opens
loadPatientDetails();
