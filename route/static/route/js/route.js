// ----------------------------
// INIT MAP
// ----------------------------
let map = L.map('map').setView([22.9734, 78.6569], 5);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap'
}).addTo(map);

let routeLine;
let markers = [];


// ----------------------------
// FORM SUBMIT
// ----------------------------
document.getElementById("routeForm").addEventListener("submit", async function(e) {
    e.preventDefault();

    let source = document.getElementById("source").value.trim();
    let destination = document.getElementById("destination").value.trim();

    if (!source || !destination) {
        alert("Please enter both fields");
        return;
    }

    try {
        let response = await fetch("/route/search/", {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                source_name: source,
                destination_name: destination
            })
        });

        let data = await response.json();

        console.log("FULL RESPONSE:", data);

        drawMap(data);
        showResult(data);

    } catch (error) {
        console.error("Error:", error);
    }
});


// ----------------------------
// DRAW MAP (ROUTE + PUMPS)
// ----------------------------
function drawMap(data) {

    if (data.error) {
        alert(data.error);
        return;
    }

    // Remove old route
    if (routeLine) {
        map.removeLayer(routeLine);
    }

    // Remove old markers
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];

    // ----------------------------
    // DECODE POLYLINE
    // ----------------------------
    let decoded = polyline.decode(data.polyline);

    // ----------------------------
    // DRAW ROUTE LINE
    // ----------------------------
    routeLine = L.polyline(decoded, {
        weight: 5
    }).addTo(map);

    // ----------------------------
    // SOURCE MARKER
    // ----------------------------
    let sourceMarker = L.marker(decoded[0])
        .addTo(map)
        .bindPopup("<b>Source</b>");

    markers.push(sourceMarker);

    // ----------------------------
    // DESTINATION MARKER
    // ----------------------------
    let destMarker = L.marker(decoded[decoded.length - 1])
        .addTo(map)
        .bindPopup("<b>Destination</b>");

    markers.push(destMarker);

    // ----------------------------
    // PETROL PUMPS MARKERS
    // ----------------------------
    console.log("PUMPS DATA:", data.pumps);

    data.pumps.forEach((pump) => {

        let lat = parseFloat(pump.latitude);
        let lng = parseFloat(pump.longitude);

        // Skip invalid values
        if (isNaN(lat) || isNaN(lng)) {
            console.log("Invalid pump coords:", pump);
            return;
        }

        let marker = L.marker([lat, lng])
            .addTo(map)
            .bindPopup(`
                <b>${pump.name || "Petrol Pump"}</b><br>
                ${pump.address}<br>
                Distance: ${pump.distance_km} km
            `);

        markers.push(marker);
    });

    // ----------------------------
    // FIT MAP TO SHOW EVERYTHING
    // ----------------------------
    let group = new L.featureGroup([routeLine, ...markers]);
    map.fitBounds(group.getBounds());
}


// ----------------------------
// SHOW TEXT RESULT
// ----------------------------
function showResult(data) {

    let resultDiv = document.getElementById("result");

    if (data.error) {
        resultDiv.innerHTML = `<p style="color:red">${data.error}</p>`;
        return;
    }

    let html = `<h3>Distance: ${data.distance_km} km</h3>`;
    html += `<h3>Petrol Pumps</h3>`;

    if (data.pumps.length === 0) {
        html += "<p>No pumps found</p>";
    } else {

        data.pumps.forEach((pump, index) => {
            html += `
                <div style="border:1px solid #ccc; padding:10px; margin:10px;">
                    <b>${index + 1}. ${pump.name || "Petrol Pump"}</b><br>
                    ${pump.address}<br>
                    Distance: ${pump.distance_km} km
                </div>
            `;
        });
    }

    resultDiv.innerHTML = html;
}