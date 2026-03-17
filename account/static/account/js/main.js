// main.js

function confirmLogout(event) {
    const answer = confirm("Are you sure you want to logout?");
    if (!answer) {
        event.preventDefault();
        return false;
    }
    return true;
}