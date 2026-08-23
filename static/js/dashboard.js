function refreshDashboard() {

    const inventory = document.getElementById("inventory-count");
    const shopping = document.getElementById("shopping-count");
    const expiring = document.getElementById("expiring-count");
    const detected = document.getElementById("last-detected");

    fetch("/api/dashboard")
    .then(response => response.json())
    .then(data => {

        if (inventory)
            inventory.innerHTML = data.inventory;

        if (shopping)
            shopping.innerHTML = data.shopping;

        if (expiring)
            expiring.innerHTML = data.expiring;

        if (detected) {

            if (data.last_detected && data.last_detected.length > 0)
                detected.innerHTML = data.last_detected.join(", ");
            else
                detected.innerHTML = "No Detection";
        }

    })
    .catch(error => console.log(error));

}


// Refresh every 2 seconds
setInterval(refreshDashboard, 2000);

// Run once when page loads
window.onload = refreshDashboard;