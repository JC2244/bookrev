// This script handles the search functionality on the BookRev application
const params = new URLSearchParams(window.location.search);
const q = params.get("q");
const msg = document.getElementById("searchMsg");

if (q && msg) {
    // Insecure use of innerHTML which can lead to XSS vulnerabilities if the input is not properly sanitized
    msg.innerHTML = "You searched for: " + q;
}