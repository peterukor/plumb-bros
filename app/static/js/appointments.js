// ============================================================
// appointments.js - JavaScript for Appointment Pages
//
// Used on:
//   - Schedule page  (/appointments/schedule)  — verify customer
//   - Book page      (/appointments/book/...)  — book appointment
//   - Cancel page    (/appointments/cancel)    — cancel appointment
// ============================================================

// ------ Helper Functions ------

/**
 * Show a success message in the #statusMessage div.
 * @param {string} message - The text to display.
 */
function showSuccess(message) {
    $("#statusMessage")
        .removeClass("alert-danger")
        .addClass("alert alert-success")
        .text(message);
}

/**
 * Show an error message in the #statusMessage div.
 * @param {string} message - The error text to display.
 */
function showError(message) {
    $("#statusMessage")
        .removeClass("alert-success")
        .addClass("alert alert-danger")
        .text(message);
}

/**
 * Clear the status message area.
 */
function clearStatus() {
    $("#statusMessage").removeClass("alert alert-success alert-danger").text("");
}


$(document).ready(function () {

    // ----------------------------------------------------------
    // SCHEDULE PAGE — Verify Customer
    // Sends the customer's name and ID to the server.
    // If they match, redirects to the booking form.
    // If they don't exist, offers to create a new customer.
    // ----------------------------------------------------------

    var scheduleForm = $("#scheduleForm");

    if (scheduleForm.length) {

        scheduleForm.on("submit", function (event) {
            event.preventDefault();
            clearStatus();

            var formData = new FormData(this);

            $.ajax({
                url:         "/appointments/schedule/verify",
                type:        "POST",
                data:        formData,
                processData: false,
                contentType: false,
                success: function (response) {

                    if (response.status === "match") {
                        // Customer found and names match — go to the booking form
                        showSuccess("Customer verified! Redirecting to booking...");
                        setTimeout(function () {
                            window.location.href = "/appointments/book/" + response.customer_id;
                        }, 800);

                    } else if (response.status === "not_found") {
                        // No customer with that ID exists
                        showError("No customer found with that ID.");
                        if (confirm("Customer not found. Would you like to create a new customer?")) {
                            window.location.href = "/customers/create";
                        }

                    } else if (response.status === "mismatch") {
                        // The ID exists but the name doesn't match
                        showError("Customer ID found but the name does not match. Please check and try again.");

                    } else {
                        showError(response.error || "An unexpected error occurred.");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }


    // ----------------------------------------------------------
    // BOOKING PAGE — Book an Appointment
    // CUSTOMER_ID is a variable set inline in book.html by Flask,
    // so JavaScript knows which customer this booking is for.
    // ----------------------------------------------------------

    var bookingForm = $("#bookingForm");

    if (bookingForm.length) {

        bookingForm.on("submit", function (event) {
            event.preventDefault();
            clearStatus();

            var formData = new FormData(this);

            // CUSTOMER_ID is injected into the page from the Flask template
            $.ajax({
                url:         "/appointments/book/" + CUSTOMER_ID,
                type:        "POST",
                data:        formData,
                processData: false,
                contentType: false,
                success: function (response) {
                    if (response.success) {
                        showSuccess(
                            "Appointment scheduled! Appointment ID: " + response.service_id +
                            ". Redirecting to supplies..."
                        );
                        // After booking, optionally add supplies for this appointment
                        setTimeout(function () {
                            window.location.href = "/supplies/request?service_id=" + response.service_id;
                        }, 1500);
                    } else {
                        showError(response.error || "Failed to schedule appointment.");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }


    // ----------------------------------------------------------
    // CANCEL PAGE — Step 1: Look up the appointment
    // ----------------------------------------------------------

    var lookupForm = $("#lookupForm");

    if (lookupForm.length) {

        lookupForm.on("submit", function (event) {
            event.preventDefault();
            clearStatus();

            var formData = new FormData(this);

            $.ajax({
                url:         "/appointments/cancel/lookup",
                type:        "POST",
                data:        formData,
                processData: false,
                contentType: false,
                success: function (response) {
                    if (response.exists) {
                        // Fill in the details panel and show it
                        $("#customerName").text(response.customer_name);
                        $("#serviceDate").text(response.service_date);
                        $("#serviceType").text(response.service_type);
                        $("#appointmentDetails").slideDown();
                        clearStatus();
                    } else {
                        $("#appointmentDetails").slideUp();
                        showError("No appointment found with that ID. Please check and try again.");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }


    // ----------------------------------------------------------
    // CANCEL PAGE — Step 2: Confirm and delete the appointment
    // ----------------------------------------------------------

    var cancelButton = $("#cancelButton");

    if (cancelButton.length) {

        cancelButton.on("click", function () {
            var service_id = $("#service_id").val();

            if (!confirm("Are you sure you want to cancel this appointment?\nThis will also remove any associated supplies records.")) {
                return;
            }

            $.ajax({
                url:         "/appointments/cancel",
                type:        "DELETE",
                contentType: "application/json",
                data:        JSON.stringify({ service_id: service_id }),
                success: function (response) {
                    if (response.success) {
                        showSuccess("Appointment cancelled successfully.");
                        // Hide the details panel since the appointment no longer exists
                        $("#appointmentDetails").slideUp();
                        setTimeout(function () {
                            window.location.href = "/login";
                        }, 1500);
                    } else {
                        showError(response.error || "Failed to cancel the appointment.");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }

});
