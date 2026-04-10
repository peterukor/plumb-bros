// ============================================================
// auth.js - JavaScript for the Login Page
//
// This file handles three things on the login page:
//   1. Password show/hide toggle button
//   2. Email "REQUIRED" label appears when the checkbox is checked
//   3. Client-side form validation before the form is submitted
//
// Note: The server also validates everything. Client-side validation
// is just a faster way to give the user feedback without a page reload.
// ============================================================

$(document).ready(function () {

    // ----------------------------------------------------------
    // 1. Password Show/Hide Toggle
    // ----------------------------------------------------------

    var passwordField = $("#password");
    var toggleButton  = $("#togglePassword");
    var toggleIcon    = $("#togglePasswordIcon");

    // When the eye icon button is clicked, switch between showing
    // the password as plain text or hiding it as dots
    toggleButton.on("click", function () {

        if (passwordField.attr("type") === "password") {
            // Currently hidden — switch to showing it
            passwordField.attr("type", "text");
            toggleIcon.attr("src", toggleIcon.attr("src").replace("visibility_off.png", "visibility.png"));
        } else {
            // Currently showing — switch to hiding it
            passwordField.attr("type", "password");
            toggleIcon.attr("src", toggleIcon.attr("src").replace("visibility.png", "visibility_off.png"));
        }
    });


    // ----------------------------------------------------------
    // 2. Email Confirmation Checkbox
    // When the checkbox is checked, show "REQUIRED" next to the
    // email field and make it required. When unchecked, hide it.
    // ----------------------------------------------------------

    var emailCheckbox      = $("#email_confirm");
    var emailRequiredLabel = $("#emailRequiredLabel");
    var emailField         = $("#email_address");

    emailCheckbox.on("change", function () {
        if (this.checked) {
            emailRequiredLabel.show();
            emailField.attr("required", true);
        } else {
            emailRequiredLabel.hide();
            emailField.removeAttr("required");
        }
    });


    // ----------------------------------------------------------
    // 3. Client-Side Form Validation
    // Checks the form before it's sent to the server.
    // If anything is wrong, it stops the submission and alerts
    // the user instead.
    // ----------------------------------------------------------

    $("#loginForm").on("submit", function (event) {

        var password     = passwordField.val();
        var plumber_id   = $("#plumber_id").val().trim();
        var phone_number = $("#phone_number").val().trim();
        var email        = emailField.val().trim();
        var email_check  = emailCheckbox.is(":checked");

        // Password rules: max 5 characters, at least one uppercase letter,
        // one number, and one special character (like ! @ # $ etc.)
        var passwordPattern = /^(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{1,5}$/;
        if (!passwordPattern.test(password)) {
            event.preventDefault();
            alert(
                "Password must be a maximum of 5 characters and include:\n" +
                "  - At least one uppercase letter (e.g. A)\n" +
                "  - At least one number (e.g. 1)\n" +
                "  - At least one special character (e.g. @)"
            );
            passwordField.focus();
            return;
        }

        // Plumber ID must be exactly 4 digits
        var plumberIdPattern = /^\d{4}$/;
        if (!plumberIdPattern.test(plumber_id)) {
            event.preventDefault();
            alert("Plumber ID must be exactly 4 digits (e.g. 1234).");
            $("#plumber_id").focus();
            return;
        }

        // Phone number must be in XXX-XXX-XXXX format
        var phonePattern = /^\d{3}-\d{3}-\d{4}$/;
        if (!phonePattern.test(phone_number)) {
            event.preventDefault();
            alert("Phone number must be in the format XXX-XXX-XXXX (e.g. 555-123-4567).");
            $("#phone_number").focus();
            return;
        }

        // If email confirmation is checked, the email must be a valid format
        if (email_check) {
            var emailPattern = /^[^\s@]+@[^\s@]+\.[a-zA-Z]{2,}$/;
            if (!emailPattern.test(email)) {
                event.preventDefault();
                alert("Please enter a valid email address (e.g. name@example.com).");
                emailField.focus();
                return;
            }
        }

        // If we reach here, all checks passed — the form submits normally
    });

});
