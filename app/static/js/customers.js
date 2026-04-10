// ============================================================
// customers.js - JavaScript for Customer Pages
//
// Used on:
//   - Create Customer page  (/customers/create)
//   - Update Customer page  (/customers/update)
//
// Both pages use AJAX to communicate with the server so the
// page does not fully reload between steps.
// ============================================================

// ------ Helper Functions ------

/**
 * Show a success message in the #statusMessage div.
 * @param {string} message - The message text to display.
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
    // CREATE CUSTOMER FORM
    // Sends form data to the server via AJAX (POST request).
    // On success, redirects to the schedule page.
    // On failure, shows the error message on the same page.
    // ----------------------------------------------------------

    var createForm = $("#createCustomerForm");

    if (createForm.length) {

        createForm.on("submit", function (event) {
            // Stop the default form submission (which would reload the page)
            event.preventDefault();

            clearStatus();

            var formData = new FormData(this);

            $.ajax({
                url:         "/customers/create",
                type:        "POST",
                data:        formData,
                processData: false,  // Tell jQuery not to transform the FormData object
                contentType: false,  // Let the browser set the correct content type with boundary
                success: function (response) {
                    if (response.success) {
                        showSuccess("Customer account created successfully!");
                        // Wait a moment so the user can read the message, then redirect
                        setTimeout(function () {
                            window.location.href = "/appointments/schedule";
                        }, 1200);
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
    // UPDATE CUSTOMER — STEP 1: Look up the customer
    // When the search form is submitted, send the customer ID to
    // the server. If found, fill in the edit form with their data.
    // ----------------------------------------------------------

    var searchForm = $("#searchForm");

    if (searchForm.length) {

        searchForm.on("submit", function (event) {
            event.preventDefault();
            clearStatus();

            var formData = new FormData(this);

            $.ajax({
                url:         "/customers/update/lookup",
                type:        "POST",
                data:        formData,
                processData: false,
                contentType: false,
                success: function (response) {
                    if (response.exists) {
                        // Fill the edit form with the customer's current information
                        $("#update_customer_id").val(response.customer_id);
                        $("#first_name").val(response.first_name);
                        $("#last_name").val(response.last_name);
                        $("#street_address").val(response.street_address);
                        $("#city").val(response.city);
                        $("#state").val(response.state);
                        $("#zip_code").val(response.zip_code);
                        $("#phone_number").val(response.phone_number);

                        // Show the edit form (it was hidden by default)
                        $("#updateForm").slideDown();
                        clearStatus();
                    } else {
                        $("#updateForm").slideUp();
                        var message = response.error || "No customer found with that ID.";
                        showError(message + " Would you like to create a new customer?");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }


    // ----------------------------------------------------------
    // UPDATE CUSTOMER — STEP 2: Save the changes
    // Sends the updated data as a PUT request with JSON body.
    // ----------------------------------------------------------

    var updateForm = $("#updateForm");

    if (updateForm.length) {

        updateForm.on("submit", function (event) {
            event.preventDefault();
            clearStatus();

            // Collect all the form fields into a plain JavaScript object
            var updatedData = {
                customer_id:    $("#update_customer_id").val(),
                first_name:     $("#first_name").val().trim(),
                last_name:      $("#last_name").val().trim(),
                street_address: $("#street_address").val().trim(),
                city:           $("#city").val().trim(),
                state:          $("#state").val().trim(),
                zip_code:       $("#zip_code").val().trim(),
                phone_number:   $("#phone_number").val().trim()
            };

            $.ajax({
                url:         "/customers/update",
                type:        "PUT",
                // PUT requests send JSON, not form data
                contentType: "application/json",
                data:        JSON.stringify(updatedData),
                success: function (response) {
                    if (response.success) {
                        showSuccess("Customer information updated successfully.");
                        setTimeout(function () {
                            window.location.href = "/login";
                        }, 1500);
                    } else {
                        showError(response.error || "Failed to update customer.");
                    }
                },
                error: function () {
                    showError("Could not connect to the server. Please try again.");
                }
            });
        });
    }

});
