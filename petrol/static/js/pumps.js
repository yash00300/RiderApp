function loadPetrolPumps(){

fetch("/petrol/pumps/")
.then(res => res.json())
.then(data => {

data.forEach(pump => {

L.marker([pump.lat, pump.lng])
.addTo(map)
.bindPopup(pump.name)

})

})

}