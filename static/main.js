// This script handles the search functionality on the BookRev application
const params = new URLSearchParams(window.location.search);
const q = params.get("q");
const msg = document.getElementById("searchMsg");

if (q && msg) {
    // SECURE textContent inserts the text as plain text never as HTML
    msg.textContent = "You searched for: " + q;
}