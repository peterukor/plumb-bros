// ============================================================
// supplies.js - JavaScript for the Request Supplies Page
//
// Used on:
//   - Supplies request page  (/supplies/request)
//
// Sends the supplies form to the server via AJAX.
// On success, shows a confirmation and redirects home.
// ============================================================

$(document).ready(function () {

    $("#suppliesForm").on("submit", function (event) {
        // Stop the default form submission (which would reload the page)
        event.preventDefault();

        // Clear any previous status messages
        $("#statusMessage").removeClass("alert alert-success alert-danger").text("");

        var formData = new FormData(this);

        $.ajax({
            url:         "/supplies/request",
            type:        "POST",
            data:        formData,
            processData: false,  // Keep FormData as-is — don't convert it
            contentType: false,  // Let the browser set the correct multipart header
            success: function (response) {
                if (response.success) {
                    // Show a green success message
                    $("#statusMessage")
                        .addClass("alert alert-success")
                        .text("Supplies requested successfully! Redirecting home...");

                    // Go back to the login/home page after a short delay
                    setTimeout(function () {
                        window.location.href = "/login";
                    }, 1500);
                } else {
                    // Show a red error message with the reason from the server
                    $("#statusMessage")
                        .addClass("alert alert-danger")
                        .text(response.error || "An unexpected error occurred. Please try again.");
                }
            },
            error: function () {
                // This runs if the network request itself fails
                $("#statusMessage")
                    .addClass("alert alert-danger")
                    .text("Could not connect to the server. Please check your connection and try again.");
            }
        });
    });

});
